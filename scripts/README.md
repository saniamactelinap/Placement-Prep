# Automation & Validation Scripts

All scripts use **Python 3 standard library only** (no external packages required) and work on Windows (`py scripts/...`) and Linux CI (`python3 scripts/...`).

---

## Available Scripts

| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| `validate_java.py` | Compiles every `.java` file independently in isolated temp dirs and runs test cases when present | `py scripts/validate_java.py` |
| `repository_health_check.py` | Validates required files, tracker markers, duplicate folders, junk files, secrets, and problem package completeness | `py scripts/repository_health_check.py` |
| `update_progress.py` | Computes verified counts from actual repo contents and updates `PROGRESS.md` | `py scripts/update_progress.py --dry-run` |
| `commit_helper.py` | Inspects Git state, runs safety checks, suggests conventional commits, and enforces `MANUAL` default mode | `py scripts/commit_helper.py status` |

---

## Automation Configuration (`scripts/automation_config.json`)

Default mode is **`MANUAL`**.
- `MANUAL`: Never commits or pushes automatically. Inspects, validates, and previews commands.
- `VERIFIED_AUTO_COMMIT`: Allows `commit_helper.py run` to commit after all checks pass.
- `VERIFIED_AUTO_PUSH`: Allows `commit_helper.py run` to commit and push (`git push origin main`, never `--force`) after all checks pass.

Runtime logs are written to `.automation_logs/activity.jsonl` (gitignored) so recording automation activity never leaves uncommitted dirty files after a commit.
