import hashlib
import struct
from datetime import datetime

import bech32 as bech32lib
from coincurve import PrivateKey

from .hdkey import HDKey

TX_VSIZE = 150  # conservative vbyte estimate for a P2WSH timelock spend


def _sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def _varint(n: int) -> bytes:
    if n < 0xFD:
        return struct.pack("B", n)
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    return b"\xfe" + struct.pack("<I", n)


def _scriptpubkey(address: str) -> bytes:
    hrp = address[: address.index("1")]
    witver, witprog = bech32lib.decode(hrp, address)
    if witver is None or witprog is None:
        raise ValueError(f"Invalid bech32 address: {address}")
    prog = bytes(witprog)
    op = 0x00 if witver == 0 else (0x50 + witver)
    return bytes([op, len(prog)]) + prog


def _sighash_p2wsh(
    txid: bytes,
    vout: int,
    sequence: int,
    redeemscript: bytes,
    value: int,
    out_scriptpubkey: bytes,
    out_value: int,
    locktime: int,
    version: int = 2,
    sighash_type: int = 1,
) -> bytes:
    hash_prevouts = _sha256d(txid + struct.pack("<I", vout))
    hash_sequence = _sha256d(struct.pack("<I", sequence))
    scriptcode = _varint(len(redeemscript)) + redeemscript
    out_ser = (
        struct.pack("<q", out_value) + _varint(len(out_scriptpubkey)) + out_scriptpubkey
    )
    hash_outputs = _sha256d(out_ser)
    preimage = (
        struct.pack("<i", version)
        + hash_prevouts
        + hash_sequence
        + txid + struct.pack("<I", vout)
        + scriptcode
        + struct.pack("<q", value)
        + struct.pack("<I", sequence)
        + hash_outputs
        + struct.pack("<I", locktime)
        + struct.pack("<I", sighash_type)
    )
    return _sha256d(preimage)


def create_redeem_transaction(
    prevtxid: str,
    vout: int,
    value: int,
    redeemscript: bytes,
    lock_date: datetime,
    hdkey: HDKey,
    address: str,
    fee_sats_vbyte: int = 10,
) -> str:
    """Build and sign a P2WSH timelock redeem transaction.

    prevtxid:      txid of the UTXO to spend
    vout:          output index of the UTXO
    value:         UTXO value in satoshis
    redeemscript:  BIP46 redeemscript for the timelock address
    lock_date:     lock date used to set tx locktime (required by OP_CLTV)
    hdkey:         derived child HDKey whose secret signs the transaction
    address:       destination address for the funds
    fee_sats_vbyte: fee rate in sat/vbyte
    """
    sequence = 0xFFFFFFFD
    locktime = int(lock_date.timestamp())
    txid = bytes.fromhex(prevtxid)[::-1]
    out_scriptpubkey = _scriptpubkey(address)
    out_value = value - fee_sats_vbyte * TX_VSIZE

    sighash = _sighash_p2wsh(
        txid, vout, sequence, redeemscript, value,
        out_scriptpubkey, out_value, locktime,
    )
    der_sig = PrivateKey(hdkey.secret).sign(sighash, hasher=None) + bytes([0x01])

    inp = txid + struct.pack("<I", vout) + b"\x00" + struct.pack("<I", sequence)
    out = (
        struct.pack("<q", out_value) + _varint(len(out_scriptpubkey)) + out_scriptpubkey
    )
    witness = (
        _varint(2)
        + _varint(len(der_sig)) + der_sig
        + _varint(len(redeemscript)) + redeemscript
    )
    raw_tx = (
        struct.pack("<i", 2)
        + b"\x00\x01"
        + b"\x01" + inp
        + b"\x01" + out
        + witness
        + struct.pack("<I", locktime)
    )
    return raw_tx.hex()
