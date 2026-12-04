#!/usr/bin/env python3
"""Unit tests for multi-deliverable daily generator, validators, and monthly tracker."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import generate_daily_task as gen  # noqa: E402
import validate_java as vjava  # noqa: E402
import validate_sql as vsql  # noqa: E402

SAMPLE_INDEX = """# Daily Practice Index

<!-- DAILY_PRACTICE_INDEX_START -->
| Task ID | Task Title | Topic | Category | Generated Date | File Path | Assignment Status |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
<!-- DAILY_PRACTICE_INDEX_END -->
"""


def make_task(
    task_id: str = "PREP-001",
    title: str = "Two Sum",
    topic: str = "HashMaps",
    category: str = "DSA",
    difficulty: str = "Easy",
) -> dict:
    return {
        "id": task_id,
        "title": title,
        "topic": topic,
        "category": category,
        "difficulty": difficulty,
        "dtcc_priority": "High",
        "focus": f"Practice core concepts for {title}.",
        "learning_objectives": [f"Understand {title}", f"Verify edge cases for {topic}"],
        "resources": [{"label": "LeetCode Problemset", "url": "https://leetcode.com/problemset/"}],
    }


class DailyGeneratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        self.manifest = self.root / "curriculum.json"
        self.output_dir = self.root / "Daily_Practice"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.index = self.output_dir / "INDEX.md"
        self.index.write_text(SAMPLE_INDEX, encoding="utf-8")

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_real_curriculum_has_over_200_valid_tasks(self) -> None:
        real_manifest = REPO_ROOT / "curriculum" / "daily_curriculum.json"
        tasks = gen.load_and_validate_manifest(real_manifest)
        self.assertGreaterEqual(len(tasks), 220)

    def test_all_four_cron_to_session_mappings(self) -> None:
        self.assertEqual(gen.resolve_cron_to_slot("30 0 * * *"), "morning")
        self.assertEqual(gen.resolve_cron_to_slot("30 7 * * *"), "afternoon")
        self.assertEqual(gen.resolve_cron_to_slot("30 11 * * *"), "evening")
        self.assertEqual(gen.resolve_cron_to_slot("30 14 * * *"), "night")
        self.assertEqual(gen.resolve_cron_to_slot("  30   11  *  *  * "), "evening")
        with self.assertRaises(gen.CurriculumError):
            gen.resolve_cron_to_slot("0 12 * * *")

    def test_four_sessions_produce_19_validated_deliverables_per_day(self) -> None:
        tasks = [
            make_task("PREP-002", "Primitive Data Types", "Java", "Java", "Beginner"),
            make_task("PREP-027", "Two Sum", "HashMaps", "DSA", "Easy"),
            make_task("PREP-165", "SQL Basics", "SQL", "SQL", "Beginner"),
            make_task("PREP-175", "OS Deadlocks", "Operating_Systems", "CS_Fundamentals", "Medium"),
        ]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")
        date = dt.date(2026, 12, 5)

        morning = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="morning")
        afternoon = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="afternoon")
        evening = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="evening")
        night = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="night")

        self.assertEqual(morning["task_id"], "PREP-002")
        self.assertEqual(afternoon["task_id"], "PREP-027")
        self.assertEqual(evening["task_id"], "PREP-165")
        self.assertEqual(night["task_id"], "PREP-175")

        # 5 + 5 + 4 + 5 = 19 deliverable commits per day
        total_commits = sum(r["deliverable_count"] for r in (morning, afternoon, evening, night))
        self.assertEqual(morning["deliverable_count"], 5)
        self.assertEqual(afternoon["deliverable_count"], 5)
        self.assertEqual(evening["deliverable_count"], 4)
        self.assertEqual(night["deliverable_count"], 5)
        self.assertEqual(total_commits, 19)

        # Validate generated Java files & DSA test cases with validate_java
        java_files = vjava.collect_java_files(self.root, [])
        self.assertEqual(len(java_files), 3)  # Java Main.java, Java tests/UnitTest.java, DSA Optimal.java
        for jf in java_files:
            ok, msg = vjava.validate_file(jf, self.root, run_tests=True, timeout_sec=10)
            self.assertTrue(ok, msg)

        # Validate generated SQL pack with validate_sql (sqlite3)
        sql_packs = vsql.find_sql_packs(self.root, [])
        self.assertEqual(len(sql_packs), 1)
        ok_sql, sql_msg = vsql.validate_sql_pack(sql_packs[0], self.root)
        self.assertTrue(ok_sql, sql_msg)

        # Duplicate prevention across all 4 slots on the same date
        for slot in ("morning", "afternoon", "evening", "night"):
            repeat = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot=slot)
            self.assertFalse(repeat["generated"])
            self.assertEqual(repeat["skip_reason"], "duplicate")

        _, rows = gen.parse_index_rows(self.index)
        self.assertEqual(len(rows), 4)

    def test_duplicate_prevention_by_id_and_title(self) -> None:
        tasks = [
            make_task("PREP-001", "Java Basics", "Java", "Java", "Beginner"),
            make_task("PREP-002", "SQL Joins", "SQL", "SQL", "Easy"),
            make_task("PREP-003", "Valid Anagram", "Strings", "DSA", "Easy"),
        ]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        seeded = SAMPLE_INDEX.replace(
            gen.INDEX_END_MARKER,
            "| PREP-001 | Old Title | Java | Java | 2026-12-01 (Morning) | [a](a) | GENERATED |\n"
            "| PREP-999 | SQL Joins | SQL | SQL | 2026-12-02 (Evening) | [b](b) | COMPLETED |\n"
            + gen.INDEX_END_MARKER,
        )
        self.index.write_text(seeded, encoding="utf-8")

        res = gen.run_generation(
            manifest_path=self.manifest,
            index_path=self.index,
            output_dir=self.output_dir,
            target_date=dt.date(2026, 12, 3),
            dry_run=False,
            repo_root=self.root,
            slot="afternoon",
        )
        self.assertTrue(res["generated"])
        self.assertEqual(res["task_id"], "PREP-003")
        self.assertTrue((self.output_dir / "DSA" / "Strings" / "Day_003_PREP-003" / "Optimal.java").is_file())

    def test_rerun_idempotency_and_cli_fail_on_duplicate(self) -> None:
        tasks = [make_task("PREP-001", "Java Basics", "Java", "Java", "Beginner")]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        cmd = [
            sys.executable,
            str(REPO_ROOT / "scripts" / "generate_daily_task.py"),
            "--manifest",
            str(self.manifest),
            "--index",
            str(self.index),
            "--output-dir",
            str(self.output_dir),
            "--date",
            "2026-12-06",
            "--cron",
            "30 0 * * *",
            "--fail-on-duplicate",
        ]
        first = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(first.returncode, 0, first.stderr)

        second = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(second.returncode, 1)
        self.assertIn("duplicate", second.stdout.lower() + second.stderr.lower())

    def test_exhausted_curriculum_stops_gracefully(self) -> None:
        tasks = [make_task("PREP-001")]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        first = gen.run_generation(self.manifest, self.index, self.output_dir, dt.date(2026, 12, 1), False, self.root, slot="morning")
        second = gen.run_generation(self.manifest, self.index, self.output_dir, dt.date(2026, 12, 2), False, self.root, slot="morning")

        self.assertTrue(first["generated"])
        self.assertFalse(second["generated"])
        self.assertEqual(second["skip_reason"], "exhausted")

    def test_dry_run_makes_no_filesystem_changes(self) -> None:
        tasks = [make_task("PREP-001", "Java Basics", "Java", "Java", "Beginner")]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        res = gen.run_generation(
            manifest_path=self.manifest,
            index_path=self.index,
            output_dir=self.output_dir,
            target_date=dt.date(2026, 12, 10),
            dry_run=True,
            repo_root=self.root,
            slot="morning",
        )
        self.assertTrue(res["generated"])
        self.assertTrue(res["dry_run"])
        self.assertFalse((self.output_dir / "Java").exists())
        self.assertEqual(self.index.read_text(encoding="utf-8"), SAMPLE_INDEX)

    def test_missing_and_invalid_manifests_raise(self) -> None:
        missing = self.root / "does_not_exist.json"
        with self.assertRaises(gen.CurriculumError):
            gen.run_generation(missing, self.index, self.output_dir, dt.date(2026, 12, 1), False, self.root)

        self.manifest.write_text("{bad json", encoding="utf-8")
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)

        bad_entry = make_task("PREP-001")
        del bad_entry["learning_objectives"]
        self.manifest.write_text(json.dumps([bad_entry]), encoding="utf-8")
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)

        self.manifest.write_text(
            json.dumps([make_task("PREP-001", "A"), make_task("PREP-001", "B")]),
            encoding="utf-8",
        )
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)

        self.manifest.write_text("[]", encoding="utf-8")
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)


if __name__ == "__main__":
    unittest.main()
