# Login and records (unverified runtime)

A user logs in, adds income/expense/transfer records, searches them and views charts.

## Sub-features

- `login` sign in.
- `add-record` add income/expense.
- `transfer` interbank transfer.
- `search` find records.
- `charts` view charts.

## How to get to it (user POV)

- Open `/index.php`, log in, use the menu.

## Driving it with verify-doc

- Not runnable here: needs PHP 7.x + MySQL. Record the attempt and the missing runtime.

## Gotchas

- History: several `fix`/`Revert` commits in 2020 around merges and translations; re-verify these flows on a PHP 7 stack after changes.
