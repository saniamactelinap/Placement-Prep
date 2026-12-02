# Autonomous Daily Preparation Automation

This repository includes a 100% free, zero-API, GitHub-hosted daily preparation pipeline powered by **GitHub Actions** and Python's standard library. Once pushed to `main`, it generates one curated placement preparation assignment per day without requiring your computer, IDE, or Antigravity to be open.

---

## 1. How the Automation Works

1. **Schedule / Trigger:** GitHub Actions starts `.github/workflows/daily-preparation.yml` on `ubuntu-latest`.
2. **Task Selection:** `scripts/generate_daily_task.py` reads:
   - `curriculum/daily_curriculum.json` (185 curated DTCC-prioritized tasks across Java, DSA, SQL, CS Fundamentals, Aptitude, and Interview Prep).
   - `Daily_Practice/INDEX.md` (the log of already generated tasks).
3. **Duplicate & Idempotency Guard:**
   - If an assignment has already been generated for today's UTC date (`YYYY-MM-DD`), the script skips gracefully (`exit 0`) and does **not** create a duplicate.
   - Any Task ID or Title already recorded in `Daily_Practice/INDEX.md` is skipped.
   - When all 185 curriculum tasks have been generated, the script stops gracefully without error.
4. **File Generation:** Creates `Daily_Practice/<YYYY>/<Month>/Day_<NNN>/README.md` with beginner explanations, learning objectives, step-by-step instructions, category-specific practice requirements, verified resource links, exercises, and an unchecked completion checklist.
5. **Validation & Health Gate:** Runs all unit tests (`tests/test_daily_generator.py`), `scripts/validate_java.py`, and `scripts/repository_health_check.py`. If any check fails, **no commit or push occurs**.
6. **Single Bot Commit & Push:** Stages only `Daily_Practice/`, checks `git diff --cached --quiet` to prevent empty commits, commits as `github-actions[bot]`, and pushes to `origin/main` using the built-in `GITHUB_TOKEN`.

---

## 2. Schedule & How to Change It

- **Current Schedule:** `cron: "30 0 * * *"` -> **00:30 UTC daily** (**06:00 AM IST**).
- **Why 00:30 UTC?** Running at `:30` avoids the heavy GitHub Actions queue spike at `:00` UTC.
- **How to change the run time:**
  1. Edit `.github/workflows/daily-preparation.yml` under `on.schedule.cron`.
  2. Use a 5-field UTC cron expression (for example, `"0 1 * * *"` for 06:30 IST, or `"30 18 * * *"` for 00:00 IST next day).
  3. Commit and push the updated workflow to `main`.

---

## 3. How to Stop, Resume, and Manually Trigger

- **Pause / Stop:**
  - Go to GitHub -> **Actions** tab -> select **Daily Preparation Assignment** -> click **`...`** (top right) -> **Disable workflow**.
- **Resume:**
  - Go to GitHub -> **Actions** tab -> select **Daily Preparation Assignment** -> click **Enable workflow**.
- **Manually Trigger:**
  - Go to GitHub -> **Actions** tab -> select **Daily Preparation Assignment** -> click **Run workflow** -> choose branch `main` -> click **Run workflow**.
  - *Note:* Re-running manually on the same UTC date after a task was already generated for that date will cleanly skip (`[SKIP] Assignment already generated for YYYY-MM-DD`) and create **no** duplicate task or commit.

---

## 4. How to Check Execution History & Generated Tasks

- **Execution History:** Open the **Actions** tab on GitHub and click **Daily Preparation Assignment** to inspect timestamps, logs, test runs, and commit/skip outcomes.
- **Generated Tasks:**
  - Check [Daily_Practice/INDEX.md](../Daily_Practice/INDEX.md) for the master table of all generated assignments (`Task ID`, `Generated Date`, `File Path`, and `Assignment Status`).
  - Open the linked `Daily_Practice/<YYYY>/<Month>/Day_<NNN>/README.md` file to study and complete the day's task.

---

## 5. GitHub Permissions & Security

- The workflow requests only `permissions: contents: write`, which grants the short-lived, built-in `GITHUB_TOKEN` permission to push commits to `main`.
- **No Personal Access Tokens (PATs)** or external secrets are needed or stored.
- Concurrency group `daily-preparation-main` (`cancel-in-progress: false`) serializes runs so two triggers never race on `Daily_Practice/INDEX.md`.
- Commit messages are written to `${RUNNER_TEMP}/daily_commit_msg.txt` and passed via `git commit -F` to avoid shell interpolation.

---

## 6. Limitations of Free GitHub Actions

1. **Schedule timing is best-effort:** GitHub Actions `schedule` triggers can experience delays of several minutes (and occasionally longer during peak UTC hours).
2. **Inactivity auto-disable:** In public repositories, GitHub automatically pauses scheduled workflows if there is **no repository activity for 60 days** (GitHub sends an email/banner allowing one-click re-enable).
3. **Public repo runner minutes:** Standard GitHub-hosted runners are free for public repositories, subject to GitHub's standard Terms of Service and abuse policies.
4. **Branch protection rules:** If you later enable strict branch protection on `main` requiring pull requests or disallowing `github-actions[bot]` pushes, direct pushes by the workflow would be blocked until configured accordingly.

---

## 7. Why Assignments Are Not Marked `COMPLETED` Automatically

- Generating a study prompt is **not** equivalent to solving or understanding a problem.
- Automatically generated tasks are always marked **`GENERATED`** in both `Daily_Practice/INDEX.md` and the assignment `README.md`.
- Only **you** should change an assignment's status to `IN_PROGRESS` or `COMPLETED` after writing code, verifying outputs locally, and logging real results in `DAILY_LOG.md`.
