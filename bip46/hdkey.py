import hashlib
from dataclasses import dataclass

from bip32 import BIP32

from .consts import DEFAULT_NETWORK
from .exceptions import Bip46PathError

_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _b58encode(b: bytes) -> str:
    n = int.from_bytes(b, "big")
    s = ""
    while n:
        n, r = divmod(n, 58)
        s = _B58[r] + s
    return "1" * (len(b) - len(b.lstrip(b"\x00"))) + s


def _mnemonic_to_seed(mnemonic: str, passphrase: str = "") -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha512",
        mnemonic.encode("utf-8"),
        ("mnemonic" + passphrase).encode("utf-8"),
        2048,
    )


def _bip32_network(network: str) -> str:
    return "main" if network == "mainnet" else "test"


@dataclass
class HDKey:
    _bip32: BIP32

    @property
    def is_private(self) -> bool:
        return self._bip32.privkey is not None

    @property
    def depth(self) -> int:
        return self._bip32.depth

    @property
    def secret(self) -> bytes:
        return self._bip32.get_privkey_from_path("m")

    @property
    def wif(self) -> str:
        payload = b"\x80" + self.secret + b"\x01"  # compressed, mainnet version byte
        checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
        return _b58encode(payload + checksum)


def hdkey_from_seed(seed: bytes, network: str = DEFAULT_NETWORK) -> HDKey:
    return HDKey(BIP32.from_seed(seed, network=_bip32_network(network)))


def hdkey_from_mnemonic(mnemonic: str, network: str = DEFAULT_NETWORK) -> HDKey:
    return hdkey_from_seed(_mnemonic_to_seed(mnemonic), network)


def hdkey_from_xpub(xpub: str) -> HDKey:
    hdkey = HDKey(BIP32.from_xpub(xpub))
    if hdkey.is_private:
        raise Bip46PathError("Expected a public extended key")
    return hdkey


def hdkey_derive(hdkey: HDKey, path: str) -> HDKey:
    if not path.startswith("m"):
        raise Bip46PathError(f"Invalid Path, should start with `m`: {path}")
    if not path.endswith(f"/2/{path.split('/')[-1]}"):
        raise Bip46PathError(f"Invalid Path, should end with `/2/x`: {path}")
    if not hdkey.is_private:
        path = _account_xpub_path(hdkey, path)
        return HDKey(BIP32.from_xpub(hdkey._bip32.get_xpub_from_path(path)))
    return HDKey(BIP32.from_xpriv(hdkey._bip32.get_xpriv_from_path(path)))


def hdkey_to_pubkey(hdkey: HDKey) -> bytes:
    return hdkey._bip32.get_pubkey_from_path("m")


def _account_xpub_path(hdkey: HDKey, path: str) -> str:
    if hdkey.depth != 3:
        raise Bip46PathError(
            "Public derivation requires an account-level xpub for m/84'/coin'/0'"
        )
    parts = path.split("/")
    if len(parts) == 6 and all(part.endswith("'") for part in parts[1:4]):
        return "m/" + "/".join(parts[4:])
    if len(parts) == 3:
        return path
    raise Bip46PathError(
        "Public derivation requires an account-level xpub for m/84'/coin'/0' "
        "and a BIP46 path ending in /2/index"
    )
