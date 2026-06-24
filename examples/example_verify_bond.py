""" Verify a fidelity bond certificate and confirm the UTXO exists on-chain """

import os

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
from bip46.derivation import index_to_lockdate, lockindex_to_derivation_path

ELECTRS = os.environ["ELECTRS"]
NETWORK = "testnet"
MNEMONIC = (
    "abandon abandon abandon abandon abandon abandon"
    " abandon abandon abandon abandon abandon about"
)

# bond holder provides these
CERT_PUBKEY = "0330d54fd0dd420a6e5f8d3624f5f3482cae350f79d5f0753bf5beef9c2d91af3c"
CERT_SIGNATURE = (
    "INOP3cB9UW7F1e1Aglj8rI9QhnyxmgWDEPt+nOMvl7hJJne7rH"
    "/KCNDYvLiqNuB9qWaWUojutjRsgPJrvyDQ+0Y="
)
TIMELOCK_INDEX = 0

# derive the timelock address and pubkey
lock_date = index_to_lockdate(TIMELOCK_INDEX)
lock_path = lockindex_to_derivation_path(TIMELOCK_INDEX, NETWORK)
hdkey = hdkey_from_mnemonic(MNEMONIC, NETWORK)
child = hdkey_derive(hdkey, lock_path)
timelock_pubkey = hdkey_to_pubkey(child)
redeemscript = create_redeemscript(lock_date, timelock_pubkey)
address = redeemscript_address(redeemscript_pubkey(redeemscript), network=NETWORK)

# 1. verify the certificate
assert verify_certificate(
    CERT_SIGNATURE, CERT_PUBKEY, timelock_pubkey
), "invalid certificate"
print(f"certificate valid: {CERT_PUBKEY} certified by {timelock_pubkey.hex()}")

# 2. confirm the address holds a UTXO on-chain
utxos = httpx.get(f"{ELECTRS}/address/{address}/utxo").raise_for_status().json()
assert utxos, f"no UTXO found at {address}"
total_sats = sum(u["value"] for u in utxos)
print(f"bond address: {address}")
print(f"bond value:   {total_sats} sats")
