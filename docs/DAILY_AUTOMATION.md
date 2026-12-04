# Autonomous Daily Preparation Automation

This repository includes a 100% free, zero-API, GitHub-hosted preparation pipeline powered by **GitHub Actions** and Python's standard library. Once pushed to `main`, it runs **four times every day** (Morning, Afternoon, Evening, and Night) via four independent `schedule` entries so your computer, IDE, or Antigravity never need to be open.

---

## 1. Four Independent Schedules & Session Mapping

`.github/workflows/daily-preparation.yml` defines four separate cron triggers and resolves the session strictly from `github.event.schedule` (never from the runner's current clock, so GitHub Actions queue delays cannot misclassify a run):

| Cron (UTC) | IST Time | Session | Domain Focus | Example Commit Message |
| :--- | :---: | :---: | :--- | :--- |
| `30 0 * * *` | 6:00 AM IST | **Morning** | Java & Core Java | `docs(java): add morning Java placement study notes (PREP-002)` |
| `30 7 * * *` | 1:00 PM IST | **Afternoon** | DSA, Algorithms & Coding | `docs(dsa): add afternoon DSA coding practice (PREP-027)` |
| `30 11 * * *` | 5:00 PM IST | **Evening** | SQL & DBMS | `docs(sql): add evening SQL preparation (PREP-165)` |
| `30 14 * * *` | 8:00 PM IST | **Night** | OS, CN, Aptitude, Interview & DTCC | `docs(cs): add night CS fundamentals notes (PREP-175)` |

> [!NOTE]
> Once a track (such as SQL or CS Fundamentals) is finished, that session seamlessly rotates into the remaining ungenerated Java/DSA/Interview tasks until all 185 curriculum items are completed.

---

## 2. How Each Run Executes & Commits Safely

1. **Exact Cron Identification:** `scripts/generate_daily_task.py --cron "${{ github.event.schedule }}"` maps the exact trigger to `morning`, `afternoon`, `evening`, or `night` (manual `workflow_dispatch` runs accept `next` or an explicit slot).
2. **Duplicate & Idempotency Guard:**
   - Entries in `Daily_Practice/INDEX.md` are keyed by `YYYY-MM-DD (Morning|Afternoon|Evening|Night)` plus unique `Task ID` and `Task Title`.
   - Scheduled runs pass `--fail-on-duplicate`, ensuring a duplicate/skipped commit **fails loudly** instead of hiding behind a green `success` status.
   - If the entire 185-task curriculum is exhausted, the job logs an explicit summary notice and skips committing cleanly.
3. **Structured 8-Section Study Notes:** Every generated note is written under an organized topic folder inside `Daily_Practice/` (e.g., `Daily_Practice/Java/Day_003_PREP-002.md`, `Daily_Practice/DSA/HashMaps/Day_004_PREP-027.md`) and linked from `Daily_Practice/INDEX.md`, containing:
   - Beginner-friendly explanation
   - Detailed concept explanation & objectives
   - Runnable Java starter (`public class Main`) or SQL schema & query reference
   - Dry run & sample trace
   - Edge cases & common mistakes
   - Interview questions & answers
   - Practice links (LeetCode / HackerRank / CodeChef / Official Docs)
   - Unchecked completion checklist (`GENERATED`, never pre-marked `COMPLETED`)
4. **Validation & Health Gate:** Runs all generator unit tests (`tests/test_daily_generator.py`), `scripts/validate_java.py`, and `scripts/repository_health_check.py`.
5. **Single Commit & Push per Run:** Stages only `Daily_Practice/`, fails if `git diff --cached --quiet`, commits as `github-actions[bot]`, and pushes to `origin/main` using `GITHUB_TOKEN` (`permissions: contents: write`) under concurrency group `daily-preparation-main` (`cancel-in-progress: false`).

---

## 3. How to Stop, Resume, and Manually Trigger

- **Pause / Stop:** GitHub -> **Actions** -> **Daily Preparation Assignment** -> **`...`** -> **Disable workflow**.
- **Resume:** GitHub -> **Actions** -> **Daily Preparation Assignment** -> **Enable workflow**.
- **Manually Trigger:** GitHub -> **Actions** -> **Daily Preparation Assignment** -> **Run workflow** -> choose `main` and `slot` (`next`, `morning`, `afternoon`, `evening`, or `night`).

---

## 4. Permissions, Limitations & Completion Rules

- **GitHub Setting Required:** Ensure **Settings -> Actions -> General -> Workflow permissions** allows **Read and write permissions** so `GITHUB_TOKEN` can push commits to `main`.
- **Best-Effort Cron Timing:** GitHub Actions `schedule` triggers can experience queue delays during peak UTC windows. Because session mapping uses `github.event.schedule` rather than wall-clock UTC hour, delayed runs still map to their intended session.
- **60-Day Inactivity Pause:** GitHub automatically disables scheduled workflows in public repos after 60 days without repository activity.
- **Honest Progress Tracking:** Auto-generated notes always start with status **`GENERATED`** in `Daily_Practice/INDEX.md`. Change to `IN_PROGRESS` or `COMPLETED` only after you personally complete and verify the work.
