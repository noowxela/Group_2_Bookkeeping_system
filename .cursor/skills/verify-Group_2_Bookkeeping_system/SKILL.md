---
name: verify-Group_2_Bookkeeping_system
description: Verify the Group_2_Bookkeeping_system ThinkPHP bookkeeping web app by syntax-checking its PHP (the app needs PHP 5.x/7.x + MySQL, which the verification machine does not have). Use after editing Application/.
---

# Verify Group_2_Bookkeeping_system

`Group_2_Bookkeeping_system` is a 2020 group project: a ThinkPHP 3.2 bookkeeping web app (login/register, add income/expense/transfer, accounts/funds, categories, search, charts, push). Entry point `index.php`; controllers in `Application/Home/Controller/`, views in `Application/Home/View/`, DB config in `Application/Common/Conf/config.php` (local MySQL `xxjz`), schema in `xxjz.sql`.

**Runtime limit:** ThinkPHP 3.2 crashes on PHP 8 (`Cannot acquire reference to $GLOBALS`), and the verification machine has only PHP 8.4 and no MySQL. So the runnable proof is `php -l` on every application PHP file; browser journeys stay unverified until run on PHP 7.x with MySQL.

All commands run from the repo root. The helper is `.cursor/skills/verify-Group_2_Bookkeeping_system/scripts/verify-doc.py`.

```bash
V=.cursor/skills/verify-Group_2_Bookkeeping_system/scripts/verify-doc.py
```

Read `features/README.md` first, then the feature file for the behaviour you are proving.

## Launch

```bash
$V launch --evidence /tmp/verify-Group_2_Bookkeeping_system-evidence
```

- `launch` runs the PHP syntax check (`bash scripts/check-php.sh`) as the prepare step and saves it as `launch.log`. No server is started.

## Doctor

```bash
$V doctor
```

Read-only. Checks `launch` ran, `php` exists, and reports the PHP version (8.x cannot boot ThinkPHP 3.2).

## Drive

```bash
$V check                               # bash scripts/check-php.sh
$V run lint-one -- php -l Application/Home/Controller/AddController.class.php
```

On a machine with PHP 7.x and MySQL: import `xxjz.sql`, set DB credentials in `Application/Common/Conf/config.php`, run `php -S 127.0.0.1:8080`, open `/index.php` and log in. That path is not available here.

## Evidence

- Evidence goes to the `--evidence` directory (default `/tmp/verify-Group_2_Bookkeeping_system-evidence`), outside any scratch dir, so cleanup keeps it.
- Proof standard: exercise the real user path, capture the command, its stdout/stderr and exit code, and the resulting state.
- Save the syntax-check transcript.
- Browser flows (login, add record, charts) are **unverified** on this machine; list them as unverified target steps.

## Cleanup

```bash
$V cleanup
```

Removes scratch state and the state file; evidence is kept.

## Helpers

- `.cursor/skills/verify-Group_2_Bookkeeping_system/scripts/verify-doc.py` — executable helper. Commands: `launch`, `doctor`, `check`, `render`, `run`, `evidence`, `cleanup`, `status`.
