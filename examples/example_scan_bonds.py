""" Scan all BIP46 timelock addresses for on-chain activity """

import os

import httpx

from bip46 import (
    create_redeemscript,
    hdkey_derive,
    hdkey_from_mnemonic,
    hdkey_to_pubkey,
    redeemscript_address,
    redeemscript_pubkey,
)
from bip46.derivation import index_to_lockdate, lockindex_to_derivation_path

ELECTRS = os.environ["ELECTRS"]
NETWORK = "testnet"
MNEMONIC = (
    "abandon abandon abandon abandon abandon abandon"
    " abandon abandon abandon abandon abandon about"
)

# BIP46 defines 960 possible timelock months (index 0-959)
MAX_INDEX = 959

hdkey = hdkey_from_mnemonic(MNEMONIC, NETWORK)

for index in range(MAX_INDEX + 1):
    path = lockindex_to_derivation_path(index, NETWORK)
    child = hdkey_derive(hdkey, path)
    pubkey = hdkey_to_pubkey(child)
    lock_date = index_to_lockdate(index)
    redeemscript = create_redeemscript(lock_date, pubkey)
    address = redeemscript_address(redeemscript_pubkey(redeemscript), network=NETWORK)

    txs = httpx.get(f"{ELECTRS}/address/{address}/txs").raise_for_status().json()
    if txs:
        utxos = httpx.get(f"{ELECTRS}/address/{address}/utxo").raise_for_status().json()
        total_sats = sum(u["value"] for u in utxos)
        print(
            f"index {index} | {lock_date.date()} | {address}"
            f" | {total_sats} sats | {len(txs)} tx(s)"
        )
