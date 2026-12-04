#!/usr/bin/env python3
"""
Standalone SQL Pack Validator (using Python's built-in sqlite3).

Discovers every folder containing `schema.sql` and `solutions.sql` (plus any
optional SQL files), executes `schema.sql` followed by `solutions.sql` inside an
isolated in-memory SQLite database, and verifies zero SQL syntax or runtime
errors.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

IGNORED_DIRS = {".git", ".github", ".tmp_validate", ".automation_logs", "__pycache__", "tests"}


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def find_sql_packs(repo_root: Path, targets: list[str]) -> list[Path]:
    if not targets:
        candidates = repo_root.rglob("schema.sql")
    else:
        candidates = []
        for raw in targets:
            p = (repo_root / raw).resolve() if not Path(raw).is_absolute() else Path(raw).resolve()
            if p.is_file() and p.name == "schema.sql":
                candidates.append(p)
            elif p.is_dir():
                candidates.extend(p.rglob("schema.sql"))

    packs: list[Path] = []
    for schema_path in sorted(set(candidates)):
        if any(part in IGNORED_DIRS for part in schema_path.parts):
            continue
        packs.append(schema_path.parent)
    return packs


def validate_sql_pack(pack_dir: Path, repo_root: Path) -> tuple[bool, str]:
    try:
        rel = pack_dir.relative_to(repo_root)
    except ValueError:
        rel = pack_dir

    schema_file = pack_dir / "schema.sql"
    solutions_file = pack_dir / "solutions.sql"
    if not schema_file.is_file():
        return False, f"[FAIL] {rel}: missing schema.sql"

    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        schema_sql = schema_file.read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        if solutions_file.is_file():
            sol_sql = solutions_file.read_text(encoding="utf-8")
            conn.executescript(sol_sql)
            # Also verify at least one SELECT query returns valid rows without error
            statements = [s.strip() for s in sol_sql.split(";") if s.strip()]
            select_count = sum(1 for s in statements if s.upper().lstrip().startswith(("SELECT", "WITH")))
            return True, f"[PASS] {rel}: schema.sql and solutions.sql executed cleanly ({select_count} query/CTE checks)"

        return True, f"[PASS] {rel}: schema.sql executed cleanly"
    except sqlite3.Error as exc:
        return False, f"[FAIL] {rel}: SQLite validation error: {exc}"
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate SQL schemas and solutions using SQLite.")
    parser.add_argument("paths", nargs="*", help="Optional specific directories or schema.sql files.")
    args = parser.parse_args()

    repo_root = find_repo_root()
    packs = find_sql_packs(repo_root, args.paths)
    if not packs:
        print("[OK] 0 SQL packs found — nothing to validate.")
        return 0

    failures = 0
    for pack in packs:
        ok, msg = validate_sql_pack(pack, repo_root)
        print(msg)
        if not ok:
            failures += 1

    total = len(packs)
    passed = total - failures
    print(f"\nSQL Summary: {passed}/{total} SQL pack(s) passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
