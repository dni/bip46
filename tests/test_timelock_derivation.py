from datetime import UTC, datetime

import pytest

from bip46 import (
    Bip46IndexError,
    Bip46TimeError,
    hdkey_scan_all,
    index_to_lockdate,
    lockdate_to_derivation_path,
)
from bip46.consts import MAX_INDEX

valid_dates = [
    (0, datetime(2020, 1, 1, tzinfo=UTC)),
    (959, datetime(2099, 12, 1, tzinfo=UTC)),
    (240, datetime(2040, 1, 1, tzinfo=UTC)),
]


class TestTimelockDerivation:

    @pytest.mark.parametrize(
        "lock_date",
        [
            datetime(2019, 12, 1, tzinfo=UTC),
            datetime(2100, 1, 1, tzinfo=UTC),
            datetime(1970, 1, 1, tzinfo=UTC),
        ],
    )
    def test_date_out_of_range(self, lock_date):
        with pytest.raises(Bip46TimeError):
            lockdate_to_derivation_path(lock_date)

    @pytest.mark.parametrize("index, lock_date", valid_dates)
    def test_date_in_range(self, index, lock_date):
        path = lockdate_to_derivation_path(lock_date, "mainnet")
        expected_path = f"m/84'/0'/0'/2/{index}"
        path = lockdate_to_derivation_path(lock_date, "testnet")
        expected_path = f"m/84'/1'/0'/2/{index}"
        assert path == expected_path

    @pytest.mark.parametrize("path, index, network", [
        ("m/84'/0'/0'/2/0", 0, "mainnet"),
        ("m/84'/1'/0'/2/0", 0, "testnet"),
        ("m/84'/1'/0'/2/0", 0, "regtest"),
    ])
    def test_timelock_derivation_path(self, path, index, network):
        date = index_to_lockdate(index)
        assert lockdate_to_derivation_path(date, network) == path


class TestTimelockIndexToDate:

    @pytest.mark.parametrize("index", [-1, 960])
    def test_index_out_of_range(self, index):
        with pytest.raises(Bip46IndexError):
            index_to_lockdate(index)

    @pytest.mark.parametrize("index, lock_date", valid_dates)
    def test_index_to_date(self, index, lock_date):
        assert index_to_lockdate(index) == lock_date


def test_hdkey_scan_all_includes_last_index(monkeypatch):
    scanned_indexes = []

    def mock_hdkey_scan(index, hdkey, network):
        scanned_indexes.append(index)
        return []

    monkeypatch.setattr("bip46.hdkey.hdkey_scan", mock_hdkey_scan)

    hdkey_scan_all(hdkey=None)

    assert scanned_indexes[0] == 0
    assert scanned_indexes[-1] == MAX_INDEX
    assert len(scanned_indexes) == MAX_INDEX + 1
