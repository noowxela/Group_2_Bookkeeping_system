# PHP syntax

Every application PHP file must parse before the app can run.

## Sub-features

- `syntax-controllers` controllers parse.
- `syntax-views` views parse.

## How to get to it (user POV)

- Run `php -l <file>`.

## Driving it with verify-doc

- `$V check`; expect `check-php: N application PHP files, 0 failed`.

## Gotchas

- Syntax OK does not mean the app runs on PHP 8.
