from base64 import b64encode
from datetime import UTC, datetime

import test_vectors as data

from bip46 import (
    create_certificate_message,
    hdkey_derive,
    hdkey_from_mnemonic,
    hdkey_to_pubkey,
    lockdate_to_derivation_path,
    recover_from_signature_and_message,
    sign_certificate_message,
    verify_certificate,
)
from bip46.certificate import prepare_certificate_message


class TestCertificateMessage:
    """Test vectors for creating timelock addresses"""

    def test_create_certificate_message(self):
        message = create_certificate_message(data.first_certificate_public_key)
        assert data.first_certificate_message == message
        message_hash = prepare_certificate_message(message)
        assert data.first_certificate_message_hash == message_hash.hex()


    def test_sign_certificate_message(self):
        hdkey = hdkey_from_mnemonic(data.mnemonic, data.network)
        lock_date = datetime(2020, 1, 1, tzinfo=UTC)
        lock_path = lockdate_to_derivation_path(lock_date, data.network)
        redeem_child = hdkey_derive(hdkey, lock_path)
        redeem_pub_key = hdkey_to_pubkey(redeem_child)

        assert redeem_pub_key.hex() == data.first_derived_public_key

        sig = sign_certificate_message(redeem_child.secret, data.first_message)

        recovered_pub_key = recover_from_signature_and_message(
            b64encode(sig).decode(), data.first_message
        )
        assert recovered_pub_key.hex() == redeem_pub_key.hex()

        recovered_pubkey2 = recover_from_signature_and_message(
            data.first_signature, data.first_message
        )
        assert recovered_pubkey2.hex() == redeem_pub_key.hex()

        recovered_pubkey3 = recover_from_signature_and_message(
            data.first_certificate_signature, data.first_certificate_message
        )
        assert recovered_pubkey3.hex() == redeem_pub_key.hex()

    def test_verify_certificate(self):
        hdkey = hdkey_from_mnemonic(data.mnemonic, data.network)
        lock_date = datetime(2020, 1, 1, tzinfo=UTC)
        lock_path = lockdate_to_derivation_path(lock_date, data.network)
        redeem_child = hdkey_derive(hdkey, lock_path)
        timelock_pubkey = hdkey_to_pubkey(redeem_child)

        # cert pubkey is a different key from the timelock pubkey
        assert data.first_certificate_public_key != data.first_derived_public_key

        # sign first_certificate_message (identity/cert pubkey) with timelock key
        sig = sign_certificate_message(
            redeem_child.secret, data.first_certificate_message
        )
        sig_b64 = b64encode(sig).decode()

        assert verify_certificate(
            sig_b64, data.first_certificate_public_key, timelock_pubkey
        )

        # pre-computed vector must also verify
        assert verify_certificate(
            data.first_certificate_signature,
            data.first_certificate_public_key,
            timelock_pubkey,
        )

        # wrong timelock pubkey must not verify
        wrong_pubkey = bytes(33)
        assert not verify_certificate(
            sig_b64, data.first_certificate_public_key, wrong_pubkey
        )

    def test_verify_certificate_multiple_cert_pubkeys_same_lock(self):
        # One timelock key certifies several different identity pubkeys.
        # Each cert message is different; all are signed by the same timelock key.
        hdkey = hdkey_from_mnemonic(data.mnemonic, data.network)
        lock_date = datetime(2020, 1, 1, tzinfo=UTC)
        lock_path = lockdate_to_derivation_path(lock_date, data.network)
        redeem_child = hdkey_derive(hdkey, lock_path)
        timelock_pubkey = hdkey_to_pubkey(redeem_child)

        cert_pubkeys = [
            data.first_certificate_public_key,
            data.second_derived_public_key,
            data.third_derived_public_key,
        ]

        # every cert pubkey must be distinct from the timelock pubkey
        for cert_pubkey in cert_pubkeys:
            assert cert_pubkey != data.first_derived_public_key

        # sign a certificate for each identity pubkey with the same timelock key
        for cert_pubkey in cert_pubkeys:
            msg = create_certificate_message(cert_pubkey)
            sig = sign_certificate_message(redeem_child.secret, msg)
            sig_b64 = b64encode(sig).decode()
            assert verify_certificate(sig_b64, cert_pubkey, timelock_pubkey)
            # a cert for one identity must not verify against another identity pubkey
            other_pubkey = next(p for p in cert_pubkeys if p != cert_pubkey)
            assert not verify_certificate(sig_b64, other_pubkey, timelock_pubkey)
