# Location Logger

Tracks work sessions by logging local and public IP addresses with start/end timestamps.

## Setup

```
uv sync
```

## Run

```
uv run location-logger
```

## Task Scheduler (auto-start at logon)

1. Open Task Scheduler (no admin required for user tasks)
2. Create Basic Task -> "Location Logger"
3. Trigger: "When I log on"
4. Action: Start a program
   - Program: path to `uv.exe`
   - Arguments: `run location-logger`
   - Start in: this project directory
