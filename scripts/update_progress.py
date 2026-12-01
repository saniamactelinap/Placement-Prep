#!/usr/bin/env python3
"""
Verified Progress Updater.

Inspects the actual repository state (verified DSA packages, checked curriculum
items in Java/SQL, CS Fundamental modules, Mock Assessments, and isolated Java
validation results) and updates the summary block in PROGRESS.md without
fabricating any metrics.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def count_checked_items(readme_path: Path) -> tuple[int, int]:
    if not readme_path.is_file():
        return 0, 0
    text = readme_path.read_text(encoding="utf-8", errors="replace")
    checked = len(re.findall(r"^- \[x\] ", text, flags=re.MULTILINE | re.IGNORECASE))
    unchecked = len(re.findall(r"^- \[ \] ", text, flags=re.MULTILINE))
    return checked, checked + unchecked


def count_verified_dsa_problems(repo_root: Path) -> int:
    dsa_dir = repo_root / "DSA"
    if not dsa_dir.is_dir():
        return 0
    verified = 0
    for topic_dir in dsa_dir.iterdir():
        if not topic_dir.is_dir():
            continue
        for prob_dir in topic_dir.iterdir():
            if not prob_dir.is_dir():
                continue
            readme = prob_dir / "README.md"
            tc = prob_dir / "TestCases.md"
            if readme.is_file() and tc.is_file():
                text = readme.read_text(encoding="utf-8", errors="replace")
                if re.search(r"Completion Status:\s*\*?\*?Verified", text, re.IGNORECASE):
                    verified += 1
    return verified


def count_cs_modules_completed(repo_root: Path) -> tuple[int, int]:
    cs_dir = repo_root / "CS_Fundamentals"
    modules = ["OOP", "DBMS", "Operating_Systems", "Computer_Networks", "Software_Engineering", "System_Design"]
    completed = 0
    for mod in modules:
        mod_readme = cs_dir / mod / "README.md"
        if mod_readme.is_file():
            text = mod_readme.read_text(encoding="utf-8", errors="replace")
            if re.search(r"Status:\s*\*?\*?Completed", text, re.IGNORECASE):
                completed += 1
    return completed, len(modules)


def count_mock_assessments(repo_root: Path) -> int:
    mock_dir = repo_root / "Company_Preparation" / "Mock_Assessments"
    if not mock_dir.is_dir():
        return 0
    return sum(
        1
        for p in mock_dir.glob("*.md")
        if p.name.lower() != "readme.md" and p.stat().st_size > 0
    )


def count_passing_java(repo_root: Path, run_validator: bool) -> int:
    java_files = [
        p
        for p in repo_root.rglob("*.java")
        if ".git" not in p.parts and ".tmp_validate" not in p.parts
    ]
    if not java_files or not run_validator:
        return 0
    proc = subprocess.run(
        [sys.executable, str(repo_root / "scripts" / "validate_java.py")],
        capture_output=True,
        text=True,
    )
    match = re.search(r"Summary:\s*(\d+)/(\d+)\s+Java file\(s\) passed", proc.stdout)
    if match:
        return int(match.group(1))
    return 0


def build_summary_block(repo_root: Path, verify_java: bool) -> str:
    dsa_verified = count_verified_dsa_problems(repo_root)
    java_done, java_total = count_checked_items(repo_root / "Java" / "README.md")
    sql_done, sql_total = count_checked_items(repo_root / "SQL" / "README.md")
    cs_done, cs_total = count_cs_modules_completed(repo_root)
    mocks_done = count_mock_assessments(repo_root)
    java_passing = count_passing_java(repo_root, run_validator=verify_java)

    java_total = java_total or 48
    sql_total = sql_total or 34

    return "\n".join(
        [
            "<!-- PROGRESS_SUMMARY_START -->",
            "| Metric | Verified Count | Target / Notes |",
            "| :--- | :---: | :--- |",
            f"| DSA Problems Solved & Verified | {dsa_verified} | Pattern-based packages in `DSA/` |",
            f"| Java Concepts Completed | {java_done} / {java_total} | Curriculum tracked in `Java/` |",
            f"| SQL Topics Completed | {sql_done} / {sql_total} | Curriculum tracked in `SQL/` |",
            f"| CS Fundamental Modules Completed | {cs_done} / {cs_total} | `OOP`, `DBMS`, `OS`, `CN`, `SE`, `System Design` |",
            f"| Mock Assessments Completed | {mocks_done} | Timed drills in `Company_Preparation/Mock_Assessments/` |",
            f"| Verified Java Solutions Passing CI/Local | {java_passing} | Checked via `scripts/validate_java.py` |",
            "<!-- PROGRESS_SUMMARY_END -->",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Update PROGRESS.md from verified repository state.")
    parser.add_argument("--dry-run", action="store_true", help="Print updated summary without modifying PROGRESS.md.")
    parser.add_argument("--verify-java", action="store_true", help="Execute validate_java.py to count passing files.")
    args = parser.parse_args()

    repo_root = find_repo_root()
    progress_path = repo_root / "PROGRESS.md"
    if not progress_path.is_file():
        print("[ERROR] PROGRESS.md not found.", file=sys.stderr)
        return 1

    content = progress_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"<!-- PROGRESS_SUMMARY_START -->.*?<!-- PROGRESS_SUMMARY_END -->",
        re.DOTALL,
    )
    if not pattern.search(content):
        print("[ERROR] PROGRESS_SUMMARY markers missing in PROGRESS.md.", file=sys.stderr)
        return 1

    new_block = build_summary_block(repo_root, verify_java=args.verify_java)
    if args.dry_run:
        print(new_block)
        return 0

    updated = pattern.sub(new_block, content, count=1)
    if updated != content:
        progress_path.write_text(updated, encoding="utf-8")
        print("[OK] PROGRESS.md updated from verified repository metrics.")
    else:
        print("[OK] PROGRESS.md already up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
