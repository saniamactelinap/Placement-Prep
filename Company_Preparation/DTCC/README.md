# DTCC Priority Preparation Roadmap

**DTCC (Depository Trust & Clearing Corporation)** is the immediate placement target. This module organizes high-priority technical skills, coding patterns, SQL topics, CS fundamentals, and timed mock assessments.

> [!NOTE]
> This guide focuses on core engineering fundamentals and common HackerRank/technical interview patterns. It does **not** claim to know exact future DTCC assessment questions.

---

## 1. Core Priority Stack

| Area | Priority Topics | Repository Location |
| :--- | :--- | :--- |
| **Java** | Collections (`HashMap`, `ArrayList`, `TreeMap`, `PriorityQueue`), `String`/`StringBuilder`, OOP, Exception Handling, `Comparable`/`Comparator`, Streams, Multithreading basics | [Java/](../../Java/README.md) |
| **DSA (Top OA Patterns)** | Arrays, HashMaps, Strings, Sorting, Binary Search, Sliding Window, Two Pointers, Stacks, Queues, Heaps, Trees, Graphs, Dynamic Programming | [DSA/](../../DSA/README.md) |
| **SQL** | `JOIN`s, `GROUP BY`/`HAVING`, Subqueries, CTEs, Window Functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LEAD`, `LAG`), `CASE`, `NULL` handling | [SQL/](../../SQL/README.md) |
| **CS Fundamentals** | OOP & SOLID, DBMS (ACID, Normalization, Indexing, Transactions), OS (Threads, Deadlocks, Scheduling, Memory), Computer Networks (HTTP/HTTPS, TCP/UDP, DNS) | [CS_Fundamentals/](../../CS_Fundamentals/README.md) |
| **Interview & Resume** | Project architecture deep-dives, Java/SQL trade-offs, STAR behavioral stories | [Interview_Preparation/](../../Interview_Preparation/README.md) |

---

## 2. HackerRank Assessment Strategy & Time Management

| Assessment Phase | Recommended Time Budget | Goal |
| :--- | :---: | :--- |
| **First 3–5 minutes** | Read all questions | Identify the easiest/highest-confidence question first; note constraints (`N`, value ranges for `long` vs `int`). |
| **Easy / Warm-up Coding** | 15–20 minutes | Lock in 100% test-case pass rate cleanly without over-engineering. |
| **Medium Coding / SQL** | 25–35 minutes | State brute force mentally, choose optimal pattern, watch edge cases (empty, duplicates, negative, overflow). |
| **MCQs (Java/SQL/CS)** | 1–1.5 min per question | Answer known concepts fast; mark tricky trace questions for a second pass. |
| **Final 5 minutes** | Verification | Check boundary inputs, `Scanner` parsing bugs (`nextInt()` followed by `nextLine()`), and `long` overflow. |

---

## 3. High-Frequency HackerRank Practice Tracks
- HackerRank Problem Solving (Algorithms): https://www.hackerrank.com/domains/algorithms
- HackerRank Data Structures: https://www.hackerrank.com/domains/data-structures
- HackerRank Java Domain: https://www.hackerrank.com/domains/java
- HackerRank SQL Domain: https://www.hackerrank.com/domains/sql
- HackerRank Interview Preparation Kit: https://www.hackerrank.com/interview/interview-preparation-kit

---

## 4. DTCC-Aligned Study Milestones

- [ ] **Week 1–2:** Java Core + Strings + OOP + Collections (`HashMap`, `ArrayList`, `PriorityQueue`, `Comparator`)
- [ ] **Week 3–4:** Arrays, Hashing, Strings, Two Pointers, Sliding Window, Sorting + 1 Timed Easy Mock
- [ ] **Week 5–6:** Binary Search, Stack, Queue, Heap + Core SQL (`JOIN`s, `GROUP BY`, Subqueries, Window Functions) + 1 Timed Medium Mock
- [ ] **Week 7–8:** Trees, Graphs (BFS/DFS), DP basics + DBMS/OS/CN rapid revision + Resume walkthroughs
- [ ] **Week 9+:** Full 90-minute DTCC-style simulated assessments (Java + DSA + SQL + CS MCQs)
