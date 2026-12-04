#!/usr/bin/env python3
"""
Autonomous Multi-Deliverable Placement Preparation Generator.

Maps exact GitHub Actions cron schedules to four daily sessions (Morning,
Afternoon, Evening, Night), rotates intelligently across Java, DSA, SQL/DBMS,
and OS/CN/Aptitude/DTCC Interview Prep, generates independent educational
deliverables per session with separate commit metadata, and updates
Daily_Practice/INDEX.md with status `GENERATED`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

from deliverable_content import _dsa_payload, _java_payload, _sql_payload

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

VALID_SLOTS = ("morning", "afternoon", "evening", "night")

CRON_TO_SLOT = {
    "30 0 * * *": "morning",
    "30 7 * * *": "afternoon",
    "30 11 * * *": "evening",
    "30 14 * * *": "night",
}

INDEX_START_MARKER = "<!-- DAILY_PRACTICE_INDEX_START -->"
INDEX_END_MARKER = "<!-- DAILY_PRACTICE_INDEX_END -->"


class CurriculumError(ValueError):
    """Raised when the curriculum manifest, index, or schedule input is invalid."""


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def resolve_cron_to_slot(cron_expr: str) -> str:
    """Resolve an exact GitHub Actions cron expression to a session slot."""
    normalized = " ".join(cron_expr.strip().split())
    if normalized not in CRON_TO_SLOT:
        raise CurriculumError(
            f"Unsupported cron schedule {cron_expr!r}. Expected one of: {list(CRON_TO_SLOT.keys())}"
        )
    return CRON_TO_SLOT[normalized]


def normalize_slot(
    slot: str,
    existing_rows: list[dict[str, str]] | None = None,
    target_date: dt.date | None = None,
) -> str:
    """Validate an explicit slot or select the first ungenerated slot for manual runs."""
    cleaned = slot.strip().lower()
    if cleaned in VALID_SLOTS:
        return cleaned
    if cleaned == "next" and existing_rows is not None and target_date is not None:
        date_str = target_date.isoformat()
        seen_dates = {row["date"] for row in existing_rows}
        for candidate in VALID_SLOTS:
            label = candidate.capitalize()
            date_key = f"{date_str} ({label})"
            if date_key not in seen_dates and not (candidate == "morning" and date_str in seen_dates):
                return candidate
        return "morning"
    raise CurriculumError(
        f"Unsupported session slot {slot!r}. Expected one of {VALID_SLOTS} (or 'next' for manual dispatch)."
    )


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
            raise CurriculumError(f"Manifest entry '{task['id']}' has unsupported category {task['category']!r}.")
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
        if len(cells) != 7 or cells[0] in {"Task ID", ":---"} or set(cells[0]) <= {"-", ":"}:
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


def _slot_priority_buckets(norm_slot: str) -> list:
    is_java = lambda t: t["category"] == "Java"
    is_dsa = lambda t: t["category"] == "DSA"
    is_sql_or_dbms = lambda t: t["category"] == "SQL" or (
        t["category"] == "CS_Fundamentals" and t["topic"] == "DBMS"
    )
    is_night_track = lambda t: (
        t["category"] in {"Aptitude", "Interview_Prep"}
        or (t["category"] == "CS_Fundamentals" and t["topic"] != "DBMS")
    )

    if norm_slot == "morning":
        return [is_java, is_dsa, is_sql_or_dbms, is_night_track]
    if norm_slot == "afternoon":
        return [is_dsa, is_java, is_sql_or_dbms, is_night_track]
    if norm_slot == "evening":
        return [is_sql_or_dbms, is_dsa, is_java, is_night_track]
    return [is_night_track, is_dsa, is_java, is_sql_or_dbms]


def select_next_task(
    manifest: list[dict],
    existing_rows: list[dict[str, str]],
    target_date: dt.date,
    slot: str = "morning",
) -> tuple[dict | None, str, str]:
    norm_slot = normalize_slot(slot, existing_rows=existing_rows, target_date=target_date)
    slot_label = norm_slot.capitalize()
    date_str = target_date.isoformat()
    date_key = f"{date_str} ({slot_label})"

    seen_dates = {row["date"] for row in existing_rows}
    if date_key in seen_dates or (norm_slot == "morning" and date_str in seen_dates):
        return (
            None,
            f"Assignment already generated for {date_key}; skipping to prevent duplicate.",
            "duplicate",
        )

    seen_ids = {row["id"] for row in existing_rows}
    seen_titles = {row["title"].strip().lower() for row in existing_rows}

    remaining = [
        task
        for task in manifest
        if task["id"] not in seen_ids and task["title"].strip().lower() not in seen_titles
    ]
    if not remaining:
        return None, "All curriculum tasks have already been generated.", "exhausted"

    topics_used_today = {
        row["topic"].strip().lower()
        for row in existing_rows
        if row["date"].startswith(date_str)
    }

    buckets = _slot_priority_buckets(norm_slot)
    for pred in buckets:
        for task in remaining:
            if pred(task) and task["topic"].strip().lower() not in topics_used_today:
                return task, "ok", "none"
    for pred in buckets:
        for task in remaining:
            if pred(task):
                return task, "ok", "none"
    return remaining[0], "ok", "none"


def sanitize_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def slugify_topic(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", name.strip()).strip("_")
    return cleaned or "General"


def compute_pack_dir(output_dir: Path, task: dict, day_label: str) -> Path:
    cat_folder = slugify_topic(task["category"])
    topic_folder = slugify_topic(task["topic"])
    pack_name = f"{day_label}_{task['id']}"
    if cat_folder.lower() == topic_folder.lower():
        return output_dir / cat_folder / pack_name
    return output_dir / cat_folder / topic_folder / pack_name


def _format_resources(task: dict) -> str:
    resources = task.get("resources", [])
    if resources:
        return "\n".join(f"- [{res['label']}]({res['url']})" for res in resources)
    return "- [LeetCode Problemset](https://leetcode.com/problemset/)\n- [HackerRank](https://www.hackerrank.com/)"


def build_session_deliverables(
    task: dict,
    pack_dir: Path,
    day_label: str,
    date_str: str,
    slot_label: str,
) -> tuple[Path, list[tuple[list[Path], str, dict[Path, str]]]]:
    """
    Build independent educational deliverables and commit groups for the task's domain.
    Returns (entry_doc_path, list of (files_in_commit, commit_message, file_contents_map)).
    """
    tid = task["id"]
    title = task["title"]
    topic = task["topic"]
    cat = task["category"]
    focus = task.get("focus", "").strip()
    objs_md = "\n".join(f"- {o}" for o in task["learning_objectives"])
    res_md = _format_resources(task)
    short_title = title.split("(")[0].strip()

    meta_header = (
        f"- **Task ID:** `{tid}`\n"
        f"- **Topic:** {topic}\n"
        f"- **Category:** {cat}\n"
        f"- **Difficulty:** {task['difficulty']}\n"
        f"- **DTCC Priority:** {task.get('dtcc_priority', 'High')}\n"
        f"- **Session:** {slot_label}\n"
        f"- **Generated Date (UTC):** {date_str}\n"
        f"- **Assignment Status:** `GENERATED`\n"
    )

    if cat == "Java":
        p = _java_payload(task)
        concept_path = pack_dir / "Concept.md"
        main_path = pack_dir / "Main.java"
        dry_path = pack_dir / "DryRun.md"
        qa_path = pack_dir / "InterviewQA.md"
        test_java_path = pack_dir / "tests" / "UnitTest.java"
        test_tc_path = pack_dir / "tests" / "TestCases.md"

        concept_md = f"""# {day_label}: {title} — Concept Explanation

{meta_header}
> [!NOTE]
> Automatically generated study deliverable (`GENERATED`). Not marked completed until personally verified.

## 1. Beginner-Friendly Explanation
Think of **{short_title}** as understanding how Java manages memory, types, and behavior under the hood so your code remains clean and bug-free under assessment time limits. {focus}

## 2. Detailed Concept Explanation
- **Focus:** {focus}
- **Learning Objectives:**
{objs_md}
- **Stack vs Heap Lens:** Track which primitives/references live on the **Stack** versus objects allocated on the **Heap**.

## 3. Practice Links
{res_md}

## 4. Completion Checklist
- [ ] Studied concept notes and objectives
- [ ] Executed `Main.java` and `tests/UnitTest.java` locally
- [ ] Updated `Daily_Practice/INDEX.md` status to `COMPLETED` after verification
"""
        dry_md = f"""# {day_label}: {title} — Dry Run & Trace

## Step-by-Step Execution Trace
{p['dry_trace']}

## Expected Console Output (`Main.java`)
Run locally with `javac Main.java && java Main` (or `py scripts/validate_java.py`) to verify observed output.
"""
        qa_md = f"""# {day_label}: {title} — Edge Cases & Interview Q&A

## Edge Cases & Common Mistakes
- **Null References:** Always check for `null` before dereferencing methods.
- **Value vs Reference Equality:** Use `.equals()` instead of `==` for `String` and wrapper objects.
- **Numeric Overflow:** Promote intermediate arithmetic to `long` when values exceed $10^9$.

## Interview Questions & Answers
{p['extra_qa']}
2. **Q:** What is the most common pitfall candidates hit with **{short_title}** in online tests?  
   **A:** Missing boundary inputs (`null`, empty collections, `Integer.MIN_VALUE`/`MAX_VALUE`) or assuming mutability/equality rules without testing.
"""
        groups = [
            ([concept_path], f"docs(java): add {slot_label.lower()} concept explanation ({tid})", {concept_path: concept_md}),
            ([main_path], f"feat(java): add runnable {slot_label.lower()} Java example ({tid})", {main_path: p["main_java"]}),
            ([dry_path], f"docs(java): add {slot_label.lower()} dry-run examples ({tid})", {dry_path: dry_md}),
            ([qa_path], f"docs(java): add {slot_label.lower()} interview questions ({tid})", {qa_path: qa_md}),
            (
                [test_java_path, test_tc_path],
                f"test(java): add {slot_label.lower()} Java unit tests ({tid})",
                {test_java_path: p["unit_java"], test_tc_path: p["unit_testcases"]},
            ),
        ]
        return concept_path, groups

    if cat == "DSA":
        p = _dsa_payload(task)
        readme_path = pack_dir / "README.md"
        opt_path = pack_dir / "Optimal.java"
        dry_path = pack_dir / "DryRun.md"
        comp_path = pack_dir / "Complexity.md"
        tc_path = pack_dir / "TestCases.md"

        readme_md = f"""# {day_label}: {title}

{meta_header}
> [!NOTE]
> Automatically generated DSA study pack (`GENERATED`). Complete and verify locally before marking `COMPLETED`.

## 1. Beginner-Friendly Explanation
This problem reinforces the **{topic}** pattern. {focus} Start with a clear brute-force idea first, spot the repeated work, and eliminate it using **{topic}**.

## 2. Learning Objectives
{objs_md}

## 3. Practice Links
{res_md}

## 4. Completion Checklist
- [ ] Read problem explanation and identified the **{topic}** signal
- [ ] Reviewed `Optimal.java` and wrote `BruteForce.java` for comparison
- [ ] Traced `DryRun.md` and verified `Complexity.md`
- [ ] Validated `TestCases.md` via `py scripts/validate_java.py`
"""
        dry_md = f"""# {day_label}: {title} — Step-by-Step Dry Run

## Sample Input & Trace
{p['dry_run']}
"""
        comp_md = f"""# {day_label}: {title} — Complexity Analysis & Edge Cases

## Time & Space Complexity
{p['complexity']}

## Edge Cases & Common Mistakes
- **Minimum Size (`n = 0` or `n = 1`):** Guard index lookups before accessing `nums[1]` or `nums[n - 1]`.
- **Duplicates & Negative Values:** Confirm whether duplicates or negatives break assumptions.
- **Integer Overflow:** Use `long` for prefix sums or products exceeding `Integer.MAX_VALUE`.

## Interview Follow-Up Questions
1. **Q:** Why does **{topic}** outperform the brute-force approach here?  
   **A:** {focus}
2. **Q:** What happens if the input size scales to $N = 10^5$?  
   **A:** An $O(N^2)$ approach exceeds time limits (~$10^{{10}}$ ops), whereas optimal $O(N)$ / $O(N \\log N)$ completes comfortably.
"""
        groups = [
            ([readme_path], f"docs(dsa): add {slot_label.lower()} problem explanation ({tid})", {readme_path: readme_md}),
            ([opt_path], f"feat(dsa): add {slot_label.lower()} optimal Java solution ({tid})", {opt_path: p["optimal_java"]}),
            ([dry_path], f"docs(dsa): add {slot_label.lower()} step-by-step dry run ({tid})", {dry_path: dry_md}),
            ([comp_path], f"docs(dsa): add {slot_label.lower()} complexity analysis ({tid})", {comp_path: comp_md}),
            ([tc_path], f"test(dsa): add {slot_label.lower()} validated test cases ({tid})", {tc_path: p["testcases_md"]}),
        ]
        return readme_path, groups

    if cat == "SQL" or (cat == "CS_Fundamentals" and topic == "DBMS"):
        p = _sql_payload(task)
        schema_path = pack_dir / "schema.sql"
        joins_path = pack_dir / "joins_exercises.sql"
        subq_path = pack_dir / "subqueries_exercises.sql"
        sol_path = pack_dir / "solutions.sql"
        readme_path = pack_dir / "README.md"

        readme_md = f"""# {day_label}: {title}

{meta_header}
> [!NOTE]
> Automatically generated SQL/DBMS study pack (`GENERATED`). Verified syntactically with SQLite via `scripts/validate_sql.py`.

## 1. Beginner-Friendly & Technical Overview
{focus}

## 2. Learning Objectives
{objs_md}

## 3. Edge Cases & Interview Q&A
- **`NULL` Semantics:** Use `IS NULL` / `IS NOT NULL` and prefer `NOT EXISTS` over `NOT IN` when nulls may exist.
- **`WHERE` vs `HAVING`:** `WHERE` filters rows before grouping; `HAVING` filters grouped aggregates afterward.
- **Q:** How does logical SQL execution order differ from syntactic order?  
  **A:** Databases evaluate `FROM` / `JOIN` -> `WHERE` -> `GROUP BY` -> `HAVING` -> `SELECT` -> `ORDER BY` -> `LIMIT`.

## 4. Practice Links
{res_md}

## 5. Completion Checklist
- [ ] Reviewed `schema.sql` and sample rows
- [ ] Attempted `joins_exercises.sql` and `subqueries_exercises.sql` before reading `solutions.sql`
- [ ] Verified queries with `py scripts/validate_sql.py`
"""
        groups = [
            ([schema_path], f"feat(sql): add {slot_label.lower()} schema and sample data ({tid})", {schema_path: p["schema_sql"]}),
            ([joins_path], f"docs(sql): add {slot_label.lower()} join exercises ({tid})", {joins_path: p["joins_sql"]}),
            ([subq_path], f"docs(sql): add {slot_label.lower()} subquery and DBMS exercises ({tid})", {subq_path: p["subqueries_sql"]}),
            (
                [sol_path, readme_path],
                f"feat(sql): add {slot_label.lower()} verified SQL solutions ({tid})",
                {sol_path: p["solutions_sql"], readme_path: readme_md},
            ),
        ]
        return readme_path, groups

    # Night / CS Fundamentals / Aptitude / Interview Prep (5 independent deliverables)
    cs_path = pack_dir / "CS_Notes.md"
    apt_path = pack_dir / "Aptitude_Drill.md"
    dtcc_path = pack_dir / "DTCC_Prep.md"
    qa_path = pack_dir / "Revision_QA.md"
    scen_path = pack_dir / "Scenario_Walkthrough.md"

    cs_md = f"""# {day_label}: {title} — Core Study Notes

{meta_header}
> [!NOTE]
> Automatically generated study deliverable (`GENERATED`).

## 1. Beginner-Friendly Explanation
{focus}

## 2. Detailed Technical Breakdown & Objectives
{objs_md}

## 3. Practice Links
{res_md}
"""
    apt_md = f"""# {day_label}: {title} — Timed Aptitude & Logic Drill

## Timed Practice Set (15 Minutes Target)
1. **Ratio & Speed Check:** If a batch job processes 4,500 records in 3 minutes, how many seconds does it take for 12,000 records at the same rate?  
   - *Solution:* Rate = `4500 / 180 = 25 records/sec`. Time = `12000 / 25 = 480 seconds (8 minutes)`.
2. **Percentage Shift Trap:** A server's latency increases by $25\\%$ during peak load and later drops by $20\\%$ after caching. What is the net percentage change?  
   - *Solution:* $1.25 \\times 0.80 = 1.00$ -> **$0\\%$ net change** (not $+5\\%$).
3. **Probability Check:** Two independent microservices succeed with probabilities $0.9$ and $0.8$. What is the probability at least one fails?  
   - *Solution:* $1 - (0.9 \\times 0.8) = 1 - 0.72 = 0.28$ (**28%**).
"""
    dtcc_md = f"""# {day_label}: {title} — DTCC & HackerRank Assessment Focus

## Engineering Takeaways for DTCC
- **Reliability & Correctness:** Connect **{topic}** principles to high-integrity financial clearing workflows (auditability, zero data loss, deterministic error handling).
- **Assessment Habits:** Clarify integer bounds (`long` vs `int`), null edge cases, and concurrency/isolation trade-offs.

## Completion Checklist
- [ ] Reviewed `CS_Notes.md` and `Scenario_Walkthrough.md`
- [ ] Completed `Aptitude_Drill.md` under a 15-minute timer
- [ ] Practiced `Revision_QA.md` aloud in 60–90 second answers
- [ ] Updated `Daily_Practice/INDEX.md` status to `COMPLETED` after genuine practice
"""
    qa_md = f"""# {day_label}: {title} — Interview Revision Q&A

1. **Q:** Summarize the core problem solved by **{title}** in two sentences.  
   **A:** {focus}
2. **Q:** What is the key trade-off engineers must evaluate when applying **{topic}**?  
   **A:** Balance throughput/latency gains against memory overhead, lock contention, or operational complexity.
3. **Q:** How would you explain a failure mode in **{topic}** during a DTCC technical interview?  
   **A:** State the exact trigger condition, observe the symptom, and explain the concrete mitigation (e.g., lock ordering, idempotency keys, TTL, or retry backoff).
"""
    scen_md = f"""# {day_label}: {title} — Real-World Scenario & Dry Run

## Scenario Walkthrough
- **Context:** Production service under concurrent load during end-of-day batch settlement.
- **Step 1 (Failure Without Guard):** Trace what breaks when invariants for **{topic}** are violated (e.g., race condition, deadlock, timeout, or missed edge case).
- **Step 2 (Mitigation & Verification):** Apply the design principle from today's objectives (`{task['learning_objectives'][0]}`), then verify with an explicit test check.
"""
    groups = [
        ([cs_path], f"docs(cs): add {slot_label.lower()} core study notes ({tid})", {cs_path: cs_md}),
        ([apt_path], f"docs(aptitude): add {slot_label.lower()} timed aptitude drill ({tid})", {apt_path: apt_md}),
        ([dtcc_path], f"docs(dtcc): add {slot_label.lower()} DTCC interview preparation ({tid})", {dtcc_path: dtcc_md}),
        ([qa_path], f"docs(interview): add {slot_label.lower()} revision Q&A ({tid})", {qa_path: qa_md}),
        ([scen_path], f"docs(interview): add {slot_label.lower()} scenario walkthrough ({tid})", {scen_path: scen_md}),
    ]
    return cs_path, groups


def update_index_content(
    original_content: str,
    task: dict,
    date_key: str,
    display_path: str,
    link_target: str,
) -> str:
    new_row = (
        f"| {sanitize_cell(task['id'])} "
        f"| {sanitize_cell(task['title'])} "
        f"| {sanitize_cell(task['topic'])} "
        f"| {sanitize_cell(task['category'])} "
        f"| {date_key} "
        f"| [{display_path}]({link_target}) "
        f"| GENERATED |"
    )
    return original_content.replace(INDEX_END_MARKER, f"{new_row}\n{INDEX_END_MARKER}", 1)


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
    manifest = load_and_validate_manifest(manifest_path)
    index_content, existing_rows = parse_index_rows(index_path)
    norm_slot = normalize_slot(slot, existing_rows=existing_rows, target_date=target_date)
    slot_label = norm_slot.capitalize()

    task, reason, skip_reason = select_next_task(manifest, existing_rows, target_date, slot=norm_slot)
    if task is None:
        return {
            "generated": False,
            "reason": reason,
            "skip_reason": skip_reason,
            "slot": norm_slot,
            "date": target_date.isoformat(),
        }

    day_num = len(existing_rows) + 1
    day_label = f"Day_{day_num:03d}"
    date_str = target_date.isoformat()
    date_key = f"{date_str} ({slot_label})"

    pack_dir = compute_pack_dir(output_dir, task, day_label)
    entry_path, groups = build_session_deliverables(task, pack_dir, day_label, date_str, slot_label)

    def _rel(p: Path) -> str:
        try:
            return p.resolve().relative_to(repo_root.resolve()).as_posix()
        except ValueError:
            return p.as_posix()

    rel_entry_path = _rel(entry_path)
    link_target = Path(os.path.relpath(entry_path.resolve(), index_path.parent.resolve())).as_posix()
    updated_index = update_index_content(index_content, task, date_key, rel_entry_path, link_target)

    # Include Daily_Practice/INDEX.md in the final deliverable commit of the session
    rel_index_path = _rel(index_path)
    commit_plan: list[dict] = []
    for idx, (files, msg, contents_map) in enumerate(groups):
        rel_files = [_rel(f) for f in files]
        if idx == len(groups) - 1 and rel_index_path not in rel_files:
            rel_files.append(rel_index_path)
        commit_plan.append({"files": rel_files, "message": msg})
        if not dry_run:
            for fpath, text in contents_map.items():
                fpath.parent.mkdir(parents=True, exist_ok=True)
                fpath.write_text(text, encoding="utf-8")

    if not dry_run:
        index_path.write_text(updated_index, encoding="utf-8")

    return {
        "generated": True,
        "skip_reason": "none",
        "task_id": task["id"],
        "title": task["title"],
        "topic": task["topic"],
        "category": task["category"],
        "slot": norm_slot,
        "date": date_str,
        "date_key": date_key,
        "day_label": day_label,
        "file_path": rel_entry_path,
        "commit_message": commit_plan[-1]["message"],
        "commit_plan": commit_plan,
        "deliverable_count": len(commit_plan),
        "dry_run": dry_run,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate scheduled multi-deliverable placement study pack.")
    parser.add_argument("--manifest", default="curriculum/daily_curriculum.json", help="Path to curriculum JSON.")
    parser.add_argument("--index", default="Daily_Practice/INDEX.md", help="Path to Daily_Practice/INDEX.md.")
    parser.add_argument("--output-dir", default="Daily_Practice", help="Base directory for generated notes.")
    parser.add_argument("--date", help="Override UTC date (YYYY-MM-DD) for deterministic runs/testing.")
    parser.add_argument("--cron", help="Exact GitHub Actions cron expression (e.g. '30 0 * * *').")
    parser.add_argument(
        "--slot",
        choices=["morning", "afternoon", "evening", "night", "next"],
        default="next",
        help="Explicit session slot for manual runs (ignored when --cron is given).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview generation without writing files.")
    parser.add_argument(
        "--fail-on-duplicate",
        action="store_true",
        help="Exit non-zero if skipped because today's slot was already generated.",
    )
    parser.add_argument("--commits-file", help="Optional JSON path to write ordered per-deliverable commits.")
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
        resolved_slot = resolve_cron_to_slot(args.cron) if args.cron else args.slot
        result = run_generation(
            manifest_path=manifest_path,
            index_path=index_path,
            output_dir=output_dir,
            target_date=target_date,
            dry_run=args.dry_run,
            repo_root=repo_root,
            slot=resolved_slot,
        )
    except CurriculumError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if not result["generated"]:
        print(f"[SKIP] ({result['skip_reason']}) {result['reason']}")
        if args.github_output:
            write_github_output(
                Path(args.github_output),
                {"generated": "false", "skip_reason": result["skip_reason"], "slot": result["slot"]},
            )
        if args.fail_on_duplicate and result["skip_reason"] == "duplicate":
            print("[ERROR] Duplicate slot skipped with --fail-on-duplicate enabled.", file=sys.stderr)
            return 1
        return 0

    prefix = "[DRY-RUN]" if args.dry_run else "[OK]"
    print(
        f"{prefix} Generated {result['day_label']} [{result['slot']}] ({result['task_id']}): "
        f"{result['title']} ({result['deliverable_count']} deliverable commits)"
    )
    for idx, item in enumerate(result["commit_plan"], start=1):
        print(f"  [{idx}] {item['message']} -> {', '.join(item['files'])}")

    if args.commits_file and not args.dry_run:
        cpath = Path(args.commits_file)
        cpath.parent.mkdir(parents=True, exist_ok=True)
        cpath.write_text(json.dumps(result["commit_plan"], indent=2) + "\n", encoding="utf-8")

    if args.github_output:
        write_github_output(
            Path(args.github_output),
            {
                "generated": "true",
                "skip_reason": "none",
                "slot": result["slot"],
                "task_id": result["task_id"],
                "file_path": result["file_path"],
                "deliverable_count": str(result["deliverable_count"]),
            },
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
