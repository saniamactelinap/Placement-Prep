# Sorting

## When and Why Used
Sorting arranges elements in a predictable order ($O(N \log N)$), unlocking two pointers, binary search, duplicate grouping, and greedy interval algorithms.

## How to Recognize in an Interview
- Relative order in the original array is not required, or you can sort `(value, originalIndex)` pairs.
- Problems involve intervals, scheduling, custom tie-breaking (`Comparator`), or $k$-th order statistics.

## Core Sub-Patterns
- Custom `Arrays.sort` / `Collections.sort` with `Comparator`
- Merge Sort (divide & conquer, inversion count) & Quick Sort partitioning
- Counting / Bucket Sort when value range is bounded

## Practice Ladder
- **Beginner:** Sort colors, merge sorted array, valid anagram via sort
- **Intermediate:** Merge intervals, largest number (custom comparator), sort characters by frequency
- **Interview:** Count inversions, non-overlapping intervals, Skyline / meeting rooms II

## Completed Problems
*None verified yet. Add packages under `DSA/Sorting/<Problem_Name>/`.*
