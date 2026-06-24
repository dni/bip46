""" Example of a timelock withdrawal transaction """

import os

import httpx

from bip46 import create_redeem_transaction, create_redeemscript
from bip46.derivation import index_to_lockdate, lockindex_to_derivation_path
from bip46.hdkey import hdkey_derive, hdkey_from_mnemonic, hdkey_to_pubkey

NETWORK = "testnet"
ELECTRS = os.environ["ELECTRS"]
MNEMONIC = (
    "abandon abandon abandon abandon abandon abandon"
    " abandon abandon abandon abandon abandon about"
)

RECEIVE_ADDRESS = "tb1qzafmult395n8dlflv8ez5ja9rqg0gdlc20rw0p"
TIMELOCK_ADDRESS = "tb1q7war3lusq3ez633rzzfkp75unfcgrqqcu80sgp0ellhrdvkzxh5srftzav"
TIMELOCK_INDEX = 0

lock_date = index_to_lockdate(TIMELOCK_INDEX)
lock_path = lockindex_to_derivation_path(TIMELOCK_INDEX, NETWORK)
hdkey = hdkey_from_mnemonic(MNEMONIC, NETWORK)
redeem_child = hdkey_derive(hdkey, lock_path)
redeem_pub_key = hdkey_to_pubkey(redeem_child)
redeemscript = create_redeemscript(lock_date, redeem_pub_key)

# find the UTXO
utxos = (
    httpx.get(f"{ELECTRS}/address/{TIMELOCK_ADDRESS}/utxo").raise_for_status().json()
)
assert utxos, f"no UTXO found at {TIMELOCK_ADDRESS}"
utxo = utxos[0]

raw_tx = create_redeem_transaction(
    prevtxid=utxo["txid"],
    vout=utxo["vout"],
    value=utxo["value"],
    redeemscript=redeemscript,
    lock_date=lock_date,
    hdkey=redeem_child,
    address=RECEIVE_ADDRESS,
    fee_sats_vbyte=20,
)

print(f"raw transaction: {raw_tx}")
