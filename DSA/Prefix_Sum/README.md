# Prefix Sum

## When and Why Used
Precomputing cumulative sums `prefix[i]` turns arbitrary range sum queries `[l, r]` into $O(1)$ subtractions: `prefix[r + 1] - prefix[l]`.

## How to Recognize in an Interview
- Multiple range sum queries on a static array.
- Counting subarrays whose sum equals $k$, is divisible by $k$, or has equal 0s and 1s (pair with `HashMap`).

## Core Sub-Patterns
- 1D / 2D prefix sums
- Prefix sum + `HashMap` (storing earliest or count of prefix sums)
- Difference arrays for batch range updates

## Practice Ladder
- **Beginner:** Running sum of 1D array, find pivot index
- **Intermediate:** Range sum query immutable, subarray sum equals $k$, contiguous array
- **Interview:** Subarray sums divisible by $k$, number of submatrices that sum to target

## Completed Problems
*None verified yet. Add packages under `DSA/Prefix_Sum/<Problem_Name>/`.*
