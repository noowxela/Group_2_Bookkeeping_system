# Group_2_Bookkeeping_system verification map

This directory is the maintained source for verifying the user-facing behaviour of `Group_2_Bookkeeping_system`. Read this index first, then open the feature file for the behaviour you are proving.

## Baseline preconditions

- `$V launch --evidence /tmp/verify-Group_2_Bookkeeping_system-evidence`, then `$V doctor`.

## Proof and skip reporting

- Capture the user action and the resulting state, not only the final screen.
- Name artifacts with the feature id, e.g. `<feature>-01-before.png`, `<feature>-02-after.png`.
- Report an unreachable path with the attempted command and the unmet precondition. Do not report a skipped entry point as verified through a different path.
- Never weaken a journey to make it pass; record the failure and the reason in that feature's `Gotchas`.

## Features

- [PHP syntax](./php-syntax.md) — application PHP parses
- [Login and records (unverified runtime)](./login-and-records.md) — login, add income/expense/transfer, search, charts
