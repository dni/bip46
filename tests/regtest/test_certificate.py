"""
Regtest integration tests: validate a BIP46 fidelity bond certificate on-chain.

Signs a certificate with the timelock private key, verifies the signature, then
confirms the bond address actually holds a UTXO on-chain via electrs.
"""
import os
import time
from base64 import b64encode
from datetime import UTC, datetime

import httpx

from bip46 import (
    create_redeemscript,
    hdkey_derive,
    hdkey_from_mnemonic,
    hdkey_to_pubkey,
    redeemscript_address,
    redeemscript_pubkey,
    verify_certificate,
)
from bip46.certificate import create_certificate_message, sign_certificate_message
from bip46.derivation import lockdate_to_derivation_path

from .helpers import fund_address, mine_blocks

ELECTRS = os.environ.get("ELECTRS", "http://localhost:3002")
NETWORK = "regtest"
MNEMONIC = (
    "abandon abandon abandon abandon abandon abandon"
    " abandon abandon abandon abandon abandon about"
)
LOCK_DATE = datetime(2020, 1, 1, tzinfo=UTC)
# a distinct identity/online pubkey — different from the timelock key
CERT_PUBKEY = "0330d54fd0dd420a6e5f8d3624f5f3482cae350f79d5f0753bf5beef9c2d91af3c"


def _wait_for_utxo(address: str, retries: int = 10, delay: float = 2.0) -> list:
    for _ in range(retries):
        utxos = httpx.get(f"{ELECTRS}/address/{address}/utxo").raise_for_status().json()
        if utxos:
            return utxos
        time.sleep(delay)
    raise TimeoutError(f"no UTXO appeared at {address} after {retries * delay}s")


def test_certificate_with_onchain_bond():
    # derive the timelock key and address
    hdkey = hdkey_from_mnemonic(MNEMONIC, NETWORK)
    path = lockdate_to_derivation_path(LOCK_DATE, NETWORK)
    child = hdkey_derive(hdkey, path)
    timelock_pubkey = hdkey_to_pubkey(child)
    redeemscript = create_redeemscript(LOCK_DATE, timelock_pubkey)
    address = redeemscript_address(redeemscript_pubkey(redeemscript), network=NETWORK)

    # fund the bond address so the on-chain check can pass
    fund_address(address, 200_000)
    mine_blocks(1)

    # sign a certificate for the identity pubkey with the timelock private key
    msg = create_certificate_message(CERT_PUBKEY)
    sig = sign_certificate_message(child.secret, msg)
    sig_b64 = b64encode(sig).decode()

    # 1. certificate signature must verify against the timelock pubkey
    assert verify_certificate(sig_b64, CERT_PUBKEY, timelock_pubkey)

    # 2. a different cert pubkey must not verify
    wrong_cert_pubkey = "02" + "ab" * 32
    assert not verify_certificate(sig_b64, wrong_cert_pubkey, timelock_pubkey)

    # 3. correct cert pubkey but wrong timelock pubkey must not verify
    wrong_timelock_pubkey = bytes(33)
    assert not verify_certificate(sig_b64, CERT_PUBKEY, wrong_timelock_pubkey)

    # 4. confirm the bond address actually holds funds on-chain
    utxos = _wait_for_utxo(address)
    total = sum(u["value"] for u in utxos)
    assert total >= 200_000
