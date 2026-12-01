# Binary Search

## When and Why Used
Binary search halves the search space each step for $O(\log N)$ lookup on any sorted array or **monotonic search space**.

## How to Recognize in an Interview
- Input is sorted or rotated-sorted.
- Problem asks to "minimize the maximum" or "maximize the minimum" feasible value (Binary Search on Answer).
- Constraints look like $N \le 10^5$ or answer range up to $10^9$.

## Core Sub-Patterns
- Classic exact match & lower/upper bound (`first >= target`)
- Rotated sorted array search
- Binary Search on Answer with a `canAchieve(mid)` feasibility helper

## Practice Ladder
- **Beginner:** Binary search, search insert position, first and last position of element
- **Intermediate:** Search in rotated sorted array, find minimum in rotated sorted array, Koko eating bananas
- **Interview:** Allocate minimum pages / split array largest sum, median of two sorted arrays

## Completed Problems
*None verified yet. Add packages under `DSA/Binary_Search/<Problem_Name>/`.*
