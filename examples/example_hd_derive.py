""" HD key derivation example """
from bip46 import hdkey_derive, hdkey_from_mnemonic, hdkey_to_pubkey

mnemonic = (
    "abandon abandon abandon abandon abandon abandon"
    " abandon abandon abandon abandon abandon about"
)
print(f"mnemonic: {mnemonic}")

hdkey = hdkey_from_mnemonic(mnemonic, network="testnet")

path = "m/84'/1'/0'/2/0"
derived = hdkey_derive(hdkey, path)

print(f"path: {path}")
print(f"Derived private key: {derived.secret.hex()}")
print(f"Derived public key: {hdkey_to_pubkey(derived).hex()}")
