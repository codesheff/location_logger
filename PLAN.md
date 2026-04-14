# Plan

## Phase 1: Project Scaffolding

- [x] Initialize project directory structure
- [x] Set up `uv` venv and `pyproject.toml`
- [x] Create `.gitignore` (Python defaults, venv, CSV log files)
- [x] Create minimal `README.md`
- [x] Create empty `src/location_logger/` package with `__init__.py`
- [x] Create `tests/` directory with `__init__.py`

**Success criteria:** `uv sync` succeeds, project structure is clean, `.gitignore` covers all generated files.

## Phase 2: Core Logic

- [x] `ip_resolver.py` -- get local IP (`socket.gethostbyname`) and public IP (HTTP request to a public API like `https://api.ipify.org`)
- [x] `session_logger.py` -- append/update rows in a CSV file with columns: `session_id, local_ip, public_ip, start_time, end_time`
  - Start a session: write a row with start_time, IPs, and empty end_time
  - End a session: update the last open row's end_time
- [x] `monitor.py` -- polling loop that:
  1. On startup, records current IPs and starts a new session
  2. Polls local and public IPs at a configurable interval (default: 60s)
  3. If either IP changes, ends the current session and starts a new one
  4. On clean shutdown (SIGINT/SIGTERM, or Windows console close), ends the current session

**Success criteria:** Each module works independently. IP resolution returns valid addresses. CSV is written correctly with proper start/end times. IP change triggers a new session row.

## Phase 3: Unit Tests

- [x] Test `ip_resolver.py` -- mock network calls, verify local and public IP retrieval
- [x] Test `session_logger.py` -- verify CSV creation, row append, end-time update, file format
- [x] Test `monitor.py` -- mock IP resolver, simulate IP change mid-session, verify correct session transitions
- [x] Test edge cases: public IP service unreachable, CSV file doesn't exist yet, multiple rapid IP changes

**Success criteria:** All unit tests pass. Core logic is fully covered by mocks/fakes with no real network or file I/O in unit tests.

## Phase 4: Entry Point and Task Scheduler Integration

- [x] `__main__.py` -- entry point that runs the monitor polling loop
- [x] Document how to set up Windows Task Scheduler to run the script at logon (no admin required)
- [x] Handle graceful shutdown on logoff (Windows console close event via `signal` or `win32api.SetConsoleCtrlHandler`)

**Success criteria:** `python -m location_logger` starts monitoring and writes to CSV. Script exits cleanly on Ctrl+C or logoff. Task Scheduler setup is documented.

## Phase 5: Integration Testing

- [x] Run the app end-to-end: start, verify CSV row written with correct IPs and start_time
- [x] Simulate IP change (e.g. toggle network adapter), verify old session ended and new session started
- [x] Kill the process, verify end_time is written for the last session
- [x] Verify CSV file is valid and parseable
- [x] Fix any defects found

**Success criteria:** Full end-to-end flow works. CSV output is correct and complete. No data loss on shutdown.
