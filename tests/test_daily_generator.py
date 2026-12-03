#!/usr/bin/env python3
"""Unit tests for scripts/generate_daily_task.py and curriculum manifest."""

from __future__ import annotations

import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import generate_daily_task as gen  # noqa: E402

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
        "focus": "Practice complement lookup with HashMap.",
        "learning_objectives": ["Implement O(N^2) brute force", "Optimize to O(N) HashMap"],
        "resources": [{"label": "LeetCode: Two Sum", "url": "https://leetcode.com/problems/two-sum/"}],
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

    def test_real_curriculum_has_at_least_180_valid_tasks(self) -> None:
        real_manifest = REPO_ROOT / "curriculum" / "daily_curriculum.json"
        tasks = gen.load_and_validate_manifest(real_manifest)
        self.assertGreaterEqual(len(tasks), 180)

    def test_curriculum_selection_and_file_generation(self) -> None:
        tasks = [
            make_task("PREP-001", "Java Basics", "Java", "Java", "Beginner"),
            make_task("PREP-002", "Two Sum", "HashMaps", "DSA", "Easy"),
        ]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        res = gen.run_generation(
            manifest_path=self.manifest,
            index_path=self.index,
            output_dir=self.output_dir,
            target_date=dt.date(2026, 12, 2),
            dry_run=False,
            repo_root=self.root,
        )

        self.assertTrue(res["generated"])
        self.assertEqual(res["task_id"], "PREP-001")
        self.assertEqual(res["day_label"], "Day_001")
        expected_file = self.output_dir / "2026" / "December" / "Day_001" / "README.md"
        self.assertTrue(expected_file.is_file())

        content = expected_file.read_text(encoding="utf-8")
        self.assertIn("Assignment Status:** `GENERATED`", content)
        self.assertIn("Session:** Morning", content)
        self.assertNotIn("Assignment Status:** `COMPLETED`", content)
        self.assertIn("## 1. Beginner Explanation", content)
        self.assertIn("## 8. Completion Checklist", content)

        idx_content = self.index.read_text(encoding="utf-8")
        self.assertIn("| PREP-001 | Java Basics | Java | Java | 2026-12-02 (Morning) |", idx_content)
        self.assertIn("| GENERATED |", idx_content)
        self.assertIn("(2026/December/Day_001/README.md)", idx_content)

    def test_duplicate_prevention_by_id_and_title(self) -> None:
        tasks = [
            make_task("PREP-001", "Java Basics", "Java", "Java", "Beginner"),
            make_task("PREP-002", "SQL Joins", "SQL", "SQL", "Easy"),
            make_task("PREP-003", "Valid Anagram", "Strings", "DSA", "Easy"),
        ]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        # Seed index with PREP-001 by ID and PREP-999 sharing title "SQL Joins"
        seeded = SAMPLE_INDEX.replace(
            gen.INDEX_END_MARKER,
            "| PREP-001 | Old Title | Java | Java | 2026-12-01 | [a](a) | GENERATED |\n"
            "| PREP-999 | SQL Joins | SQL | SQL | 2026-12-02 | [b](b) | COMPLETED |\n"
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
        )
        self.assertTrue(res["generated"])
        self.assertEqual(res["task_id"], "PREP-003")
        self.assertEqual(res["day_label"], "Day_003")

    def test_rerun_idempotency_same_date(self) -> None:
        tasks = [make_task("PREP-001"), make_task("PREP-002", "Valid Anagram")]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")
        date = dt.date(2026, 12, 5)

        first = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="morning")
        second = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="morning")

        self.assertTrue(first["generated"])
        self.assertFalse(second["generated"])
        self.assertIn("already generated", second["reason"])

        _, rows = gen.parse_index_rows(self.index)
        self.assertEqual(len(rows), 1)

    def test_morning_and_night_runs_same_date_generate_distinct_tasks(self) -> None:
        tasks = [
            make_task("PREP-001", "Java Basics", "Java", "Java", "Beginner"),
            make_task("PREP-002", "Two Sum", "HashMaps", "DSA", "Easy"),
            make_task("PREP-003", "Valid Anagram", "Strings", "DSA", "Easy"),
        ]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")
        date = dt.date(2026, 12, 2)

        morning = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="morning")
        night = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="night")
        night_repeat = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot="night")

        self.assertTrue(morning["generated"])
        self.assertTrue(night["generated"])
        self.assertFalse(night_repeat["generated"])

        self.assertEqual(morning["task_id"], "PREP-001")
        self.assertEqual(morning["day_label"], "Day_001")
        self.assertEqual(night["task_id"], "PREP-002")
        self.assertEqual(night["day_label"], "Day_002")

        day1 = self.output_dir / "2026" / "December" / "Day_001" / "README.md"
        day2 = self.output_dir / "2026" / "December" / "Day_002" / "README.md"
        self.assertTrue(day1.is_file())
        self.assertTrue(day2.is_file())
        self.assertIn("PREP-001", day1.read_text(encoding="utf-8"))
        self.assertIn("Session:** Morning", day1.read_text(encoding="utf-8"))
        self.assertIn("PREP-002", day2.read_text(encoding="utf-8"))
        self.assertIn("Session:** Night", day2.read_text(encoding="utf-8"))

        _, rows = gen.parse_index_rows(self.index)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["date"], "2026-12-02 (Morning)")
        self.assertEqual(rows[1]["date"], "2026-12-02 (Night)")

    def test_four_sessions_same_date_rotate_and_prevent_duplicates(self) -> None:
        tasks = [
            make_task("PREP-001", "Java Basics", "Java", "Java", "Beginner"),
            make_task("PREP-027", "Two Sum", "HashMaps", "DSA", "Easy"),
            make_task("PREP-165", "SQL Basics", "SQL", "SQL", "Beginner"),
            make_task("PREP-174", "DBMS Normalization", "DBMS", "CS_Fundamentals", "Medium"),
            make_task("PREP-002", "Java Types", "Java", "Java", "Beginner"),
        ]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")
        date = dt.date(2026, 12, 4)

        results = {}
        for slot in ("morning", "afternoon", "evening", "night"):
            res = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot=slot)
            self.assertTrue(res["generated"], f"Expected {slot} to generate a task")
            results[slot] = res

        # All 4 task IDs and file paths must be unique and follow intelligent rotation
        task_ids = [results[s]["task_id"] for s in ("morning", "afternoon", "evening", "night")]
        self.assertEqual(len(set(task_ids)), 4)
        self.assertEqual(task_ids, ["PREP-001", "PREP-027", "PREP-165", "PREP-174"])

        # Commit messages identify distinct sessions & task IDs
        self.assertIn("morning", results["morning"]["commit_message"])
        self.assertIn("afternoon", results["afternoon"]["commit_message"])
        self.assertIn("evening", results["evening"]["commit_message"])
        self.assertIn("night", results["night"]["commit_message"])

        # Re-running any of the 4 slots on the same date must be skipped
        for slot in ("morning", "afternoon", "evening", "night"):
            repeat = gen.run_generation(self.manifest, self.index, self.output_dir, date, False, self.root, slot=slot)
            self.assertFalse(repeat["generated"], f"Expected repeat {slot} on same date to skip")

        _, rows = gen.parse_index_rows(self.index)
        self.assertEqual(len(rows), 4)
        self.assertEqual([r["date"] for r in rows], [
            "2026-12-04 (Morning)",
            "2026-12-04 (Afternoon)",
            "2026-12-04 (Evening)",
            "2026-12-04 (Night)",
        ])

    def test_auto_slot_utc_hour_mapping(self) -> None:
        self.assertEqual(gen.normalize_slot("auto", dt.datetime(2026, 12, 4, 0, 30, tzinfo=dt.timezone.utc)), "morning")
        self.assertEqual(gen.normalize_slot("auto", dt.datetime(2026, 12, 4, 7, 30, tzinfo=dt.timezone.utc)), "afternoon")
        self.assertEqual(gen.normalize_slot("auto", dt.datetime(2026, 12, 4, 11, 30, tzinfo=dt.timezone.utc)), "evening")
        self.assertEqual(gen.normalize_slot("auto", dt.datetime(2026, 12, 4, 14, 30, tzinfo=dt.timezone.utc)), "night")
        with self.assertRaises(gen.CurriculumError):
            gen.normalize_slot("midnight")

    def test_exhausted_curriculum_stops_gracefully(self) -> None:
        tasks = [make_task("PREP-001")]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        first = gen.run_generation(self.manifest, self.index, self.output_dir, dt.date(2026, 12, 1), False, self.root)
        second = gen.run_generation(self.manifest, self.index, self.output_dir, dt.date(2026, 12, 2), False, self.root)

        self.assertTrue(first["generated"])
        self.assertFalse(second["generated"])
        self.assertIn("All curriculum tasks", second["reason"])

    def test_dry_run_makes_no_filesystem_changes(self) -> None:
        tasks = [make_task("PREP-001")]
        self.manifest.write_text(json.dumps(tasks), encoding="utf-8")

        res = gen.run_generation(
            manifest_path=self.manifest,
            index_path=self.index,
            output_dir=self.output_dir,
            target_date=dt.date(2026, 12, 10),
            dry_run=True,
            repo_root=self.root,
        )
        self.assertTrue(res["generated"])
        self.assertTrue(res["dry_run"])
        self.assertFalse((self.output_dir / "2026").exists())
        self.assertEqual(self.index.read_text(encoding="utf-8"), SAMPLE_INDEX)

    def test_missing_manifest_raises(self) -> None:
        missing = self.root / "does_not_exist.json"
        with self.assertRaises(gen.CurriculumError):
            gen.run_generation(missing, self.index, self.output_dir, dt.date(2026, 12, 1), False, self.root)

    def test_invalid_manifests_raise(self) -> None:
        # Malformed JSON
        self.manifest.write_text("{bad json", encoding="utf-8")
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)

        # Missing required field
        bad_entry = make_task("PREP-001")
        del bad_entry["learning_objectives"]
        self.manifest.write_text(json.dumps([bad_entry]), encoding="utf-8")
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)

        # Duplicate ID
        self.manifest.write_text(
            json.dumps([make_task("PREP-001", "A"), make_task("PREP-001", "B")]),
            encoding="utf-8",
        )
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)

        # Empty list
        self.manifest.write_text("[]", encoding="utf-8")
        with self.assertRaises(gen.CurriculumError):
            gen.load_and_validate_manifest(self.manifest)


if __name__ == "__main__":
    unittest.main()
