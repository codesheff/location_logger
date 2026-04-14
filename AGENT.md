# Location Logging

## Business Requirements

- An MVP of a session location logging app.
- This will be used to track how long a user works at particular office locations.
- Keep it simple.
- Log both the local and public IP addresses, plus the session start and end timestamps.
- One row per session. If the IP address changes mid-session, end that session and start a new one.

## Technical Details

- Whenever a user logs on to Windows, logs off from Windows, or their IP address changes, it should trigger a process that updates the log file.
- No admin access is available on target machines, so a Windows Service is not an option. Use a user-level approach (e.g. Task Scheduler with session triggers, or a startup script with a polling loop).

## Strategy

1. Write a plan with success criteria for each phase to be checked off. Include project scaffolding, including `.gitignore`, and rigorous unit testing.
2. Execute the plan, ensuring all criteria are met.
3. Carry out extensive integration testing and fix defects.
4. Only complete when the MVP is finished and tested.

## Coding Standards

1. Use Python.
2. Use uv to setup venv and install packages
3. Use the latest versions of libraries and idiomatic approaches as of today.
4. Keep it simple. NEVER over-engineer, ALWAYS simplify, and use NO unnecessary defensive programming. No extra features; focus on simplicity.
5. Be concise. Keep README minimal. IMPORTANT: no emojis ever.

## Additional Info

Question 1: Should the logging mechanism run as a background service/daemon, or is a scheduled/scripted approach acceptable?

Answer 1: It needs to capture whenever something in the session changes (logon, logoff, IP address change). What is the best way to do that?

Question 2: Where should the log file be stored (e.g., user directory, system directory, or a specific path)?

Answer 2: The log file should be stored in this project directory.

Question 3: Is there a preferred format for the log file (CSV, JSON, plain text)?

Answer 3: CSV is preferred.

Question 4: Should the application support multiple users on the same machine, or is it single-user only?

Answer 4: This is for single-user only.

Question 5: Are there any security or privacy requirements for storing IP addresses and session data?

Answer 5: No security requirements at the moment.

Question 6: Should the app log the local IP, the public IP, or both?

Answer 6: Record both the local and public IP address.

Question 7: Admin access is not available. How should the app run?

Answer 7: No admin access on target machines. Cannot install a Windows Service. Use a user-level mechanism.

Question 8: One row per session, or separate logon/logoff events?

Answer 8: One row per session (start timestamp, end timestamp, IPs).

Question 9: What happens if the IP address changes mid-session?

Answer 9: End the current session and start a new one.

