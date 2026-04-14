from pathlib import Path

from . import monitor


def main() -> None:
    log_dir = Path(__file__).resolve().parent.parent.parent
    monitor.run(log_dir)


if __name__ == "__main__":
    main()
