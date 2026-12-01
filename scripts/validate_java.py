#!/usr/bin/env python3
"""
Isolated Java Solution Validator.

Compiles each .java file independently inside its own temporary directory so
multiple standalone solutions reusing `public class Main` never collide.
Optionally executes test cases defined in a sibling `tests.json` or fenced
test blocks inside `TestCases.md`.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".github",
    ".tmp_validate",
    ".automation_logs",
    "__pycache__",
    "tmp",
    "out",
    "build",
    "target",
}

TEST_BLOCK_RE = re.compile(
    r"```test-input\s*\n(.*?)```\s*\n+```test-expected\s*\n(.*?)```",
    re.DOTALL,
)


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def collect_java_files(repo_root: Path, targets: list[str]) -> list[Path]:
    if not targets:
        candidates = repo_root.rglob("*.java")
    else:
        candidates = []
        for raw in targets:
            p = (repo_root / raw).resolve() if not Path(raw).is_absolute() else Path(raw).resolve()
            if p.is_file() and p.suffix == ".java":
                candidates.append(p)
            elif p.is_dir():
                candidates.extend(p.rglob("*.java"))

    files: list[Path] = []
    for path in sorted(set(candidates)):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        files.append(path)
    return files


def detect_public_class(text: str) -> str | None:
    match = re.search(r"\bpublic\s+(?:final\s+|abstract\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)", text)
    return match.group(1) if match else None


def detect_main_class(java_file: Path) -> str | None:
    text = java_file.read_text(encoding="utf-8", errors="replace")
    if re.search(r"\bpublic\s+static\s+void\s+main\s*\(", text):
        pub = detect_public_class(text)
        return pub if pub else java_file.stem
    return None


def load_test_cases(java_file: Path) -> list[tuple[str, str, str]]:
    """
    Load test cases from sibling `tests.json` or `TestCases.md`.
    Returns list of (name, stdin_text, expected_stdout).
    """
    parent = java_file.parent
    tests_json = parent / "tests.json"
    if tests_json.is_file():
        data = json.loads(tests_json.read_text(encoding="utf-8"))
        cases = []
        for idx, item in enumerate(data, start=1):
            name = str(item.get("name", f"case_{idx}"))
            inp = str(item.get("input", ""))
            exp = str(item.get("expected", ""))
            cases.append((name, inp, exp))
        return cases

    tc_md = parent / "TestCases.md"
    if tc_md.is_file():
        content = tc_md.read_text(encoding="utf-8", errors="replace")
        cases = []
        for idx, match in enumerate(TEST_BLOCK_RE.finditer(content), start=1):
            cases.append((f"TestCases.md#{idx}", match.group(1), match.group(2)))
        return cases

    return []


def validate_file(java_file: Path, repo_root: Path, run_tests: bool, timeout_sec: int) -> tuple[bool, str]:
    try:
        rel = java_file.relative_to(repo_root)
    except ValueError:
        rel = java_file
    source_text = java_file.read_text(encoding="utf-8", errors="replace")
    pub_class = detect_public_class(source_text)
    target_filename = f"{pub_class}.java" if pub_class else java_file.name

    with tempfile.TemporaryDirectory(prefix="java_val_") as tmpdir:
        tmp_path = Path(tmpdir)
        # Copy under <PublicClass>.java (e.g. Main.java) so BruteForce.java / Optimal.java
        # declaring `public class Main` compile cleanly in isolation.
        isolated_src = tmp_path / target_filename
        shutil.copy2(java_file, isolated_src)

        compile_proc = subprocess.run(
            ["javac", "-encoding", "UTF-8", "-d", str(tmp_path), str(isolated_src)],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
        if compile_proc.returncode != 0:
            err = (compile_proc.stderr or compile_proc.stdout).strip()
            return False, f"[FAIL] {rel}: compilation failed\n{err}"

        if not run_tests:
            return True, f"[PASS] {rel}: compiled cleanly"

        main_class = detect_main_class(java_file)
        cases = load_test_cases(java_file)
        if not main_class or not cases:
            return True, f"[PASS] {rel}: compiled cleanly (no runnable test blocks)"

        for name, stdin_data, expected in cases:
            try:
                run_proc = subprocess.run(
                    ["java", "-cp", str(tmp_path), main_class],
                    input=stdin_data,
                    capture_output=True,
                    text=True,
                    timeout=timeout_sec,
                )
            except subprocess.TimeoutExpired:
                return False, f"[FAIL] {rel} ({name}): timed out after {timeout_sec}s"

            if run_proc.returncode != 0:
                err = (run_proc.stderr or run_proc.stdout).strip()
                return False, f"[FAIL] {rel} ({name}): runtime error\n{err}"

            actual_norm = "\n".join(line.rstrip() for line in run_proc.stdout.strip().splitlines())
            expected_norm = "\n".join(line.rstrip() for line in expected.strip().splitlines())
            if actual_norm != expected_norm:
                return (
                    False,
                    f"[FAIL] {rel} ({name}): output mismatch\n"
                    f"  Expected: {expected_norm!r}\n"
                    f"  Actual:   {actual_norm!r}",
                )

        return True, f"[PASS] {rel}: compiled and passed {len(cases)} test case(s)"


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile and validate Java files in isolation.")
    parser.add_argument("paths", nargs="*", help="Optional specific .java files or directories.")
    parser.add_argument("--compile-only", action="store_true", help="Compile without executing test cases.")
    parser.add_argument("--timeout", type=int, default=10, help="Per-step timeout in seconds (default: 10).")
    args = parser.parse_args()

    if shutil.which("javac") is None or shutil.which("java") is None:
        print("[ERROR] javac/java not found on PATH.", file=sys.stderr)
        return 2

    repo_root = find_repo_root()
    java_files = collect_java_files(repo_root, args.paths)

    if not java_files:
        print("[OK] 0 Java files found — nothing to validate.")
        return 0

    failures = 0
    for jf in java_files:
        ok, message = validate_file(jf, repo_root, run_tests=not args.compile_only, timeout_sec=args.timeout)
        print(message)
        if not ok:
            failures += 1

    total = len(java_files)
    passed = total - failures
    print(f"\nSummary: {passed}/{total} Java file(s) passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
