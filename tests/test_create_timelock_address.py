from dataclasses import dataclass
from datetime import UTC, datetime

import pytest
import test_vectors as data

from bip46 import (
    Bip46PathError,
    create_redeemscript,
    hdkey_derive,
    hdkey_from_mnemonic,
    hdkey_from_xpub,
    hdkey_to_pubkey,
    lockdate_to_derivation_path,
    redeemscript_address,
    redeemscript_pubkey,
)


@dataclass
class Expected:
    network: str
    unix_locktime: int
    derived_public_key: str
    derived_private_key: str
    script_pubkey: str
    address: str
    redeem_script: str
    path: str


def _assert_script(lock_date: datetime, expected: Expected):
    unix_locktime = int(lock_date.timestamp())
    assert expected.unix_locktime == unix_locktime

    lock_path = lockdate_to_derivation_path(lock_date, network=expected.network)
    assert expected.path == lock_path

    hdkey = hdkey_from_mnemonic(data.mnemonic, network=expected.network)
    redeem_child = hdkey_derive(hdkey, lock_path)
    redeem_pub_key = hdkey_to_pubkey(redeem_child)

    assert expected.derived_public_key == redeem_pub_key.hex()
    assert expected.derived_private_key == redeem_child.wif

    redeem_script = create_redeemscript(lock_date, redeem_pub_key)
    assert expected.redeem_script == redeem_script.hex()

    pubkey = redeemscript_pubkey(redeem_script)
    assert expected.script_pubkey == pubkey.hex()

    address = redeemscript_address(pubkey, network=expected.network)
    assert expected.address == address


class TestCreateTimelockAddress:
    """Test vectors for creating timelock addresses"""

    def test_create_first_timelock_address(self):
        lock_date = datetime(2020, 1, 1, tzinfo=UTC)
        expected = Expected(
            network=data.network,
            path="m/84'/0'/0'/2/0",
            unix_locktime=data.first_unix_locktime,
            derived_public_key=data.first_derived_public_key,
            derived_private_key=data.first_derived_private_key,
            script_pubkey=data.first_script_pubkey,
            address=data.first_address,
            redeem_script=data.first_redeemscript,
        )
        _assert_script(lock_date, expected)

    def test_create_second_timelock_address(self):
        lock_date = datetime(2020, 2, 1, tzinfo=UTC)
        expected = Expected(
            network=data.network,
            path="m/84'/0'/0'/2/1",
            unix_locktime=data.second_unix_locktime,
            derived_public_key=data.second_derived_public_key,
            derived_private_key=data.second_derived_private_key,
            script_pubkey=data.second_script_pubkey,
            address=data.second_address,
            redeem_script=data.second_redeemscript,
        )
        _assert_script(lock_date, expected)

    def test_create_third_timelock_address(self):
        lock_date = datetime(2040, 1, 1, tzinfo=UTC)
        expected = Expected(
            network=data.network,
            path="m/84'/0'/0'/2/240",
            unix_locktime=data.third_unix_locktime,
            derived_public_key=data.third_derived_public_key,
            derived_private_key=data.third_derived_private_key,
            script_pubkey=data.third_script_pubkey,
            address=data.third_address,
            redeem_script=data.third_redeemscript,
        )
        _assert_script(lock_date, expected)

    def test_create_last_timelock_address(self):
        lock_date = datetime(2099, 12, 1, tzinfo=UTC)
        expected = Expected(
            network=data.network,
            path="m/84'/0'/0'/2/959",
            unix_locktime=data.last_unix_locktime,
            derived_public_key=data.last_derived_public_key,
            derived_private_key=data.last_derived_private_key,
            script_pubkey=data.last_script_pubkey,
            address=data.last_address,
            redeem_script=data.last_redeemscript,
        )
        _assert_script(lock_date, expected)

    @pytest.mark.parametrize(
        "lock_date, expected",
        [
            (
                datetime(2020, 1, 1, tzinfo=UTC),
                Expected(
                    network=data.testnet_network,
                    path="m/84'/1'/0'/2/0",
                    unix_locktime=data.first_unix_locktime,
                    derived_public_key=data.testnet_first_derived_public_key,
                    derived_private_key=data.testnet_first_derived_private_key,
                    script_pubkey=data.testnet_first_script_pubkey,
                    address=data.testnet_first_address,
                    redeem_script=data.testnet_first_redeemscript,
                ),
            ),
            (
                datetime(2020, 2, 1, tzinfo=UTC),
                Expected(
                    network=data.testnet_network,
                    path="m/84'/1'/0'/2/1",
                    unix_locktime=data.second_unix_locktime,
                    derived_public_key=data.testnet_second_derived_public_key,
                    derived_private_key=data.testnet_second_derived_private_key,
                    script_pubkey=data.testnet_second_script_pubkey,
                    address=data.testnet_second_address,
                    redeem_script=data.testnet_second_redeemscript,
                ),
            ),
            (
                datetime(2040, 1, 1, tzinfo=UTC),
                Expected(
                    network=data.testnet_network,
                    path="m/84'/1'/0'/2/240",
                    unix_locktime=data.third_unix_locktime,
                    derived_public_key=data.testnet_third_derived_public_key,
                    derived_private_key=data.testnet_third_derived_private_key,
                    script_pubkey=data.testnet_third_script_pubkey,
                    address=data.testnet_third_address,
                    redeem_script=data.testnet_third_redeemscript,
                ),
            ),
            (
                datetime(2099, 12, 1, tzinfo=UTC),
                Expected(
                    network=data.testnet_network,
                    path="m/84'/1'/0'/2/959",
                    unix_locktime=data.last_unix_locktime,
                    derived_public_key=data.testnet_last_derived_public_key,
                    derived_private_key=data.testnet_last_derived_private_key,
                    script_pubkey=data.testnet_last_script_pubkey,
                    address=data.testnet_last_address,
                    redeem_script=data.testnet_last_redeemscript,
                ),
            ),
        ],
    )
    def test_create_testnet_timelock_addresses(self, lock_date, expected):
        _assert_script(lock_date, expected)

    @pytest.mark.parametrize(
        "lock_date, expected",
        [
            (
                datetime(2020, 1, 1, tzinfo=UTC),
                Expected(
                    network=data.regtest_network,
                    path="m/84'/1'/0'/2/0",
                    unix_locktime=data.first_unix_locktime,
                    derived_public_key=data.regtest_first_derived_public_key,
                    derived_private_key=data.regtest_first_derived_private_key,
                    script_pubkey=data.regtest_first_script_pubkey,
                    address=data.regtest_first_address,
                    redeem_script=data.regtest_first_redeemscript,
                ),
            ),
            (
                datetime(2020, 2, 1, tzinfo=UTC),
                Expected(
                    network=data.regtest_network,
                    path="m/84'/1'/0'/2/1",
                    unix_locktime=data.second_unix_locktime,
                    derived_public_key=data.regtest_second_derived_public_key,
                    derived_private_key=data.regtest_second_derived_private_key,
                    script_pubkey=data.regtest_second_script_pubkey,
                    address=data.regtest_second_address,
                    redeem_script=data.regtest_second_redeemscript,
                ),
            ),
            (
                datetime(2040, 1, 1, tzinfo=UTC),
                Expected(
                    network=data.regtest_network,
                    path="m/84'/1'/0'/2/240",
                    unix_locktime=data.third_unix_locktime,
                    derived_public_key=data.regtest_third_derived_public_key,
                    derived_private_key=data.regtest_third_derived_private_key,
                    script_pubkey=data.regtest_third_script_pubkey,
                    address=data.regtest_third_address,
                    redeem_script=data.regtest_third_redeemscript,
                ),
            ),
            (
                datetime(2099, 12, 1, tzinfo=UTC),
                Expected(
                    network=data.regtest_network,
                    path="m/84'/1'/0'/2/959",
                    unix_locktime=data.last_unix_locktime,
                    derived_public_key=data.regtest_last_derived_public_key,
                    derived_private_key=data.regtest_last_derived_private_key,
                    script_pubkey=data.regtest_last_script_pubkey,
                    address=data.regtest_last_address,
                    redeem_script=data.regtest_last_redeemscript,
                ),
            ),
        ],
    )
    def test_create_regtest_timelock_addresses(self, lock_date, expected):
        _assert_script(lock_date, expected)

    def test_create_first_timelock_address_from_account_xpub(self):
        account_xpub = (
            "xpub6CatWdiZiodmUeTDp8LT5or8nmbKNcuyvz7WyksVFkKB4RHwCD3X"
            "yuvPEbvqAQY3rAPshWcMLoP2fMFMKHPJ4ZeZXYVUhLv1VMrjPC7PW6V"
        )
        lock_date = datetime(2020, 1, 1, tzinfo=UTC)
        lock_path = lockdate_to_derivation_path(lock_date, network=data.network)

        account_key = hdkey_from_xpub(account_xpub)
        redeem_child = hdkey_derive(account_key, lock_path)
        redeem_pub_key = hdkey_to_pubkey(redeem_child)

        assert data.first_derived_public_key == redeem_pub_key.hex()

        redeem_script = create_redeemscript(lock_date, redeem_pub_key)
        assert data.first_redeemscript == redeem_script.hex()

        pubkey = redeemscript_pubkey(redeem_script)
        assert data.first_script_pubkey == pubkey.hex()
        assert data.first_address == redeemscript_address(pubkey, network=data.network)

    def test_master_xpub_cannot_derive_hardened_bip46_path(self):
        lock_date = datetime(2020, 1, 1, tzinfo=UTC)
        lock_path = lockdate_to_derivation_path(lock_date, network=data.network)

        master_key = hdkey_from_xpub(data.rootpub)

        with pytest.raises(Bip46PathError):
            hdkey_derive(master_key, lock_path)
