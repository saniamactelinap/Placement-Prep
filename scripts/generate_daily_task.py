#!/usr/bin/env python3
"""
Autonomous Daily Placement Preparation Task Generator.

Reads the curated curriculum manifest, inspects Daily_Practice/INDEX.md,
selects the next ungenerated task deterministically, creates a tailored
educational assignment README, and updates Daily_Practice/INDEX.md with
status `GENERATED`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

REQUIRED_TASK_FIELDS = (
    "id",
    "title",
    "topic",
    "category",
    "difficulty",
    "learning_objectives",
    "resources",
)

VALID_CATEGORIES = {
    "Java",
    "DSA",
    "SQL",
    "CS_Fundamentals",
    "Aptitude",
    "Interview_Prep",
}

INDEX_START_MARKER = "<!-- DAILY_PRACTICE_INDEX_START -->"
INDEX_END_MARKER = "<!-- DAILY_PRACTICE_INDEX_END -->"

COMMIT_CATEGORY_LABEL = {
    "Java": "Java",
    "DSA": "DSA",
    "SQL": "SQL",
    "CS_Fundamentals": "CS fundamentals",
    "Aptitude": "aptitude",
    "Interview_Prep": "interview",
}


class CurriculumError(ValueError):
    """Raised when the curriculum manifest or index is missing or invalid."""


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_and_validate_manifest(manifest_path: Path) -> list[dict]:
    if not manifest_path.is_file():
        raise CurriculumError(f"Curriculum manifest not found: {manifest_path}")

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CurriculumError(f"Invalid JSON in curriculum manifest {manifest_path}: {exc}") from exc

    if not isinstance(data, list) or not data:
        raise CurriculumError("Curriculum manifest must be a non-empty JSON array of task objects.")

    seen_ids: set[str] = set()
    seen_titles: set[str] = set()

    for idx, task in enumerate(data):
        if not isinstance(task, dict):
            raise CurriculumError(f"Manifest entry #{idx} must be a JSON object.")

        for field in REQUIRED_TASK_FIELDS:
            if field not in task:
                raise CurriculumError(f"Manifest entry #{idx} is missing required field '{field}'.")

        for str_field in ("id", "title", "topic", "category", "difficulty"):
            val = task.get(str_field)
            if not isinstance(val, str) or not val.strip():
                raise CurriculumError(f"Manifest entry #{idx} field '{str_field}' must be a non-empty string.")

        if task["category"] not in VALID_CATEGORIES:
            raise CurriculumError(
                f"Manifest entry '{task['id']}' has unsupported category {task['category']!r}."
            )

        if not isinstance(task["learning_objectives"], list) or not task["learning_objectives"]:
            raise CurriculumError(f"Manifest entry '{task['id']}' must define non-empty 'learning_objectives'.")

        if not isinstance(task["resources"], list):
            raise CurriculumError(f"Manifest entry '{task['id']}' field 'resources' must be a list.")

        tid = task["id"].strip()
        ttitle = task["title"].strip().lower()
        if tid in seen_ids:
            raise CurriculumError(f"Duplicate task ID in manifest: {tid}")
        if ttitle in seen_titles:
            raise CurriculumError(f"Duplicate task title in manifest: {task['title']}")
        seen_ids.add(tid)
        seen_titles.add(ttitle)

    return data


def parse_index_rows(index_path: Path) -> tuple[str, list[dict[str, str]]]:
    if not index_path.is_file():
        raise CurriculumError(f"Daily practice index not found: {index_path}")

    content = index_path.read_text(encoding="utf-8")
    if INDEX_START_MARKER not in content or INDEX_END_MARKER not in content:
        raise CurriculumError(f"Missing index table markers in {index_path}")

    block_match = re.search(
        re.escape(INDEX_START_MARKER) + r"(.*?)" + re.escape(INDEX_END_MARKER),
        content,
        re.DOTALL,
    )
    if not block_match:
        raise CurriculumError(f"Malformed index markers in {index_path}")

    rows: list[dict[str, str]] = []
    for raw_line in block_match.group(1).splitlines():
        line = raw_line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 7:
            continue
        if cells[0] in {"Task ID", ":---"} or set(cells[0]) <= {"-", ":"}:
            continue
        rows.append(
            {
                "id": cells[0],
                "title": cells[1],
                "topic": cells[2],
                "category": cells[3],
                "date": cells[4],
                "file_path": cells[5],
                "status": cells[6],
            }
        )
    return content, rows


VALID_SLOTS = ("morning", "afternoon", "evening", "night")

SLOT_CATEGORY_PREFERENCES = {
    "morning": ["Java", "DSA", "SQL", "CS_Fundamentals", "Interview_Prep", "Aptitude"],
    "afternoon": ["DSA", "Java", "SQL", "CS_Fundamentals", "Aptitude", "Interview_Prep"],
    "evening": ["SQL", "CS_Fundamentals", "Interview_Prep", "Aptitude", "DSA", "Java"],
    "night": ["CS_Fundamentals", "Aptitude", "Interview_Prep", "SQL", "DSA", "Java"],
}


def normalize_slot(slot: str, now_utc: dt.datetime | None = None) -> str:
    cleaned = slot.strip().lower()
    if cleaned == "auto":
        ref = now_utc or dt.datetime.now(dt.timezone.utc)
        if ref.hour < 5:
            return "morning"
        if ref.hour < 10:
            return "afternoon"
        if ref.hour < 13:
            return "evening"
        return "night"
    if cleaned not in VALID_SLOTS:
        raise CurriculumError(
            f"Unsupported session slot {slot!r}. Expected 'auto', 'morning', 'afternoon', 'evening', or 'night'."
        )
    return cleaned


def select_next_task(
    manifest: list[dict],
    existing_rows: list[dict[str, str]],
    target_date: dt.date,
    slot: str = "morning",
) -> tuple[dict | None, str]:
    norm_slot = normalize_slot(slot)
    slot_label = norm_slot.capitalize()
    date_str = target_date.isoformat()
    date_key = f"{date_str} ({slot_label})"

    seen_dates = {row["date"] for row in existing_rows}
    if date_key in seen_dates or (norm_slot == "morning" and date_str in seen_dates):
        return None, f"Assignment already generated for {date_key}; skipping to prevent duplicate."

    seen_ids = {row["id"] for row in existing_rows}
    seen_titles = {row["title"].strip().lower() for row in existing_rows}

    remaining = [
        task
        for task in manifest
        if task["id"] not in seen_ids and task["title"].strip().lower() not in seen_titles
    ]
    if not remaining:
        return None, "All curriculum tasks have already been generated."

    categories_used_today = {
        row["category"]
        for row in existing_rows
        if row["date"].startswith(date_str)
    }

    preferred_order = SLOT_CATEGORY_PREFERENCES.get(norm_slot, [])

    # Pass 1: Rotate to a preferred category not yet used today
    for cat in preferred_order:
        if cat in categories_used_today:
            continue
        for task in remaining:
            if task["category"] == cat:
                return task, "ok"

    # Pass 2: Fallback to first remaining task in preferred category order
    for cat in preferred_order:
        for task in remaining:
            if task["category"] == cat:
                return task, "ok"

    return remaining[0], "ok"


def sanitize_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def build_category_sections(task: dict) -> dict[str, str]:
    cat = task["category"]
    topic = task["topic"]
    focus = task.get("focus", "").strip()
    title = task["title"]

    if cat == "DSA":
        explanation = (
            f"This problem practices the **{topic}** pattern. {focus} "
            "Start with the simplest correct brute-force idea first, identify the repeated or redundant work "
            "causing slow runtime, and then apply the pattern to eliminate that bottleneck."
        )
        instructions = [
            f"Read the problem requirements carefully and identify why **{topic}** applies here.",
            "Design and write a straightforward `BruteForce.java` solution (`public class Main`) first.",
            "Analyze the time/space bottleneck and implement `Optimal.java` (`public class Main`) — plus `Better.java` if a meaningful intermediate step exists.",
            "Trace a manual dry run on a small input and a tricky edge case before running code.",
            "Document test cases in `TestCases.md` and validate locally with `py scripts/validate_java.py`.",
        ]
        requirements = [
            "All Java files must be standalone, runnable with `javac` + `java`, and declare `public class Main`.",
            "Compare Brute Force vs Optimal time and space complexity explicitly.",
            "Cover edge cases: empty/minimum input, single element, duplicates, negative values, and boundary/overflow limits.",
        ]
        deliverables = [
            f"`DSA/{topic.replace(' ', '_')}/<Problem_Name>/README.md` (using `Templates/problem_template.md`)",
            "`BruteForce.java` and `Optimal.java` (`Better.java` if meaningful)",
            "`TestCases.md` with actual verified outputs after local execution",
            "Updated entry in `PROBLEM_INDEX.md` and `DAILY_LOG.md` once verified",
        ]
        exercises = [
            "**Case 1 (Typical):** Standard valid input exercising the main pattern.",
            "**Case 2 (Minimum / Single Element):** Smallest valid input allowed by constraints.",
            "**Case 3 (Duplicates / Repeated Values):** Input with repeated values or ties.",
            "**Case 4 (Negatives / Zero / Boundary):** Extreme constraint values checking integer overflow (`long` vs `int`).",
            "**Case 5 (Large Input Stress Check):** Verify optimal approach avoids quadratic $O(N^2)$ behavior.",
        ]
    elif cat == "Java":
        explanation = (
            f"This Java module focuses on **{topic}**. {focus} "
            "Focus on how Java behaves in memory and at runtime rather than memorizing syntax."
        )
        instructions = [
            f"Study the concept in depth and review `Java/README.md` + official Oracle Java documentation.",
            "Write a clean, self-contained Java demo (`public class Main`) illustrating the concept and a common pitfall.",
            "Compile and execute your code locally using `py scripts/validate_java.py` (or `javac` / `java`).",
            "Record line-by-line notes, actual observed output, and 2–3 interview answers.",
        ]
        requirements = [
            "Include at least one working runnable example and one intentionally broken or edge-case demonstration (commented/handled).",
            "Explain memory, mutability, or complexity implications relevant to coding assessments.",
        ]
        deliverables = [
            "Concept notes following `Templates/concept_template.md` inside `Java/`",
            "Runnable `.java` practice file (`public class Main`) verified locally",
            "Checked curriculum item in `Java/README.md` once completed",
        ]
        exercises = [
            f"Write a Java snippet demonstrating **{title}** with at least 3 test inputs.",
            "Predict the exact console output before running `javac` + `java`, then verify.",
            "Write down 2 common mistakes interviewers test on this topic.",
        ]
    elif cat == "SQL":
        explanation = (
            f"This SQL session covers **{topic}**. {focus} "
            "Think in sets and relational execution order (`FROM` -> `WHERE` -> `GROUP BY` -> `HAVING` -> `SELECT` -> `ORDER BY`)."
        )
        instructions = [
            "Create a small sample schema (2–3 tables with 5–8 rows including `NULL`s and edge ties).",
            "Write clean, readable SQL queries solving the practice prompts without guessing.",
            "Trace the expected result table manually before running on PostgreSQL/SQLite/HackerRank.",
            "Solve at least 2–3 related problems on HackerRank SQL or LeetCode Top SQL 50.",
        ]
        requirements = [
            "Include sample table schema, sample rows, queries, and expected output tables.",
            "Explicitly check `NULL` behavior and duplicate/tie handling.",
        ]
        deliverables = [
            "SQL study notes & `.sql` practice queries under `SQL/`",
            "Checked topic item in `SQL/README.md` once verified",
        ]
        exercises = [
            "Write a query handling `NULL` values and unmatched rows cleanly.",
            "Refactor a nested query into a readable CTE or window-function query (if applicable).",
            "Explain the difference between filtering in `ON` vs `WHERE` or `WHERE` vs `HAVING`.",
        ]
    elif cat == "CS_Fundamentals":
        explanation = (
            f"This CS Fundamentals session targets **{topic}**. {focus} "
            "Aim to explain each mechanism clearly with a concrete real-world example in 60–90 seconds."
        )
        instructions = [
            f"Review core theory and build concise interview notes under `CS_Fundamentals/{topic}/`.",
            "Pair every definition with a concrete system, database, or Java example.",
            "Answer 5 common interview follow-up questions in your own words without looking at notes.",
        ]
        requirements = [
            "Focus on trade-offs and failure modes (e.g., deadlocks, isolation anomalies, cache staleness).",
        ]
        deliverables = [
            f"Revision notes under `CS_Fundamentals/{topic}/README.md` or topic note file",
            "5 written Q&A pairs tested aloud",
        ]
        exercises = [
            "Draw or trace a step-by-step diagram/timeline for the core mechanism.",
            "Explain two real failure scenarios and how engineers mitigate them.",
        ]
    elif cat == "Aptitude":
        explanation = (
            f"This timed aptitude drill builds speed and accuracy in **{topic}**. {focus}"
        )
        instructions = [
            "Set a strict countdown timer (18–20 minutes for 15 questions).",
            "Solve without pausing to check answers mid-set.",
            "Review every wrong, guessed, or slow (> 90s) question and log the shortcut.",
        ]
        requirements = [
            "Record time taken, accuracy percentage, and recurring mistake types.",
        ]
        deliverables = [
            f"Practice log and formula sheet under `Aptitude/{topic}/`",
        ]
        exercises = [
            "Complete 15 timed questions targeting >= 80% accuracy.",
            "Re-solve missed questions from scratch without looking at solutions.",
        ]
    else:  # Interview_Prep
        explanation = (
            f"This placement-readiness session focuses on **{topic}**. {focus}"
        )
        instructions = [
            "Set aside an uninterrupted block (45–90 minutes for mocks, or 45 minutes for interview prep).",
            "Simulate real assessment/interview conditions without hints.",
            "Write an honest post-mortem listing bottlenecks, missed edge cases, and next revision targets.",
        ]
        requirements = [
            "Use `Templates/assessment_template.md` for timed drills or structured notes in `Interview_Preparation/`.",
        ]
        deliverables = [
            "Completed mock report in `Company_Preparation/Mock_Assessments/` or prep notes in `Interview_Preparation/`",
            "Updated `DAILY_LOG.md` with verified score/outcome",
        ]
        exercises = [
            "Complete the full timed simulation or mock interview walkthrough.",
            "Identify top 2 gaps and schedule follow-up practice.",
        ]

    return {
        "explanation": explanation,
        "instructions": instructions,
        "requirements": requirements,
        "deliverables": deliverables,
        "exercises": exercises,
    }


def render_assignment_markdown(
    task: dict,
    day_label: str,
    date_str: str,
    slot_label: str = "Morning",
) -> str:
    sections = build_category_sections(task)
    objectives_md = "\n".join(f"- {obj}" for obj in task["learning_objectives"])
    instructions_md = "\n".join(f"{i}. {step}" for i, step in enumerate(sections["instructions"], start=1))
    requirements_md = "\n".join(f"- {req}" for req in sections["requirements"])
    deliverables_md = "\n".join(f"- {d}" for d in sections["deliverables"])
    exercises_md = "\n".join(f"- {ex}" for ex in sections["exercises"])

    resources = task.get("resources", [])
    if resources:
        resources_md = "\n".join(f"- [{res['label']}]({res['url']})" for res in resources)
    else:
        resources_md = "- See `Resources/README.md` for official platform links."

    return f"""# {day_label}: {task['title']}

- **Task ID:** `{task['id']}`
- **Topic:** {task['topic']}
- **Category:** {task['category']}
- **Difficulty:** {task['difficulty']}
- **DTCC Priority:** {task.get('dtcc_priority', 'High')}
- **Session:** {slot_label}
- **Generated Date (UTC):** {date_str}
- **Assignment Status:** `GENERATED`

> [!NOTE]
> This assignment was automatically scheduled from the curated curriculum (`curriculum/daily_curriculum.json`). Code has **not** been executed and this task is **not** marked completed. Update its status in `Daily_Practice/INDEX.md` only after you personally solve, test, and verify your work.

---

## 1. Beginner Explanation
{sections['explanation']}

## 2. Learning Objectives
{objectives_md}

## 3. Step-by-Step Instructions
{instructions_md}

## 4. Practice Requirements
{requirements_md}

## 5. Expected Deliverables
{deliverables_md}

## 6. Relevant Resource Links
{resources_md}

## 7. Suggested Test Cases & Exercises
{exercises_md}

## 8. Completion Checklist
- [ ] Studied the core concept / pattern before coding
- [ ] Completed all practice requirements and deliverables locally
- [ ] Tested edge cases and verified outputs locally (without fabricating results)
- [ ] Updated `Daily_Practice/INDEX.md` status from `GENERATED` -> `COMPLETED`
- [ ] Logged verified session summary in `DAILY_LOG.md`
"""


def update_index_content(
    original_content: str,
    task: dict,
    date_str: str,
    display_path: str,
    link_target: str,
) -> str:
    new_row = (
        f"| {sanitize_cell(task['id'])} "
        f"| {sanitize_cell(task['title'])} "
        f"| {sanitize_cell(task['topic'])} "
        f"| {sanitize_cell(task['category'])} "
        f"| {date_str} "
        f"| [{display_path}]({link_target}) "
        f"| GENERATED |"
    )
    return original_content.replace(
        INDEX_END_MARKER,
        f"{new_row}\n{INDEX_END_MARKER}",
        1,
    )


def build_commit_message(task: dict, slot_label: str = "Morning") -> str:
    label = COMMIT_CATEGORY_LABEL.get(task["category"], task["category"].lower())
    return f"docs(placement-prep): generate {slot_label.lower()} {label} assignment ({task['id']})"


def write_github_output(output_path: Path, values: dict[str, str]) -> None:
    with output_path.open("a", encoding="utf-8") as fh:
        for key, val in values.items():
            clean_val = val.replace("\n", " ").replace("\r", " ")
            fh.write(f"{key}={clean_val}\n")


def run_generation(
    manifest_path: Path,
    index_path: Path,
    output_dir: Path,
    target_date: dt.date,
    dry_run: bool,
    repo_root: Path,
    slot: str = "morning",
) -> dict:
    norm_slot = normalize_slot(slot)
    slot_label = norm_slot.capitalize()
    manifest = load_and_validate_manifest(manifest_path)
    index_content, existing_rows = parse_index_rows(index_path)
    task, reason = select_next_task(manifest, existing_rows, target_date, slot=norm_slot)

    if task is None:
        return {"generated": False, "reason": reason}

    day_num = len(existing_rows) + 1
    day_label = f"Day_{day_num:03d}"
    year_str = f"{target_date.year:04d}"
    month_str = target_date.strftime("%B")
    date_str = target_date.isoformat()
    date_key = f"{date_str} ({slot_label})"

    assignment_file = output_dir / year_str / month_str / day_label / "README.md"
    try:
        rel_file_path = assignment_file.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        rel_file_path = assignment_file.as_posix()

    link_target = Path(
        os.path.relpath(assignment_file.resolve(), index_path.parent.resolve())
    ).as_posix()

    markdown = render_assignment_markdown(task, day_label, date_str, slot_label=slot_label)
    updated_index = update_index_content(index_content, task, date_key, rel_file_path, link_target)
    commit_msg = build_commit_message(task, slot_label=slot_label)

    if not dry_run:
        assignment_file.parent.mkdir(parents=True, exist_ok=True)
        assignment_file.write_text(markdown, encoding="utf-8")
        index_path.write_text(updated_index, encoding="utf-8")

    return {
        "generated": True,
        "task_id": task["id"],
        "title": task["title"],
        "topic": task["topic"],
        "category": task["category"],
        "slot": norm_slot,
        "date": date_str,
        "date_key": date_key,
        "day_label": day_label,
        "file_path": rel_file_path,
        "commit_message": commit_msg,
        "dry_run": dry_run,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the next daily placement preparation assignment.")
    parser.add_argument("--manifest", default="curriculum/daily_curriculum.json", help="Path to curriculum JSON.")
    parser.add_argument("--index", default="Daily_Practice/INDEX.md", help="Path to Daily_Practice/INDEX.md.")
    parser.add_argument("--output-dir", default="Daily_Practice", help="Base directory for daily assignments.")
    parser.add_argument("--date", help="Override UTC date (YYYY-MM-DD) for deterministic runs/testing.")
    parser.add_argument(
        "--slot",
        choices=["auto", "morning", "afternoon", "evening", "night"],
        default="auto",
        help="Session slot ('morning', 'afternoon', 'evening', 'night', or 'auto' from UTC hour).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview generation without writing files.")
    parser.add_argument("--commit-msg-file", help="Optional path to write the conventional commit message.")
    parser.add_argument("--github-output", help="Optional path to GITHUB_OUTPUT file.")
    args = parser.parse_args()

    repo_root = find_repo_root()
    manifest_path = Path(args.manifest) if Path(args.manifest).is_absolute() else repo_root / args.manifest
    index_path = Path(args.index) if Path(args.index).is_absolute() else repo_root / args.index
    output_dir = Path(args.output_dir) if Path(args.output_dir).is_absolute() else repo_root / args.output_dir

    if args.date:
        try:
            target_date = dt.date.fromisoformat(args.date)
        except ValueError:
            print(f"[ERROR] Invalid --date '{args.date}'. Expected YYYY-MM-DD.", file=sys.stderr)
            return 2
    else:
        target_date = dt.datetime.now(dt.timezone.utc).date()

    try:
        result = run_generation(
            manifest_path=manifest_path,
            index_path=index_path,
            output_dir=output_dir,
            target_date=target_date,
            dry_run=args.dry_run,
            repo_root=repo_root,
            slot=args.slot,
        )
    except CurriculumError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if not result["generated"]:
        print(f"[SKIP] {result['reason']}")
        if args.github_output:
            write_github_output(Path(args.github_output), {"generated": "false"})
        return 0

    prefix = "[DRY-RUN]" if args.dry_run else "[OK]"
    print(f"{prefix} Generated {result['day_label']} ({result['task_id']}): {result['title']}")
    print(f"  Path   : {result['file_path']}")
    print(f"  Commit : {result['commit_message']}")

    if args.commit_msg_file and not args.dry_run:
        msg_path = Path(args.commit_msg_file)
        msg_path.parent.mkdir(parents=True, exist_ok=True)
        msg_path.write_text(result["commit_message"] + "\n", encoding="utf-8")

    if args.github_output:
        write_github_output(
            Path(args.github_output),
            {
                "generated": "true",
                "task_id": result["task_id"],
                "file_path": result["file_path"],
            },
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
