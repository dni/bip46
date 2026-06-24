from base64 import b64decode
from hashlib import sha256

from coincurve import PrivateKey, PublicKey

from .exceptions import Bip46RecoverPubkeyError


def create_certificate_message(
    pubkey: str,
    message: str = "fidelity-bond-cert",
    expiry: int = 375
) -> str:
    """Create a certificate message for a BIP46 timelock"""
    return f"{message}|{pubkey}|{expiry}"


def prepare_certificate_message(message: str) -> bytes:
    """ message hash for signing """
    msg = message.encode()
    prefix = b"\x18Bitcoin Signed Message:\n"
    data = prefix + bytes([len(msg)]) + msg
    return sha256(sha256(data).digest()).digest()


def sign_certificate_message(private_key: bytes, message: str) -> bytes:
    """Sign a certificate message for a BIP46 timelock"""
    message_hash = prepare_certificate_message(message)
    raw = PrivateKey(private_key).sign_recoverable(message_hash, hasher=None)
    # coincurve format: [r(32)+s(32)+recid(1)]; Bitcoin format: [recid+31][r+s]
    return bytes([raw[64] + 31]) + raw[:64]


def convert_recoverable_message_signature(sig_base64: str) -> tuple[bytes, int, bool]:
    """ Convert a recoverable signature to a normal signature """
    sig = b64decode(sig_base64)
    if len(sig) != 65:
        raise Bip46RecoverPubkeyError("Invalid signature length")
    header = int(sig[0])
    if header < 27 or header > 42:
        raise Bip46RecoverPubkeyError(f"Header out of range: {header}")
    r = sig[1:33]
    s = sig[33:]
    compressed = False
    if(header >= 39): # this is a bech32 signature
        header -= 12
        compressed = True
    # this is a segwit p2sh signature
    elif header >= 35:
        header -= 8
        compressed = True
    # this is a compressed key signature
    elif header >= 31:
        compressed = True
        header -= 4
    rec_id = header - 27
    return r + s, rec_id, compressed


def recover_from_signature_and_message(sig_base64: str, message: str) -> bytes:
    """Recover a pubkey from signature and message"""
    message_hash = prepare_certificate_message(message)
    compact, recid, _ = convert_recoverable_message_signature(sig_base64)
    # coincurve expects [r(32)+s(32)+recid(1)]
    recoverable = compact + bytes([recid])
    pubkey = PublicKey.from_signature_and_message(
        recoverable, message_hash, hasher=None
    )
    return pubkey.format(compressed=True)


def verify_certificate(
    sig_base64: str,
    cert_pubkey: str,
    timelock_pubkey: bytes,
    message: str = "fidelity-bond-cert",
    expiry: int = 375,
) -> bool:
    """Verify a fidelity bond certificate.

    Reconstructs the certificate message from cert_pubkey and expiry, recovers
    the signing pubkey from sig_base64, and checks it matches timelock_pubkey.
    """
    certificate_message = create_certificate_message(cert_pubkey, message, expiry)
    recovered = recover_from_signature_and_message(sig_base64, certificate_message)
    return recovered == timelock_pubkey
