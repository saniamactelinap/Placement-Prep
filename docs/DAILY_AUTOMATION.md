# Autonomous Placement Preparation Automation (19 Deliverables / Day)

This repository uses a 100% free, zero-API, GitHub-hosted **GitHub Actions** pipeline targeting **~500 meaningful commits in December 2026** (19 verified deliverables across 4 daily sessions) without requiring your computer, IDE, or Antigravity to be open.

---

## 1. Four Independent Schedules & Deliverables

`.github/workflows/daily-preparation.yml` defines four independent `schedule` entries resolved strictly via `github.event.schedule` (never from runner wall-clock hour):

| Cron (UTC) | IST Time | Session | Domain | Deliverables (Separate Commits) |
| :--- | :---: | :---: | :--- | :---: |
| `30 0 * * *` | 6:00 AM | **Morning** | Java & Core Java | **5:** `Concept.md`, `Main.java`, `DryRun.md`, `InterviewQA.md`, `tests/UnitTest.java` |
| `30 7 * * *` | 1:00 PM | **Afternoon** | DSA & Coding | **5:** `README.md`, `Optimal.java`, `DryRun.md`, `Complexity.md`, `TestCases.md` |
| `30 11 * * *` | 5:00 PM | **Evening** | SQL & DBMS | **4:** `schema.sql`, `joins_exercises.sql`, `subqueries_exercises.sql`, `solutions.sql` + `README.md` |
| `30 14 * * *` | 8:00 PM | **Night** | CS, Aptitude, DTCC & Interviews | **5:** `CS_Notes.md`, `Aptitude_Drill.md`, `DTCC_Prep.md`, `Revision_QA.md`, `Scenario_Walkthrough.md` |

Total = **19 distinct, validated deliverables (19 commits) per day**.

---

## 2. Validation & Commit Guarantees

Before any commit is created, every run executes:
1. `python3 -m unittest discover -s tests -p "test_*.py" -v`
2. `python3 scripts/validate_java.py` (compiles and runs `Main.java`, `tests/UnitTest.java`, and DSA `Optimal.java` against `TestCases.md` in isolated temp dirs)
3. `python3 scripts/validate_sql.py` (executes SQL `schema.sql` + `solutions.sql` inside an isolated SQLite `:memory:` database)
4. `python3 scripts/repository_health_check.py` (verifies required files, markers, and zero secrets/junk)

Safeguards:
- **No hidden skips or failed pushes:** Duplicate slot skips fail via `--fail-on-duplicate` (`exit 1`); empty staged diffs fail (`exit 1`); failed `git push` fails (`exit 1`).
- **Real Git commit tracking:** [docs/MONTHLY_PROGRESS.md](./MONTHLY_PROGRESS.md) is updated via `scripts/update_monthly_progress.py` using actual `git rev-list` history (never assuming workflow runs == commits).
- **Concurrency:** `daily-preparation-main` (`cancel-in-progress: false`) serializes runs so scheduled sessions never overwrite each other.
- **Permissions:** Uses `GITHUB_TOKEN` with `permissions: contents: write`.

---

## 3. Controls & GitHub Settings

- **Pause / Resume:** GitHub -> **Actions** -> **Daily Preparation Assignment** -> **`...`** -> **Disable / Enable workflow**.
- **Manual Run:** GitHub -> **Actions** -> **Daily Preparation Assignment** -> **Run workflow** -> select `slot` (`next`, `morning`, `afternoon`, `evening`, or `night`).
- **Required GitHub Setting:** **Settings -> Actions -> General -> Workflow permissions -> Read and write permissions**.
