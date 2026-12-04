#!/usr/bin/env python3
"""
Autonomous Placement Preparation Study Note Generator.

Maps exact GitHub Actions cron schedules to four daily sessions (Morning,
Afternoon, Evening, Night), rotates intelligently across Java, DSA, SQL/DBMS,
and OS/CN/Aptitude/DTCC Interview Prep, writes a structured 8-section study
note into an organized topic folder under Daily_Practice/, and updates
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

COMMIT_SCOPE = {
    "Java": "java",
    "DSA": "dsa",
    "SQL": "sql",
    "CS_Fundamentals": "cs",
    "Aptitude": "aptitude",
    "Interview_Prep": "interview",
}

COMMIT_NOUN = {
    "Java": "Java placement study notes",
    "DSA": "DSA coding practice",
    "SQL": "SQL preparation",
    "CS_Fundamentals": "CS fundamentals notes",
    "Aptitude": "aptitude practice notes",
    "Interview_Prep": "interview preparation",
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


def normalize_slot(slot: str, existing_rows: list[dict[str, str]] | None = None, target_date: dt.date | None = None) -> str:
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


def _slot_priority_buckets(norm_slot: str) -> list:
    """
    Return ordered predicate functions defining ideal session-to-domain alignment:
      - Morning:   Java and Core Java
      - Afternoon: DSA, algorithms and coding problems
      - Evening:   SQL and DBMS
      - Night:     OS, CN, System Design, Aptitude, Interview Prep & DTCC
    Falls back cleanly through other tracks once a track is exhausted.
    """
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
    """Select the next ungenerated task; returns (task_or_None, reason_msg, skip_reason_code)."""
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

    # Pass 1: Preferred domain order, avoiding repeating a topic already used today
    for pred in buckets:
        for task in remaining:
            if pred(task) and task["topic"].strip().lower() not in topics_used_today:
                return task, "ok", "none"

    # Pass 2: Preferred domain order regardless of same-day topic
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


def compute_topic_note_path(output_dir: Path, task: dict, day_label: str) -> Path:
    """
    Place generated study notes inside organized topic folders under Daily_Practice/.
    Examples:
      Daily_Practice/Java/Day_003_PREP-002.md
      Daily_Practice/DSA/HashMaps/Day_004_PREP-027.md
      Daily_Practice/SQL/Day_005_PREP-165.md
      Daily_Practice/CS_Fundamentals/Operating_Systems/Day_006_PREP-175.md
    """
    cat_folder = slugify_topic(task["category"])
    topic_folder = slugify_topic(task["topic"])
    filename = f"{day_label}_{task['id']}.md"
    if cat_folder.lower() == topic_folder.lower():
        return output_dir / cat_folder / filename
    return output_dir / cat_folder / topic_folder / filename


def build_rich_study_sections(task: dict) -> dict[str, str]:
    cat = task["category"]
    topic = task["topic"]
    title = task["title"]
    focus = task.get("focus", "").strip()
    objs = task["learning_objectives"]

    if cat == "Java":
        beginner = (
            f"Think of **{title}** as learning how Java organizes data and behavior under the hood so your code is "
            f"predictable under assessment constraints. {focus}"
        )
        detailed = (
            f"### Core Mechanics ({topic})\n"
            f"- **Primary Focus:** {focus}\n"
            f"- **Key Objectives:** {'; '.join(objs)}.\n"
            "- **Runtime & Memory Lens:** Always track what lives on the **Stack** (local primitives and object references) "
            "versus the **Heap** (objects, arrays, and `String` instances), and check the time/space cost of standard library calls."
        )
        code_block = """```java
import java.util.*;

public class Main {
    public static void main(String[] args) {
        // Starter harness for practicing: """ + title + """
        Scanner sc = new Scanner(System.in);
        if (sc.hasNextLine()) {
            String sample = sc.nextLine().trim();
            System.out.println("Input received: " + sample);
        }
        // TODO: Implement concept demonstration and edge-case checks here.
    }
}
```"""
        dry_run = (
            "**Sample Input:**\n```text\nDTCC_Java_Practice\n```\n"
            "**Expected Trace & Output:**\n"
            "1. `sc.nextLine().trim()` reads `\"DTCC_Java_Practice\"` safely without leaving a trailing newline bug.\n"
            "2. Replace the `TODO` block with two test cases: one normal case and one boundary case (such as `null`, empty input, or `Integer.MAX_VALUE`).\n"
            "3. Expected output after implementing: print both the computed result and verify it matches your hand-traced prediction."
        )
        edge_cases = (
            "- **Null / Empty Inputs:** Guard references before calling `.length()` or `.equals()`.\n"
            "- **`==` vs `.equals()`:** Never compare `String` or wrapper `Integer` values > 127 using `==`.\n"
            "- **Integer Overflow:** Promote `int` sums/products to `long` when values exceed $10^9$.\n"
            "- **`Scanner` Pitfall:** Calling `nextLine()` right after `nextInt()` reads an empty leftover newline."
        )
        qa = (
            f"1. **Q:** Why does **{topic}** matter in Java coding assessments?  \n"
            f"   **A:** It directly impacts correctness, memory safety, and avoiding hidden $O(N^2)$ or overflow bugs.\n"
            f"2. **Q:** What happens if you violate the core rule behind **{title}**?  \n"
            "   **A:** You risk subtle runtime exceptions (`NullPointerException`, `ConcurrentModificationException`) or wrong answers on boundary tests."
        )
    elif cat == "DSA":
        beginner = (
            f"At its core, **{title}** trains the **{topic}** pattern. {focus} "
            "Always solve it first in the simplest way you can explain clearly (brute force), spot which inner loop or "
            "repeated check wastes time, and then apply the pattern to remove that bottleneck."
        )
        detailed = (
            f"### Pattern Recognition & Strategy ({topic})\n"
            f"- **Signal in Problem Statements:** {focus}\n"
            f"- **Progression:** Brute Force (verify correctness on tiny inputs) -> Better (when a trade-off exists) -> Optimal (**{topic}**).\n"
            f"- **Study Goals:** {'; '.join(objs)}."
        )
        code_block = """```java
import java.util.*;

public class Main {
    // 1. Implement bruteForce(...) first to establish a clear baseline.
    // 2. Implement solveOptimal(...) using the """ + topic + """ pattern.
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        if (!sc.hasNextInt()) {
            return;
        }
        int n = sc.nextInt();
        int[] arr = new int[n];
        for (int i = 0; i < n; i++) {
            arr[i] = sc.nextInt();
        }
        System.out.println("Loaded array of size: " + arr.length);
    }
}
```"""
        dry_run = (
            "**Sample Input:**\n```text\n5\n2 7 11 15 -2\n```\n"
            "**Step-by-Step Dry Run Template:**\n"
            "1. Trace index `i = 0 .. n - 1` by hand on paper before executing code.\n"
            "2. Record the state of your data structure (pointers, window bounds, `HashMap`, `Deque`, or `dp[]`) after each iteration.\n"
            "3. Confirm your hand-traced result matches `Optimal.java` output, then document both `BruteForce.java` and `Optimal.java` in `DSA/`."
        )
        edge_cases = (
            "- **Empty or Minimum Input (`n = 0` or `n = 1`):** Ensure loops do not index out of bounds.\n"
            "- **Duplicates & Ties:** Verify whether duplicate values overwrite map indices or affect pointer movement.\n"
            "- **Negative Values & Zero:** Check whether sliding window assumptions break when negatives exist.\n"
            "- **Large Input (`N = 10^5`):** Confirm optimal solution avoids $O(N^2)$ TLE and uses `long` where sums exceed $2^{31}-1$."
        )
        qa = (
            f"1. **Q:** How do you recognize that **{title}** uses **{topic}** in an interview?  \n"
            f"   **A:** {focus}\n"
            "2. **Q:** Why shouldn't you jump straight to the optimal code without mentioning brute force?  \n"
            "   **A:** Explaining the brute-force bottleneck proves you understand *why* the optimization is valid and helps you catch edge cases early."
        )
    elif cat == "SQL":
        beginner = (
            f"SQL operates on **sets of rows**, not one row at a time like a loop. **{title}** teaches you how the database "
            f"engine filters, combines, or ranks those sets cleanly. {focus}"
        )
        detailed = (
            f"### Relational Execution & Mechanics ({topic})\n"
            "- **Logical Query Execution Order:** `FROM` / `JOIN` -> `WHERE` -> `GROUP BY` -> `HAVING` -> `SELECT` (incl. Window Functions) -> `DISTINCT` -> `ORDER BY` -> `LIMIT`.\n"
            f"- **Focus for This Session:** {focus}\n"
            f"- **Objectives:** {'; '.join(objs)}."
        )
        code_block = """```sql
-- Sample Practice Schema
CREATE TABLE employees (
    emp_id INT PRIMARY KEY,
    emp_name VARCHAR(50) NOT NULL,
    dept_id INT,
    salary INT
);

INSERT INTO employees VALUES
(1, 'Asha', 10, 85000),
(2, 'Rohan', 10, 95000),
(3, 'Meera', 20, 95000),
(4, 'Kabir', NULL, 70000);

-- Practice Query Starter (adapt to today's topic: """ + title + """)
SELECT dept_id, COUNT(*) AS emp_count, MAX(salary) AS top_salary
FROM employees
GROUP BY dept_id;
```"""
        dry_run = (
            "**Sample Trace on Above Data:**\n"
            "- Row `(4, 'Kabir', NULL, 70000)` has `dept_id = NULL`.\n"
            "- `GROUP BY dept_id` groups all `NULL` `dept_id` rows into their own group (`dept_id = NULL`, `emp_count = 1`, `top_salary = 70000`).\n"
            "- Notice that `COUNT(*)` counts the `NULL` row whereas `COUNT(dept_id)` would return `0` for that group."
        )
        edge_cases = (
            "- **`NULL` Three-Valued Logic:** `col = NULL` and `col != NULL` both evaluate to `UNKNOWN`; always use `IS NULL` / `IS NOT NULL`.\n"
            "- **`NOT IN` Trap:** If a subquery returns even one `NULL`, `NOT IN (...)` returns zero rows — prefer `NOT EXISTS`.\n"
            "- **`LEFT JOIN` + `WHERE` Mistake:** Filtering right-table columns in `WHERE` (instead of `ON`) silently converts a `LEFT JOIN` into an `INNER JOIN`.\n"
            "- **Tie Handling:** Know when `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()` diverge on equal values."
        )
        qa = (
            "1. **Q:** What is the difference between `WHERE` and `HAVING`?  \n"
            "   **A:** `WHERE` filters individual rows *before* `GROUP BY`, whereas `HAVING` filters aggregated groups *after* `GROUP BY`.\n"
            "2. **Q:** Why does `COUNT(column)` differ from `COUNT(*)`?  \n"
            "   **A:** `COUNT(*)` counts all rows including `NULL`s, while `COUNT(column)` skips rows where `column IS NULL`."
        )
    elif cat == "CS_Fundamentals":
        beginner = (
            f"Think of **{title}** in terms of how real software systems protect data consistency, share CPU/memory safely, "
            f"or move packets reliably across networks. {focus}"
        )
        detailed = (
            f"### Core Technical Concepts ({topic})\n"
            f"- **Session Focus:** {focus}\n"
            f"- **Key Targets:** {'; '.join(objs)}.\n"
            "- **Interview Lens:** Connect theory directly to practical consequences (latency, throughput, deadlocks, anomalies, or memory overhead)."
        )
        code_block = """```text
Concept Walkthrough Checklist (""" + topic + """):
1. State the exact problem the mechanism solves (e.g., race condition, anomaly, packet loss).
2. Trace the step-by-step state transition or protocol flow.
3. Contrast the trade-off against the alternative design.
```"""
        dry_run = (
            "**Concrete Scenario Walkthrough:**\n"
            "- **Input / Scenario:** Two concurrent operations or requests arrive simultaneously on a shared resource.\n"
            "- **Step 1:** Trace what fails *without* the mechanism (e.g., lost update, deadlock cycle, or cache miss stampede).\n"
            "- **Step 2:** Trace step-by-step how applying today's rule restores correctness and what cost it introduces."
        )
        edge_cases = (
            "- **Confusing Similar Terms:** Clearly separate related concepts (e.g., Process vs Thread, Mutex vs Semaphore, TCP vs UDP, 3NF vs BCNF).\n"
            "- **Ignoring Trade-Offs:** Every optimization (indexing, caching, strict isolation) adds write/memory/latency cost elsewhere."
        )
        qa = (
            f"1. **Q:** What is the single biggest failure mode prevented by **{title}**?  \n"
            f"   **A:** Summarize the anomaly, deadlock, or inconsistency described in `{topic}` along with one concrete mitigation.\n"
            "2. **Q:** Give one real-world backend or Java example where this concept appears.  \n"
            "   **A:** Relate it to database transactions, JVM threads, HTTP/TLS requests, or OS scheduling."
        )
    elif cat == "Aptitude":
        beginner = (
            f"Timed aptitude rounds test pattern speed and careful reading under pressure. **{title}** focuses on "
            f"accuracy first, then shaving seconds via ratio/percentage shortcuts. {focus}"
        )
        detailed = (
            f"### Speed & Accuracy Framework ({topic})\n"
            f"- **Focus:** {focus}\n"
            f"- **Targets:** {'; '.join(objs)}."
        )
        code_block = """```text
Timed Drill Protocol (15 Questions / 18-20 Minutes):
- Pass 1 (12 min): Solve direct formula/ratio questions (< 60s each).
- Pass 2 (6-8 min): Tackle multi-step word problems and DI sets.
- Review: Re-solve every incorrect or >90s question from scratch.
```"""
        dry_run = (
            "**Worked Sanity Check Habit:**\n"
            "- **Input:** Read units (km/hr vs m/s, % of original vs % of new) before computing.\n"
            "- **Output Check:** Estimate order of magnitude first so obvious calculation slips are caught immediately."
        )
        edge_cases = (
            "- **Unit Mismatch:** Forgetting $\\times \\frac{5}{18}$ conversion between km/h and m/s.\n"
            "- **Base Percentage Shift:** Successive $+20\\%$ then $-20\\%$ yields $-4\\%$ net, not $0\\%$."
        )
        qa = (
            "1. **Q:** How do you avoid spending 3+ minutes stuck on one aptitude question?  \n"
            "   **A:** Set a hard 75-second checkpoint; mark and skip if the setup isn't clear, then return in Pass 2."
        )
    else:  # Interview_Prep
        beginner = (
            f"Technical interviews and online assessments evaluate both **problem-solving** and **calm structured execution**. "
            f"**{title}** simulates real DTCC / HackerRank expectations. {focus}"
        )
        detailed = (
            f"### Assessment / Interview Execution Plan ({topic})\n"
            f"- **Focus:** {focus}\n"
            f"- **Goals:** {'; '.join(objs)}."
        )
        code_block = """```text
4-Step Live Coding & OA Communication Script:
1. Clarify constraints, edge cases, and input/output types (60s).
2. State brute force + complexity first.
3. Explain the bottleneck -> introduce optimal pattern -> verify complexity.
4. Code cleanly, then dry-run 1 normal case + 2 edge cases line by line.
```"""
        dry_run = (
            "**Simulation Log Template:**\n"
            "- **Time Allocated:** 45–90 minutes (strict timer).\n"
            "- **Post-Run Audit:** Record exact time spent per problem, test cases passed on first submit, and any missed boundary condition."
        )
        edge_cases = (
            "- **Over-optimizing too early:** Jumping to complex code without confirming constraints wastes time.\n"
            "- **Skipping dry runs:** Off-by-one and `Scanner` bugs are caught in 30 seconds by tracing sample input manually."
        )
        qa = (
            "1. **Q:** What should you do if you get stuck mid-interview?  \n"
            "   **A:** Verbalize what you know, test a smaller concrete example, state the brute-force invariant, and ask a targeted clarifying question."
        )

    return {
        "beginner": beginner,
        "detailed": detailed,
        "code_block": code_block,
        "dry_run": dry_run,
        "edge_cases": edge_cases,
        "qa": qa,
    }


def render_assignment_markdown(
    task: dict,
    day_label: str,
    date_str: str,
    slot_label: str = "Morning",
) -> str:
    sections = build_rich_study_sections(task)
    objectives_md = "\n".join(f"- {obj}" for obj in task["learning_objectives"])

    resources = task.get("resources", [])
    if resources:
        resources_md = "\n".join(f"- [{res['label']}]({res['url']})" for res in resources)
    else:
        resources_md = "- [LeetCode Problemset](https://leetcode.com/problemset/)\n- [HackerRank Domains](https://www.hackerrank.com/)"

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
> This study note was automatically generated from `curriculum/daily_curriculum.json`. No code has been executed as solved work and this task is **not** marked completed. Update `Daily_Practice/INDEX.md` to `IN_PROGRESS` or `COMPLETED` only after you personally study, code, test, and verify your deliverables.

---

## 1. Beginner-Friendly Explanation
{sections['beginner']}

## 2. Detailed Concept Explanation
{sections['detailed']}

### Learning Objectives
{objectives_md}

## 3. Code / Query Reference
{sections['code_block']}

## 4. Dry Run & Sample Trace
{sections['dry_run']}

## 5. Edge Cases & Common Mistakes
{sections['edge_cases']}

## 6. Interview Questions & Answers
{sections['qa']}

## 7. Practice Links
{resources_md}

## 8. Completion Checklist
- [ ] Read the beginner and detailed explanations carefully
- [ ] Completed the Java code, SQL queries, or structured exercise locally
- [ ] Hand-traced the dry run and verified edge cases without fabricating outputs
- [ ] Updated `Daily_Practice/INDEX.md` status from `GENERATED` -> `COMPLETED`
- [ ] Logged verified study outcome in `DAILY_LOG.md`
"""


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
    return original_content.replace(
        INDEX_END_MARKER,
        f"{new_row}\n{INDEX_END_MARKER}",
        1,
    )


def build_commit_message(task: dict, slot_label: str = "Morning") -> str:
    scope = COMMIT_SCOPE.get(task["category"], "prep")
    noun = COMMIT_NOUN.get(task["category"], "placement study notes")
    return f"docs({scope}): add {slot_label.lower()} {noun} ({task['id']})"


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

    assignment_file = compute_topic_note_path(output_dir, task, day_label)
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
        "skip_reason": "none",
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
    parser = argparse.ArgumentParser(description="Generate the next scheduled placement study note.")
    parser.add_argument("--manifest", default="curriculum/daily_curriculum.json", help="Path to curriculum JSON.")
    parser.add_argument("--index", default="Daily_Practice/INDEX.md", help="Path to Daily_Practice/INDEX.md.")
    parser.add_argument("--output-dir", default="Daily_Practice", help="Base directory for generated notes.")
    parser.add_argument("--date", help="Override UTC date (YYYY-MM-DD) for deterministic runs/testing.")
    parser.add_argument(
        "--cron",
        help="Exact GitHub Actions cron expression (e.g. '30 0 * * *') used to resolve session slot.",
    )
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
                {
                    "generated": "false",
                    "skip_reason": result["skip_reason"],
                    "slot": result["slot"],
                },
            )
        if args.fail_on_duplicate and result["skip_reason"] == "duplicate":
            print("[ERROR] Duplicate slot skipped with --fail-on-duplicate enabled.", file=sys.stderr)
            return 1
        return 0

    prefix = "[DRY-RUN]" if args.dry_run else "[OK]"
    print(f"{prefix} Generated {result['day_label']} [{result['slot']}] ({result['task_id']}): {result['title']}")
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
                "skip_reason": "none",
                "slot": result["slot"],
                "task_id": result["task_id"],
                "file_path": result["file_path"],
            },
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
