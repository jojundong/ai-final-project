import pytest

import main


@pytest.fixture
def sleep_config():
	return {
		"이름": "수면기록",
		"날짜열": "날짜",
		"분류열": "구분",
		"수치열": "시간",
		"단위": "시간",
		"최댓값": 8,
	}


def test_valid_row_is_kept(sleep_config):
	rows = [{"날짜": "2026-03-04", "구분": "밤잠", "시간": "8"}]

	kept, discarded = main.정제(rows, sleep_config)

	assert kept == [("2026-03-04", "밤잠", 8)]
	assert sum(discarded.values()) == 0


def test_blank_numeric_value_is_discarded(sleep_config):
	rows = [{"날짜": "2026-03-14", "구분": "낮잠", "시간": ""}]

	kept, discarded = main.정제(rows, sleep_config)

	assert kept == []
	assert discarded["수치가 비어 있음"] == 1


def test_maximum_is_inclusive_and_larger_value_is_discarded(sleep_config):
	rows = [
		{"날짜": "2026-03-04", "구분": "밤잠", "시간": "8"},
		{"날짜": "2026-03-05", "구분": "밤잠", "시간": "9"},
	]

	kept, discarded = main.정제(rows, sleep_config)

	assert kept == [("2026-03-04", "밤잠", 8)]
	assert discarded["범위 밖"] == 1


def test_overnight_time_range_is_converted_to_hours(sleep_config):
	rows = [{"날짜": "2026-03-15", "구분": "낮잠", "시간": "23:30~00:30"}]

	kept, discarded = main.정제(rows, sleep_config)

	assert kept == [("2026-03-15", "낮잠", 1)]
	assert sum(discarded.values()) == 0


def test_missing_file_raises_file_not_found_error(tmp_path):
	missing_file = tmp_path / "missing.csv"

	with pytest.raises(FileNotFoundError):
		main.읽기(missing_file)
