"""
Regtest integration tests: fund a BIP46 timelock address and spend it.

Requires the regtest stack to be running (docker/regtest/start-regtest.sh).
ELECTRS env var must point to the electrs HTTP API (e.g. http://localhost:3002).
"""
import os
import time
from datetime import UTC, datetime

import httpx
import pytest

from bip46 import (
    create_redeem_transaction,
    create_redeemscript,
    hdkey_derive,
    hdkey_from_mnemonic,
    hdkey_to_pubkey,
    redeemscript_address,
    redeemscript_pubkey,
)
from bip46.derivation import lockdate_to_derivation_path

from .helpers import fund_address, get_new_address, mine_blocks

ELECTRS = os.environ.get("ELECTRS", "http://localhost:3002")
NETWORK = "regtest"
MNEMONIC = (
    "abandon abandon abandon abandon abandon abandon"
    " abandon abandon abandon abandon abandon about"
)
# lock date in the past — regtest MTP (current system time) exceeds this
# index 1 (2020-02-01) — distinct from the certificate test (index 0)
LOCK_DATE = datetime(2020, 2, 1, tzinfo=UTC)


def _get(path: str) -> dict | list:
    return httpx.get(f"{ELECTRS}{path}").raise_for_status().json()


def _post(path: str, body: bytes) -> str:
    return httpx.post(f"{ELECTRS}{path}", content=body).raise_for_status().text.strip()


def _wait_for_utxo(address: str, retries: int = 10, delay: float = 2.0) -> list:
    for _ in range(retries):
        utxos = _get(f"/address/{address}/utxo")
        if utxos:
            return list(utxos)
        time.sleep(delay)
    raise TimeoutError(f"no UTXO appeared at {address} after {retries * delay}s")


def test_fund_and_spend_timelock():
    hdkey = hdkey_from_mnemonic(MNEMONIC, NETWORK)
    path = lockdate_to_derivation_path(LOCK_DATE, NETWORK)
    child = hdkey_derive(hdkey, path)
    pubkey = hdkey_to_pubkey(child)
    redeemscript = create_redeemscript(LOCK_DATE, pubkey)
    address = redeemscript_address(redeemscript_pubkey(redeemscript), network=NETWORK)

    amount_sats = 100_000
    fund_address(address, amount_sats)
    mine_blocks(1)

    utxos = _wait_for_utxo(address)
    utxo = utxos[0]
    assert utxo["value"] == amount_sats

    dest = get_new_address()
    raw_tx = create_redeem_transaction(
        prevtxid=utxo["txid"],
        vout=utxo["vout"],
        value=utxo["value"],
        redeemscript=redeemscript,
        lock_date=LOCK_DATE,
        hdkey=child,
        address=dest,
        fee_sats_vbyte=10,
    )

    txid = _post("/tx", raw_tx.encode())
    assert len(txid) == 64, f"unexpected txid: {txid!r}"

    mine_blocks(1)

    dest_utxos = _wait_for_utxo(dest)
    assert dest_utxos[0]["value"] > 0


def test_wrong_key_cannot_spend():
    # use a different lock index so we get a fresh, unspent UTXO
    lock_date = datetime(2020, 3, 1, tzinfo=UTC)
    hdkey = hdkey_from_mnemonic(MNEMONIC, NETWORK)
    path = lockdate_to_derivation_path(lock_date, NETWORK)
    child = hdkey_derive(hdkey, path)
    pubkey = hdkey_to_pubkey(child)
    redeemscript = create_redeemscript(lock_date, pubkey)
    address = redeemscript_address(redeemscript_pubkey(redeemscript), network=NETWORK)

    fund_address(address, 100_000)
    mine_blocks(1)

    utxos = _wait_for_utxo(address)
    utxo = utxos[0]

    # derive a completely different child key (wrong index)
    wrong_path = lockdate_to_derivation_path(datetime(2020, 4, 1, tzinfo=UTC), NETWORK)
    wrong_child = hdkey_derive(hdkey, wrong_path)

    dest = get_new_address()
    raw_tx = create_redeem_transaction(
        prevtxid=utxo["txid"],
        vout=utxo["vout"],
        value=utxo["value"],
        redeemscript=redeemscript,
        lock_date=lock_date,
        hdkey=wrong_child,
        address=dest,
        fee_sats_vbyte=10,
    )

    with pytest.raises(httpx.HTTPStatusError):
        _post("/tx", raw_tx.encode())
