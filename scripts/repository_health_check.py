#!/usr/bin/env python3
"""
Repository Health & Secret Safety Check.

Verifies required repository files, tracker markers, absence of junk/compiled
artifacts, absence of duplicate DSA problem folders, secret hygiene, and
problem package completeness.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_FILES = [
    "README.md",
    "ROADMAP.md",
    "PROGRESS.md",
    "DAILY_LOG.md",
    "PROBLEM_INDEX.md",
    "CONTRIBUTION_GUIDE.md",
    ".gitignore",
    "scripts/automation_config.json",
    "Templates/problem_template.md",
    "Templates/concept_template.md",
    "Templates/assessment_template.md",
    "curriculum/daily_curriculum.json",
    "Daily_Practice/INDEX.md",
    "docs/MONTHLY_PROGRESS.md",
]

REQUIRED_MARKERS = {
    "PROGRESS.md": ["<!-- PROGRESS_SUMMARY_START -->", "<!-- PROGRESS_SUMMARY_END -->"],
    "PROBLEM_INDEX.md": ["<!-- PROBLEM_INDEX_TABLE_START -->", "<!-- PROBLEM_INDEX_TABLE_END -->"],
    "Daily_Practice/INDEX.md": ["<!-- DAILY_PRACTICE_INDEX_START -->", "<!-- DAILY_PRACTICE_INDEX_END -->"],
    "docs/MONTHLY_PROGRESS.md": ["<!-- MONTHLY_PROGRESS_START -->", "<!-- MONTHLY_PROGRESS_END -->"],
}

JUNK_EXTENSIONS = {".class", ".jar", ".war", ".ear", ".pyc", ".pyo", ".tmp"}
JUNK_FILENAMES = {".DS_Store", "Thumbs.db", "desktop.ini", ".env"}
IGNORED_DIRS = {".git", ".automation_logs", "__pycache__", ".tmp_validate"}

SECRET_PATTERNS = [
    ("GitHub classic PAT", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("GitHub fine-grained PAT", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Private Key Header", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Generic API Secret Assignment", re.compile(r"(?i)(api_key|secret_key|password|token)\s*[:=]\s*['\"][A-Za-z0-9_\-]{12,}['\"]")),
]

TEXT_EXTENSIONS = {".md", ".java", ".py", ".yml", ".yaml", ".json", ".sql", ".txt", ".gitignore"}


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def check_required_files(repo_root: Path, errors: list[str]) -> None:
    for rel in REQUIRED_FILES:
        if not (repo_root / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    for rel, markers in REQUIRED_MARKERS.items():
        path = repo_root / rel
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            for marker in markers:
                if marker not in text:
                    errors.append(f"Missing required marker {marker!r} in {rel}")


def check_junk_and_empty_files(repo_root: Path, errors: list[str], warnings: list[str]) -> None:
    for path in repo_root.rglob("*"):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue

        rel = path.relative_to(repo_root)
        if path.name in JUNK_FILENAMES or path.name.startswith(".env."):
            errors.append(f"Disallowed junk or sensitive file present: {rel}")
        elif path.suffix.lower() in JUNK_EXTENSIONS:
            errors.append(f"Compiled/temporary artifact should not be in workspace: {rel}")

        if path.stat().st_size == 0:
            warnings.append(f"Empty 0-byte file detected: {rel}")


def check_secrets(repo_root: Path, errors: list[str]) -> None:
    self_path = Path(__file__).resolve()
    for path in repo_root.rglob("*"):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.resolve() == self_path:
            continue
        if path.suffix.lower() not in TEXT_EXTENSIONS and path.name not in {".gitignore"}:
            continue

        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(repo_root)
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"Potential secret detected ({label}) in {rel}")


def check_dsa_packages(repo_root: Path, errors: list[str], warnings: list[str]) -> None:
    dsa_dir = repo_root / "DSA"
    if not dsa_dir.is_dir():
        return

    seen_names: dict[str, Path] = {}
    for topic_dir in sorted(dsa_dir.iterdir()):
        if not topic_dir.is_dir():
            continue
        for prob_dir in sorted(topic_dir.iterdir()):
            if not prob_dir.is_dir():
                continue
            rel = prob_dir.relative_to(repo_root)
            key = prob_dir.name.lower()
            if key in seen_names:
                errors.append(f"Duplicate DSA problem folder name: {rel} conflicts with {seen_names[key]}")
            else:
                seen_names[key] = rel

            readme = prob_dir / "README.md"
            tc = prob_dir / "TestCases.md"
            java_files = list(prob_dir.glob("*.java"))
            if not readme.is_file():
                errors.append(f"DSA problem package missing README.md: {rel}")
            else:
                text = readme.read_text(encoding="utf-8", errors="replace")
                for field in ("Platform:", "Problem Link:", "Difficulty:", "Completion Status:"):
                    if field not in text:
                        warnings.append(f"DSA problem README missing metadata '{field}' in {rel}")
                if "Completion Status: Verified" in text and "http" not in text:
                    errors.append(f"Verified problem missing problem URL in {rel}/README.md")

            if not tc.is_file():
                errors.append(f"DSA problem package missing TestCases.md: {rel}")
            if not java_files:
                errors.append(f"DSA problem package has no .java solutions: {rel}")


def main() -> int:
    repo_root = find_repo_root()
    errors: list[str] = []
    warnings: list[str] = []

    check_required_files(repo_root, errors)
    check_junk_and_empty_files(repo_root, errors, warnings)
    check_secrets(repo_root, errors)
    check_dsa_packages(repo_root, errors, warnings)

    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[ERROR] {e}")

    if errors:
        print(f"\nHealth check FAILED: {len(errors)} error(s), {len(warnings)} warning(s).")
        return 1

    print(f"[OK] Repository health check PASSED ({len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
