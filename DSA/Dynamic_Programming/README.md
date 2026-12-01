# Dynamic Programming (DP)

## When and Why Used
DP optimizes recursive problems that exhibit **overlapping subproblems** and **optimal substructure** by caching results (top-down memoization) or building iteratively (bottom-up tabulation).

## How to Recognize in an Interview
- Problem asks for **count of ways**, **min/max cost**, or **whether a target is achievable**, and greedy choices fail.
- Brute-force recursion branches on choices and recomputes identical `(index, state)` pairs.

## Core Sub-Patterns
- 1D DP (Fibonacci, House Robber, Climbing Stairs)
- 0/1 & Unbounded Knapsack (Subset Sum, Coin Change)
- Grid / 2D DP (Unique Paths, Min Path Sum)
- String DP (Longest Common Subsequence, Edit Distance)
- LIS (Longest Increasing Subsequence)

## Practice Ladder
- **Beginner:** Climbing stairs, house robber, min cost climbing stairs
- **Intermediate:** Coin change, longest increasing subsequence, longest common subsequence, partition equal subset sum
- **Interview:** Edit distance, burst balloons, stock with cooldown

## Completed Problems
*None verified yet. Add packages under `DSA/Dynamic_Programming/<Problem_Name>/`.*
