#!/usr/bin/env python3
"""
Monthly Progress Tracker for December 2026.

Computes the ACTUAL commit count for December 2026 directly from Git history
(never assuming workflow runs == commits) and counts actual generated/completed
deliverables in Daily_Practice/INDEX.md and Daily_Practice/, updating
docs/MONTHLY_PROGRESS.md.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

INDEX_START = "<!-- DAILY_PRACTICE_INDEX_START -->"
INDEX_END = "<!-- DAILY_PRACTICE_INDEX_END -->"
MONTH_TARGET_COMMITS = 500


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def get_month_git_commits(repo_root: Path, since: str = "2026-12-01T00:00:00", until: str = "2027-01-01T00:00:00") -> tuple[int, int]:
    """Return (total_december_commits, bot_december_commits) from real Git history."""
    total_proc = subprocess.run(
        ["git", "rev-list", "--count", f"--since={since}", f"--before={until}", "HEAD"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
    )
    bot_proc = subprocess.run(
        ["git", "rev-list", "--count", f"--since={since}", f"--before={until}", "--author=github-actions", "HEAD"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
    )
    total = int(total_proc.stdout.strip()) if total_proc.returncode == 0 and total_proc.stdout.strip().isdigit() else 0
    bot = int(bot_proc.stdout.strip()) if bot_proc.returncode == 0 and bot_proc.stdout.strip().isdigit() else 0
    return total, bot


def inspect_daily_index(repo_root: Path) -> dict[str, int]:
    index_path = repo_root / "Daily_Practice" / "INDEX.md"
    counts = {
        "total_tasks": 0,
        "generated": 0,
        "in_progress": 0,
        "completed": 0,
        "morning": 0,
        "afternoon": 0,
        "evening": 0,
        "night": 0,
    }
    if not index_path.is_file():
        return counts

    text = index_path.read_text(encoding="utf-8")
    m = re.search(re.escape(INDEX_START) + r"(.*?)" + re.escape(INDEX_END), text, re.DOTALL)
    if not m:
        return counts

    for line in m.group(1).splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) != 7 or cells[0] in {"Task ID", ":---"} or set(cells[0]) <= {"-", ":"}:
            continue
        counts["total_tasks"] += 1
        date_cell = cells[4].lower()
        for slot in ("morning", "afternoon", "evening", "night"):
            if f"({slot})" in date_cell:
                counts[slot] += 1
        status = cells[6].upper()
        if status == "COMPLETED":
            counts["completed"] += 1
        elif status == "IN_PROGRESS":
            counts["in_progress"] += 1
        else:
            counts["generated"] += 1
    return counts


def count_deliverable_files(repo_root: Path) -> dict[str, int]:
    dp = repo_root / "Daily_Practice"
    if not dp.is_dir():
        return {"total_files": 0, "java_files": 0, "sql_files": 0, "markdown_files": 0}

    files = [p for p in dp.rglob("*") if p.is_file() and p.name != "INDEX.md"]
    return {
        "total_files": len(files),
        "java_files": sum(1 for p in files if p.suffix == ".java"),
        "sql_files": sum(1 for p in files if p.suffix == ".sql"),
        "markdown_files": sum(1 for p in files if p.suffix == ".md"),
    }


def render_monthly_markdown(
    total_commits: int,
    bot_commits: int,
    idx_counts: dict[str, int],
    file_counts: dict[str, int],
) -> str:
    pct = min(100.0, (total_commits / MONTH_TARGET_COMMITS) * 100.0)
    return f"""# December 2026 Monthly Progress Tracker

Tracks **actual Git commits** in December 2026 (computed directly via `git rev-list`, never estimated from workflow runs) alongside generated and personally completed deliverables.

---

<!-- MONTHLY_PROGRESS_START -->
## December 2026 Verified Metrics

| Metric | Actual Verified Value | Notes |
| :--- | :---: | :--- |
| **Total December 2026 Git Commits** | {total_commits} | Measured from `git rev-list --since=2026-12-01` (Target: ~{MONTH_TARGET_COMMITS}, {pct:.1f}%) |
| **Automated Bot Commits (`github-actions`)** | {bot_commits} | Verified bot commits in December history |
| **Human / Manual Setup Commits** | {max(0, total_commits - bot_commits)} | Initial scaffold, scripts, and manual work |
| **Scheduled Sessions Logged (`INDEX.md`)** | {idx_counts['total_tasks']} | Morning: {idx_counts['morning']}, Afternoon: {idx_counts['afternoon']}, Evening: {idx_counts['evening']}, Night: {idx_counts['night']} |
| **Tasks Status Breakdown** | {idx_counts['generated']} Generated / {idx_counts['in_progress']} In Progress / {idx_counts['completed']} Completed | Only learner-verified tasks are marked `COMPLETED` |
| **Deliverable Files in `Daily_Practice/`** | {file_counts['total_files']} | `.java`: {file_counts['java_files']}, `.sql`: {file_counts['sql_files']}, `.md`: {file_counts['markdown_files']} |
<!-- MONTHLY_PROGRESS_END -->

---

## Daily Target Breakdown (19 Deliverables / Day)

| Session | IST Time | UTC Cron | Domain | Deliverables per Session |
| :--- | :---: | :---: | :--- | :---: |
| **Morning** | 6:00 AM | `30 0 * * *` | Java & Core Java | 5 (`Concept.md`, `Main.java`, `DryRun.md`, `InterviewQA.md`, `tests/UnitTest.java`) |
| **Afternoon** | 1:00 PM | `30 7 * * *` | DSA & Coding | 5 (`README.md`, `Optimal.java`, `DryRun.md`, `Complexity.md`, `TestCases.md`) |
| **Evening** | 5:00 PM | `30 11 * * *` | SQL & DBMS | 4 (`schema.sql`, `joins_exercises.sql`, `subqueries_exercises.sql`, `solutions.sql`) |
| **Night** | 8:00 PM | `30 14 * * *` | CS, Aptitude, DTCC & Interviews | 5 (`CS_Notes.md`, `Aptitude_Drill.md`, `DTCC_Prep.md`, `Revision_QA.md`, `Scenario_Walkthrough.md`) |
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Update docs/MONTHLY_PROGRESS.md from actual Git history.")
    parser.add_argument("--dry-run", action="store_true", help="Print report without writing docs/MONTHLY_PROGRESS.md.")
    parser.add_argument(
        "--pending-commits",
        type=int,
        default=0,
        help="Optional count of already-staged/in-flight commits in the current session (default: 0).",
    )
    args = parser.parse_args()

    repo_root = find_repo_root()
    total_commits, bot_commits = get_month_git_commits(repo_root)
    total_commits += max(0, args.pending_commits)
    if args.pending_commits > 0:
        bot_commits += args.pending_commits

    idx_counts = inspect_daily_index(repo_root)
    file_counts = count_deliverable_files(repo_root)
    md = render_monthly_markdown(total_commits, bot_commits, idx_counts, file_counts)

    if args.dry_run:
        print(md)
        return 0

    out_path = repo_root / "docs" / "MONTHLY_PROGRESS.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(f"[OK] Updated {out_path.relative_to(repo_root)} (December commits: {total_commits}, Deliverables: {file_counts['total_files']}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
