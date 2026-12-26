#!/usr/bin/env bash
# Guardrail: every application PHP file parses (php -l). ThinkPHP core is vendored and skipped except its entry file.
set -uo pipefail
bad=0; n=0
while IFS= read -r f; do
  n=$((n+1))
  if ! out=$(php -l "$f" 2>&1); then bad=$((bad+1)); echo "FAIL $f"; echo "$out" | head -3; fi
done < <(git ls-files '*.php' | grep -v '^ThinkPHP/')
php -l ThinkPHP/ThinkPHP.php >/dev/null || { echo "FAIL ThinkPHP/ThinkPHP.php"; bad=$((bad+1)); }
echo "check-php: $n application PHP files, $bad failed"
[ $bad -eq 0 ]
