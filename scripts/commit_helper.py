#!/usr/bin/env python3
"""
Safe Git Contribution & Commit Automation Helper.

Enforces MANUAL mode by default. Supports:
  - MANUAL: inspects Git state, runs safety/health/Java checks, suggests
    conventional commit messages, never commits or pushes automatically.
  - VERIFIED_AUTO_COMMIT: commits verified changes after all checks pass.
  - VERIFIED_AUTO_PUSH: commits and pushes to origin/main (never force-pushes).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def run_cmd(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)


def load_config(repo_root: Path) -> dict:
    cfg_path = repo_root / "scripts" / "automation_config.json"
    if not cfg_path.is_file():
        return {"mode": "MANUAL", "remote": "origin", "branch": "main"}
    return json.loads(cfg_path.read_text(encoding="utf-8"))


def log_activity(repo_root: Path, action: str, mode: str, details: dict) -> None:
    log_dir = repo_root / ".automation_logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "activity.jsonl"
    entry = {
        "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
        "action": action,
        "mode": mode,
        **details,
    }
    with log_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def get_changed_files(repo_root: Path) -> list[str]:
    res = run_cmd(["git", "status", "--porcelain", "-uall"], repo_root)
    if res.returncode != 0:
        return []
    files = []
    for line in res.stdout.splitlines():
        if len(line) >= 4:
            path_part = line[3:].strip().strip('"')
            files.append(path_part)
    return files


def suggest_commits(files: list[str]) -> list[tuple[str, list[str]]]:
    groups: dict[str, list[str]] = {
        "chore(setup): initialize repository tooling and workflows": [],
        "feat(dsa): add verified DSA solution files": [],
        "test(dsa): update DSA test cases": [],
        "feat(java): add Java study notes and examples": [],
        "docs(sql): update SQL study materials": [],
        "docs(cs): update CS fundamentals and interview prep": [],
        "docs(progress): update roadmap, index, and progress logs": [],
        "chore(repo): update repository documentation": [],
    }
    for f in files:
        norm = f.replace("\\", "/")
        if norm.startswith((".github/", "scripts/", ".gitignore")):
            groups["chore(setup): initialize repository tooling and workflows"].append(f)
        elif norm.startswith("DSA/") and norm.endswith(".java"):
            groups["feat(dsa): add verified DSA solution files"].append(f)
        elif norm.startswith("DSA/") and norm.endswith("TestCases.md"):
            groups["test(dsa): update DSA test cases"].append(f)
        elif norm.startswith("Java/"):
            groups["feat(java): add Java study notes and examples"].append(f)
        elif norm.startswith("SQL/"):
            groups["docs(sql): update SQL study materials"].append(f)
        elif norm.startswith(("CS_Fundamentals/", "Interview_Preparation/", "Company_Preparation/", "Aptitude/")):
            groups["docs(cs): update CS fundamentals and interview prep"].append(f)
        elif norm in {"PROGRESS.md", "DAILY_LOG.md", "PROBLEM_INDEX.md", "ROADMAP.md"}:
            groups["docs(progress): update roadmap, index, and progress logs"].append(f)
        else:
            groups["chore(repo): update repository documentation"].append(f)
    return [(msg, paths) for msg, paths in groups.items() if paths]


def run_validations(repo_root: Path, cfg: dict) -> bool:
    ok = True
    if cfg.get("require_health_check", True):
        h = run_cmd([sys.executable, str(repo_root / "scripts" / "repository_health_check.py")], repo_root)
        print(h.stdout.strip())
        if h.returncode != 0:
            print(h.stderr.strip())
            ok = False

    if cfg.get("require_java_validation", True):
        v = run_cmd([sys.executable, str(repo_root / "scripts" / "validate_java.py")], repo_root)
        print(v.stdout.strip())
        if v.returncode != 0:
            print(v.stderr.strip())
            ok = False

    return ok


def cmd_status(repo_root: Path, cfg: dict) -> int:
    mode = cfg.get("mode", "MANUAL")
    branch = run_cmd(["git", "branch", "--show-current"], repo_root).stdout.strip() or "(unborn)"
    remotes = run_cmd(["git", "remote", "-v"], repo_root).stdout.strip()
    changed = get_changed_files(repo_root)

    print(f"Automation Mode : {mode}")
    print(f"Current Branch  : {branch}")
    print(f"Configured Remotes:\n{remotes or '  (none)'}")
    print(f"Modified / Untracked Files ({len(changed)}):")
    for f in changed[:30]:
        print(f"  - {f}")
    if len(changed) > 30:
        print(f"  ... and {len(changed) - 30} more")

    log_activity(repo_root, "status", mode, {"changed_count": len(changed)})
    return 0


def cmd_prepare(repo_root: Path, cfg: dict) -> int:
    mode = cfg.get("mode", "MANUAL")
    changed = get_changed_files(repo_root)
    if not changed:
        print("[OK] Working tree is clean. Nothing to prepare.")
        return 0

    print("=== Running Pre-Commit Validations ===")
    if not run_validations(repo_root, cfg):
        print("[BLOCKED] Validations failed. Fix errors before committing.")
        log_activity(repo_root, "prepare_failed", mode, {"changed_count": len(changed)})
        return 1

    print("\n=== Suggested Conventional Commits ===")
    suggestions = suggest_commits(changed)
    for msg, paths in suggestions:
        print(f"\nCommit message: {msg}")
        for p in paths[:10]:
            print(f"  git add \"{p}\"")
        if len(paths) > 10:
            print(f"  ... ({len(paths)} files total in group)")

    print(f"\n[INFO] Mode is '{mode}'. No files were staged, committed, or pushed.")
    log_activity(repo_root, "prepare_ok", mode, {"groups": len(suggestions), "changed_count": len(changed)})
    return 0


def cmd_run(repo_root: Path, cfg: dict, message: str | None) -> int:
    mode = cfg.get("mode", "MANUAL")
    if mode == "MANUAL":
        print("[BLOCKED] Automation mode is MANUAL. Automatic commits and pushes are disabled.")
        print("Use `py scripts/commit_helper.py prepare` to inspect suggested commands.")
        return 1

    if mode not in {"VERIFIED_AUTO_COMMIT", "VERIFIED_AUTO_PUSH"}:
        print(f"[ERROR] Unknown automation mode: {mode}", file=sys.stderr)
        return 2

    changed = get_changed_files(repo_root)
    if not changed:
        print("[OK] No changes detected — skipping empty commit.")
        return 0

    if not run_validations(repo_root, cfg):
        print("[BLOCKED] Validations failed. Commit aborted.")
        return 1

    commit_msg = message or suggest_commits(changed)[0][0]
    add_res = run_cmd(["git", "add", "--all"], repo_root)
    if add_res.returncode != 0:
        print(add_res.stderr, file=sys.stderr)
        return 1

    # Ensure non-empty staged diff
    diff_res = run_cmd(["git", "diff", "--cached", "--quiet"], repo_root)
    if diff_res.returncode == 0:
        print("[OK] Nothing staged — avoiding empty commit.")
        return 0

    commit_res = run_cmd(["git", "commit", "-m", commit_msg], repo_root)
    print(commit_res.stdout.strip())
    if commit_res.returncode != 0:
        print(commit_res.stderr.strip(), file=sys.stderr)
        return 1

    pushed = False
    if mode == "VERIFIED_AUTO_PUSH":
        remote = cfg.get("remote", "origin")
        branch = cfg.get("branch", "main")
        push_res = run_cmd(["git", "push", remote, branch], repo_root)
        print(push_res.stdout.strip())
        if push_res.returncode != 0:
            print(push_res.stderr.strip(), file=sys.stderr)
            return 1
        pushed = True

    log_activity(repo_root, "commit_run", mode, {"message": commit_msg, "pushed": pushed})
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Safe Git automation helper.")
    parser.add_argument("action", choices=["status", "prepare", "run"], help="Operation to run.")
    parser.add_argument("-m", "--message", help="Explicit commit message (for VERIFIED_AUTO_* run).")
    args = parser.parse_args()

    repo_root = find_repo_root()
    cfg = load_config(repo_root)

    if args.action == "status":
        return cmd_status(repo_root, cfg)
    if args.action == "prepare":
        return cmd_prepare(repo_root, cfg)
    return cmd_run(repo_root, cfg, args.message)


if __name__ == "__main__":
    sys.exit(main())
