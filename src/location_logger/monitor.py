import signal
import sys
import time
from pathlib import Path

from . import ip_resolver, session_logger

DEFAULT_POLL_INTERVAL = 60


def run(log_dir: Path, poll_interval: int = DEFAULT_POLL_INTERVAL) -> None:
    """Main monitoring loop. Polls IPs and manages sessions."""
    current_ips: tuple[str, str] | None = None
    running = True

    def shutdown(_signum: int = 0, _frame: object = None) -> None:
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
    if sys.platform == "win32":
        signal.signal(signal.SIGBREAK, shutdown)

    # Start initial session
    try:
        current_ips = ip_resolver.get_ips()
    except Exception as e:
        print(f"Failed to get IPs on startup: {e}")
        return

    session_id = session_logger.next_session_id(log_dir)
    session_logger.start_session(session_id, current_ips[0], current_ips[1], log_dir)
    print(f"Session {session_id} started: local={current_ips[0]} public={current_ips[1]}")

    while running:
        time.sleep(poll_interval)
        if not running:
            break

        try:
            new_ips = ip_resolver.get_ips()
        except Exception as e:
            print(f"IP check failed: {e}")
            continue

        if new_ips != current_ips:
            # End old session, start new one
            session_logger.end_session(log_dir)
            print(f"Session {session_id} ended (IP changed)")
            current_ips = new_ips
            session_id = session_logger.next_session_id(log_dir)
            session_logger.start_session(
                session_id, current_ips[0], current_ips[1], log_dir
            )
            print(f"Session {session_id} started: local={current_ips[0]} public={current_ips[1]}")

    # Clean shutdown
    session_logger.end_session(log_dir)
    print(f"Session {session_id} ended (shutdown)")
