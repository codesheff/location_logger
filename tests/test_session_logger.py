import csv
from pathlib import Path

from location_logger.session_logger import (
    FIELDNAMES,
    start_session,
    end_session,
    next_session_id,
)


def _read_csv(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def test_start_session_creates_file(tmp_path):
    start_session(1, "10.0.0.1", "1.2.3.4", tmp_path)
    rows = _read_csv(tmp_path / "sessions.csv")
    assert len(rows) == 1
    assert rows[0]["session_id"] == "1"
    assert rows[0]["local_ip"] == "10.0.0.1"
    assert rows[0]["public_ip"] == "1.2.3.4"
    assert rows[0]["start_time"] != ""
    assert rows[0]["end_time"] == ""


def test_start_session_appends(tmp_path):
    start_session(1, "10.0.0.1", "1.2.3.4", tmp_path)
    start_session(2, "10.0.0.2", "5.6.7.8", tmp_path)
    rows = _read_csv(tmp_path / "sessions.csv")
    assert len(rows) == 2
    assert rows[1]["session_id"] == "2"


def test_start_session_writes_header_once(tmp_path):
    start_session(1, "10.0.0.1", "1.2.3.4", tmp_path)
    start_session(2, "10.0.0.2", "5.6.7.8", tmp_path)
    with open(tmp_path / "sessions.csv") as f:
        lines = f.readlines()
    header_count = sum(1 for line in lines if line.startswith("session_id"))
    assert header_count == 1


def test_end_session(tmp_path):
    start_session(1, "10.0.0.1", "1.2.3.4", tmp_path)
    end_session(tmp_path)
    rows = _read_csv(tmp_path / "sessions.csv")
    assert rows[0]["end_time"] != ""


def test_end_session_no_file(tmp_path):
    # Should not raise
    end_session(tmp_path)


def test_end_session_already_ended(tmp_path):
    start_session(1, "10.0.0.1", "1.2.3.4", tmp_path)
    end_session(tmp_path)
    first_end = _read_csv(tmp_path / "sessions.csv")[0]["end_time"]
    end_session(tmp_path)
    second_end = _read_csv(tmp_path / "sessions.csv")[0]["end_time"]
    assert first_end == second_end


def test_next_session_id_empty(tmp_path):
    assert next_session_id(tmp_path) == 1


def test_next_session_id_with_rows(tmp_path):
    start_session(1, "10.0.0.1", "1.2.3.4", tmp_path)
    start_session(2, "10.0.0.2", "5.6.7.8", tmp_path)
    assert next_session_id(tmp_path) == 3


def test_csv_fieldnames(tmp_path):
    start_session(1, "10.0.0.1", "1.2.3.4", tmp_path)
    with open(tmp_path / "sessions.csv", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == FIELDNAMES
