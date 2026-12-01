# Two Pointers

## When and Why Used
Two pointers maintain two indices moving across an array, string, or linked list to achieve $O(N)$ time and $O(1)$ extra space instead of $O(N^2)$ nested loops.

## How to Recognize in an Interview
- Input is sorted (or can be sorted without breaking index rules).
- You need pairs/triplets summing to a target, in-place deduplication, partitioning, or palindrome checking.

## Core Sub-Patterns
- Opposite-ends converging pointers (`left = 0, right = n - 1`)
- Same-direction slow/fast pointers (in-place compaction, cycle detection)
- Merging two sorted sequences

## Practice Ladder
- **Beginner:** Valid palindrome, reverse array in place, remove duplicates from sorted array
- **Intermediate:** Two Sum II (sorted), Container With Most Water, 3Sum, Sort Colors (Dutch National Flag)
- **Interview:** Trapping Rain Water, Minimum Window / Multi-pointer partitioning

## Completed Problems
*None verified yet. Add packages under `DSA/Two_Pointers/<Problem_Name>/`.*
