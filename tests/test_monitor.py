import csv
import signal
from unittest.mock import patch, MagicMock

from location_logger.monitor import run


def _read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def test_run_starts_and_stops_session(tmp_path):
    """Monitor starts a session, then shuts down cleanly."""
    call_count = 0

    def fake_sleep(_interval):
        nonlocal call_count
        call_count += 1
        # Simulate SIGINT after first sleep
        signal.raise_signal(signal.SIGINT)

    with (
        patch("location_logger.monitor.ip_resolver.get_ips", return_value=("10.0.0.1", "1.2.3.4")),
        patch("location_logger.monitor.time.sleep", side_effect=fake_sleep),
    ):
        run(tmp_path)

    rows = _read_csv(tmp_path / "sessions.csv")
    assert len(rows) == 1
    assert rows[0]["session_id"] == "1"
    assert rows[0]["end_time"] != ""


def test_run_ip_change_creates_new_session(tmp_path):
    """When IP changes, old session ends and new one starts."""
    ip_sequence = [("10.0.0.1", "1.2.3.4"), ("10.0.0.2", "5.6.7.8")]
    call_index = 0

    def fake_get_ips():
        nonlocal call_index
        idx = min(call_index, len(ip_sequence) - 1)
        call_index += 1
        return ip_sequence[idx]

    sleep_count = 0

    def fake_sleep(_interval):
        nonlocal sleep_count
        sleep_count += 1
        if sleep_count >= 2:
            signal.raise_signal(signal.SIGINT)

    with (
        patch("location_logger.monitor.ip_resolver.get_ips", side_effect=fake_get_ips),
        patch("location_logger.monitor.time.sleep", side_effect=fake_sleep),
    ):
        run(tmp_path)

    rows = _read_csv(tmp_path / "sessions.csv")
    assert len(rows) == 2
    # First session ended
    assert rows[0]["end_time"] != ""
    assert rows[0]["local_ip"] == "10.0.0.1"
    # Second session with new IP, also ended on shutdown
    assert rows[1]["local_ip"] == "10.0.0.2"
    assert rows[1]["end_time"] != ""


def test_run_ip_check_failure_continues(tmp_path):
    """If IP check fails mid-run, monitor continues with current session."""
    call_count = 0

    def failing_then_ok():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return ("10.0.0.1", "1.2.3.4")  # startup
        raise Exception("network error")

    sleep_count = 0

    def fake_sleep(_interval):
        nonlocal sleep_count
        sleep_count += 1
        if sleep_count >= 2:
            signal.raise_signal(signal.SIGINT)

    with (
        patch("location_logger.monitor.ip_resolver.get_ips", side_effect=failing_then_ok),
        patch("location_logger.monitor.time.sleep", side_effect=fake_sleep),
    ):
        run(tmp_path)

    rows = _read_csv(tmp_path / "sessions.csv")
    assert len(rows) == 1
    assert rows[0]["end_time"] != ""


def test_run_startup_failure(tmp_path, capsys):
    """If IPs can't be resolved on startup, monitor exits."""
    with patch("location_logger.monitor.ip_resolver.get_ips", side_effect=Exception("no network")):
        run(tmp_path)

    assert not (tmp_path / "sessions.csv").exists()
    captured = capsys.readouterr()
    assert "Failed to get IPs" in captured.out


def test_run_multiple_rapid_ip_changes(tmp_path):
    """Multiple IP changes produce multiple sessions."""
    ips = [
        ("10.0.0.1", "1.1.1.1"),
        ("10.0.0.2", "2.2.2.2"),
        ("10.0.0.3", "3.3.3.3"),
        ("10.0.0.4", "4.4.4.4"),
    ]
    call_index = 0

    def fake_get_ips():
        nonlocal call_index
        idx = min(call_index, len(ips) - 1)
        call_index += 1
        return ips[idx]

    sleep_count = 0

    def fake_sleep(_interval):
        nonlocal sleep_count
        sleep_count += 1
        if sleep_count >= 4:
            signal.raise_signal(signal.SIGINT)

    with (
        patch("location_logger.monitor.ip_resolver.get_ips", side_effect=fake_get_ips),
        patch("location_logger.monitor.time.sleep", side_effect=fake_sleep),
    ):
        run(tmp_path)

    rows = _read_csv(tmp_path / "sessions.csv")
    assert len(rows) == 4
    for row in rows:
        assert row["end_time"] != ""
