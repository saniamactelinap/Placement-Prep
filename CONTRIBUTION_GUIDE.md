# Contribution & Automation Guide

This repository tracks **genuine, verified placement preparation**. Every commit should reflect real study, problem solving, testing, or documentation improvements.

---

## Core Engineering Rules

1. **Java First:** All coding problem solutions must be written in Java (`public class Main`), self-contained, and runnable with `javac` + `java`.
2. **Isolated Compilation:** Never assume multiple standalone solutions can share one compilation invocation because each uses `public class Main`. Use `py scripts/validate_java.py` to compile and test each solution in an isolated temporary directory.
3. **Verify Before Marking Done:** Do not mark any problem, concept, or test case as verified without running it and observing the actual output.
4. **No Secrets or Junk:** Never commit `.env`, tokens, PATs, `.class` files, IDE state, or generated filler.
5. **No Fake Activity:** Never manufacture empty commits, backdated commits, or repetitive "daily commit" noise.

---

## Conventional Commit Format

Use clear, descriptive commits scoped to the work actually completed:

| Prefix | Usage | Example |
| :--- | :--- | :--- |
| `feat(dsa)` | New verified DSA solution or package | `feat(dsa): add two sum hash map solution` |
| `feat(java)` | New Java concept notes or runnable examples | `feat(java): add inheritance examples` |
| `test(<scope>)` | Added or expanded test cases | `test(arrays): add edge cases for pair problems` |
| `docs(<scope>)` | Study notes, SQL docs, progress updates | `docs(sql): document window functions` |
| `fix(<scope>)` | Bug fix or complexity/edge-case correction | `fix(dsa): correct binary search boundary condition` |
| `chore(<scope>)` | Tooling, CI workflows, or repo maintenance | `chore(ci): add java isolated validation workflow` |

### Meaningful Commit Granularity
A single well-worked problem may legitimately produce separate commits when each step is genuinely completed, for example:
1. `feat(dsa): add two sum brute force solution`
2. `feat(dsa): add two sum hash map solution`
3. `test(arrays): add edge cases for two sum`
4. `docs(dsa): document two sum dry run and complexity`

---

## Git Automation Modes (`scripts/automation_config.json`)

| Mode | Behavior | Default |
| :--- | :--- | :---: |
| `MANUAL` | Inspects status, runs secret/health/Java checks, prepares commit previews; commits/pushes nothing automatically. | **Yes** |
| `VERIFIED_AUTO_COMMIT` | Commits staged/verified work only after passing secret scan, health check, and Java validation. | No |
| `VERIFIED_AUTO_PUSH` | Same as `VERIFIED_AUTO_COMMIT`, plus pushes to `origin/main` (never force-pushes). | No |

> [!CAUTION]
> Keep `mode` set to `"MANUAL"` unless you explicitly decide to enable `VERIFIED_AUTO_COMMIT` or `VERIFIED_AUTO_PUSH`.
