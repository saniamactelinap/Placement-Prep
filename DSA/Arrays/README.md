# Arrays

## When and Why Used
Arrays store elements in contiguous memory with $O(1)$ random access by index. They are the foundation for subarray problems, in-place transformations, sorting-based reasoning, and frequency counting.

## How to Recognize in an Interview
- Input is a sequence/list where element order or indices matter.
- Questions ask for contiguous subarrays, rotations, merging, duplicates, or running max/min.
- Constraints like $N \le 10^5$ require $O(N)$ or $O(N \log N)$ instead of nested $O(N^2)$ loops.

## Core Sub-Patterns
- Single-pass tracking (running min/max, Kadane's algorithm)
- In-place pointer swaps / cyclic placement
- Prefix/suffix product or sum arrays

## Practice Ladder
- **Beginner:** Largest element, check if sorted, move zeroes to end, rotate array
- **Intermediate:** Maximum subarray sum (Kadane's), merge overlapping intervals, product of array except self
- **Interview:** Trapping rain water, next permutation, subarray sum equals $k$

## Completed Problems
*None verified yet. Add packages under `DSA/Arrays/<Problem_Name>/`.*
