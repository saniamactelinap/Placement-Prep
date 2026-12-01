# Data Structures & Algorithms (Pattern-Based System)

A structured, Java-first DSA system focused on **pattern recognition**, **brute-force -> optimal reasoning**, **rigorous edge-case testing**, and **complexity analysis**.

---

## Problem Package Standard

Every DSA problem lives in its own directory: `DSA/<Topic>/<Problem_Name>/`

Required files inside every problem folder:
1. `README.md` — concise original problem statement, intuition, pattern, brute-force/better/optimal walkthroughs, dry run, complexity, edge cases, follow-ups (see [Templates/problem_template.md](../Templates/problem_template.md)).
2. `BruteForce.java` — baseline correct solution (`public class Main`).
3. `Better.java` — intermediate optimization (`public class Main`), **only when a meaningful intermediate approach exists**.
4. `Optimal.java` — best time/space trade-off (`public class Main`).
5. `TestCases.md` — typical, edge, empty, single-element, duplicate, negative, boundary, and large-input cases with verified actual outputs.

> [!IMPORTANT]
> Because standalone solutions reuse `public class Main` for coding-platform compatibility, always compile and run them individually in isolated temp directories using `py scripts/validate_java.py`.

---

## Pattern-Based Topic Map

| Priority (DTCC/OA) | Topic | Core Recognition Signals | Guide |
| :---: | :--- | :--- | :--- |
| High | Arrays | Traversal, subarrays, in-place shifts, Kadane's | [Arrays](./Arrays/README.md) |
| High | Strings | Palindromes, anagrams, frequency counts, parsing | [Strings](./Strings/README.md) |
| High | Hashing | $O(1)$ lookup, frequency map, complement search | [Hashing](./Hashing/README.md) |
| High | Two Pointers | Sorted pairs, partitioning, opposite-end scans | [Two_Pointers](./Two_Pointers/README.md) |
| High | Sliding Window | Contiguous subarray/substring with constraint | [Sliding_Window](./Sliding_Window/README.md) |
| High | Prefix Sum | Range sum queries, subarray sum equals $k$ | [Prefix_Sum](./Prefix_Sum/README.md) |
| High | Binary Search | Sorted space, monotonic predicate ("min/max possible") | [Binary_Search](./Binary_Search/README.md) |
| High | Sorting | Custom order, intervals, greedy preprocessing | [Sorting](./Sorting/README.md) |
| Medium | Recursion | Subproblems, tree/divide-and-conquer structure | [Recursion](./Recursion/README.md) |
| Medium | Backtracking | Generate all combinations/permutations/paths | [Backtracking](./Backtracking/README.md) |
| Medium | Linked List | Pointer manipulation, fast/slow cycle detection | [Linked_List](./Linked_List/README.md) |
| High | Stack | Next greater/smaller, balanced brackets, monotonic stack | [Stack](./Stack/README.md) |
| High | Queue | FIFO processing, level-order BFS, sliding window max | [Queue](./Queue/README.md) |
| High | Heap | Top-K elements, streaming median, merge K sorted | [Heap](./Heap/README.md) |
| High | Trees | Hierarchical DFS/BFS, depth, diameter, LCA | [Trees](./Trees/README.md) |
| Medium | BST | Ordered tree search, inorder sorted property | [BST](./BST/README.md) |
| High | Graphs | Connectivity, BFS shortest path, DFS, topo sort | [Graphs](./Graphs/README.md) |
| Medium | Greedy | Local optimal choice, interval scheduling | [Greedy](./Greedy/README.md) |
| Medium | Dynamic Programming | Overlapping subproblems, optimal substructure | [Dynamic_Programming](./Dynamic_Programming/README.md) |
| Low-Med | Bit Manipulation | XOR pairing, bitmasks, powers of two | [Bit_Manipulation](./Bit_Manipulation/README.md) |
| Low-Med | Math | Primes, GCD/LCM, modular arithmetic | [Math](./Math/README.md) |
