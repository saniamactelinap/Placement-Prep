# Sliding Window

## When and Why Used
Sliding window tracks a contiguous range `[left, right]` and updates its state incrementally as `right` expands and `left` shrinks, reducing $O(N^2)$ subarray/substring scans to $O(N)$.

## How to Recognize in an Interview
- Problem explicitly asks for a **contiguous subarray** or **substring**.
- Conditions involve a fixed size $k$, or finding the longest/shortest window satisfying a monotonic constraint (e.g., sum $\ge target$, at most $k$ distinct chars).

## Core Sub-Patterns
- Fixed-size window (`right - left + 1 == k`)
- Variable-size window (expand `right`, shrink `left` while invalid or while valid)

## Practice Ladder
- **Beginner:** Maximum average subarray of size $k$, best time to buy and sell stock
- **Intermediate:** Longest substring without repeating characters, longest repeating character replacement, max consecutive ones III
- **Interview:** Minimum window substring, sliding window maximum (with `Deque`)

## Completed Problems
*None verified yet. Add packages under `DSA/Sliding_Window/<Problem_Name>/`.*
