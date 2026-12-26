# Group_2_Bookkeeping_system agent notes

ThinkPHP 3.2 bookkeeping web app (2020 group project).

## Verification and guardrails

Before claiming a change is done, prove it with `.cursor/skills/verify-Group_2_Bookkeeping_system/SKILL.md` (evidence in `/tmp/verify-Group_2_Bookkeeping_system-evidence/`).

| Rule | Enforced by |
| --- | --- |
| Every application PHP file parses | `bash scripts/check-php.sh`, run in CI |
| ThinkPHP 3.2 needs PHP 5.x/7.x + MySQL; it does not boot on PHP 8 | review only |
| Do not modify `.github/workflows/codeql-analysis.yml` unless the scan changes | review only |
