# HackerRank Assessment Practice

Focused preparation for **HackerRank Online Assessments (OAs)** in **Java** and **SQL**.

---

## Common Java Pitfalls on HackerRank
1. **`Scanner` newline trap:** Calling `sc.nextLine()` right after `sc.nextInt()` reads the leftover newline. Consume the newline or parse with `Integer.parseInt(sc.nextLine().trim())`.
2. **Integer overflow:** When constraints allow values up to $10^9$ or sums up to $10^{18}$, use `long` instead of `int`.
3. **Slow I/O on large inputs:** For $N \ge 10^5$, prefer `BufferedReader` + `StringTokenizer` and `StringBuilder` for output.
4. **Java `public class` naming:** Local solutions in this repo use `public class Main` (and HackerRank often uses `Solution` or `Result` inside their harness — keep core logic in clean static/helper methods so porting takes 5 seconds).

---

## Core Practice Links
- Java Practice: https://www.hackerrank.com/domains/java
- SQL Practice: https://www.hackerrank.com/domains/sql
- Interview Preparation Kit: https://www.hackerrank.com/interview/interview-preparation-kit
