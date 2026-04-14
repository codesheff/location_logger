import csv
from datetime import datetime, timezone
from pathlib import Path

FIELDNAMES = ["session_id", "local_ip", "public_ip", "start_time", "end_time"]


def _csv_path(log_dir: Path) -> Path:
    return log_dir / "sessions.csv"


def start_session(
    session_id: int, local_ip: str, public_ip: str, log_dir: Path
) -> None:
    """Append a new session row with an empty end_time."""
    path = _csv_path(log_dir)
    write_header = not path.exists()
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if write_header:
            writer.writeheader()
        writer.writerow(
            {
                "session_id": session_id,
                "local_ip": local_ip,
                "public_ip": public_ip,
                "start_time": datetime.now(timezone.utc).isoformat(),
                "end_time": "",
            }
        )


def end_session(log_dir: Path) -> None:
    """Set end_time on the last row (the open session)."""
    path = _csv_path(log_dir)
    if not path.exists():
        return
    rows = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if not rows or rows[-1]["end_time"]:
        return
    rows[-1]["end_time"] = datetime.now(timezone.utc).isoformat()
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def next_session_id(log_dir: Path) -> int:
    """Return the next session_id (max existing + 1, or 1)."""
    path = _csv_path(log_dir)
    if not path.exists():
        return 1
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        ids = [int(row["session_id"]) for row in reader]
    return max(ids) + 1 if ids else 1
