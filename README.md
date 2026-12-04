# PLACEMENT-PREP

A structured, test-verified **Placement Preparation & Engineering Growth System** tailored for a pre-final-year Computer Science student targeting **DTCC**, **HackerRank online assessments**, and **product-based software engineering interviews** with **Java** as the primary coding language.

---

## Goals

1. **Master Java** from fundamentals and OOP to Collections, Streams, Multithreading, and JVM internals.
2. **Build pattern-first DSA mastery** — starting from brute force, reasoning through optimizations, verifying edge cases, and testing every standalone Java solution.
3. **Prepare SQL & CS Fundamentals** (OOP, DBMS, OS, Computer Networks, System Design) for technical interviews and HackerRank assessments.
4. **Prioritize DTCC placement readiness** with targeted mock assessments, timed drills, and interview preparation.
5. **Grow a genuine GitHub engineering history** through verified solutions, clean commit conventions, automated health checks, and CI validation.

---

## Repository Architecture

```text
PLACEMENT-PREP/
├── README.md                  # Repository overview & quick start
├── ROADMAP.md                 # Progressive placement & DTCC roadmap
├── PROGRESS.md                # Live verified preparation dashboard
├── DAILY_LOG.md               # Chronological study & execution log
├── PROBLEM_INDEX.md           # Master index of solved DSA/SQL problems
├── CONTRIBUTION_GUIDE.md      # Workflow, commit rules & automation modes
├── .gitignore                 # Excludes compiled artifacts, IDE files & secrets
├── Java/                      # Core Java curriculum & runnable examples
├── DSA/                       # Pattern-based DSA topics & problem packages
├── SQL/                       # SQL concepts, schemas, queries & exercises
├── CS_Fundamentals/           # OOP, DBMS, OS, CN, Software Eng, System Design
├── Aptitude/                  # Quantitative, Logical Reasoning & Verbal prep
├── Company_Preparation/       # DTCC priority prep, HackerRank & mock assessments
├── Interview_Preparation/     # Technical, HR & Resume preparation
├── Resources/                 # Curated platform guides (LeetCode, HackerRank, CodeChef)
├── Templates/                 # Standardized problem, concept & assessment templates
├── scripts/                   # Java validator, progress updater, health & Git helper
└── .github/workflows/         # CI workflows for Java validation & repo health
```

---

## Daily Preparation Workflow

1. Check [ROADMAP.md](./ROADMAP.md) and [DAILY_LOG.md](./DAILY_LOG.md) for today's focus.
2. Study a concept in [Java/](./Java/README.md), [SQL/](./SQL/README.md), or [CS_Fundamentals/](./CS_Fundamentals/README.md).
3. Pick a pattern in [DSA/](./DSA/README.md) and create a dedicated problem package using [Templates/problem_template.md](./Templates/problem_template.md).
4. Write `BruteForce.java`, `Better.java` (when meaningful), and `Optimal.java` using `public class Main`.
5. Document and run cases in `TestCases.md`, then validate with `py scripts/validate_java.py`.
6. Run `py scripts/repository_health_check.py` and `py scripts/update_progress.py`.
7. Update [DAILY_LOG.md](./DAILY_LOG.md) and [PROBLEM_INDEX.md](./PROBLEM_INDEX.md).
8. Review changes with `py scripts/commit_helper.py` (default `MANUAL` mode) before committing and pushing.

---

## Quick Verification Commands (Windows PowerShell)

```powershell
# Validate all Java files (compiled independently in isolated temp dirs)
py scripts/validate_java.py

# Run repository health & secret checks
py scripts/repository_health_check.py

# Refresh verified progress metrics (dry-run or write)
py scripts/update_progress.py --dry-run

# Inspect Git status & commit readiness (MANUAL mode by default)
py scripts/commit_helper.py status
```

---

## Quick Navigation

| Section | Purpose | Link |
| :--- | :--- | :--- |
| Roadmap | Progressive DTCC & placement plan | [ROADMAP.md](./ROADMAP.md) |
| Progress | Verified counts & readiness status | [PROGRESS.md](./PROGRESS.md) |
| Daily Log | Session-by-session verified log | [DAILY_LOG.md](./DAILY_LOG.md) |
| Problem Index | Master DSA problem tracker | [PROBLEM_INDEX.md](./PROBLEM_INDEX.md) |
| Contribution Guide | Commit conventions & automation rules | [CONTRIBUTION_GUIDE.md](./CONTRIBUTION_GUIDE.md) |
| DTCC Prep | Immediate target company roadmap | [Company_Preparation/DTCC/README.md](./Company_Preparation/DTCC/README.md) |
| Daily Automation | 4 independent cron runs daily (6 AM, 1 PM, 5 PM, 8 PM IST; 19 deliverables/day) | [docs/DAILY_AUTOMATION.md](./docs/DAILY_AUTOMATION.md) |
| Monthly Progress | Actual December 2026 Git commit & deliverable tracker | [docs/MONTHLY_PROGRESS.md](./docs/MONTHLY_PROGRESS.md) |
| Daily Practice Index | Auto-generated daily assignments tracker | [Daily_Practice/INDEX.md](./Daily_Practice/INDEX.md) |
| Scripts & Automation | Validation & safe Git helpers | [scripts/README.md](./scripts/README.md) |
