# Backtracking

## When and Why Used
Backtracking systematically explores all candidate choices along a decision tree and **undoes** (backtracks) the last choice whenever a branch completes or violates constraints.

## How to Recognize in an Interview
- Output asks for **"all possible"** subsets, permutations, combinations, partitions, or valid board placements.
- Input size $N$ is typically small ($N \le 15$ to $20$).

## Core Sub-Patterns
- Choose -> Explore -> Unchoose template
- Duplicate skipping on sorted input (`if (i > start && nums[i] == nums[i - 1]) continue;`)
- Grid DFS with visited marking & unmarking

## Practice Ladder
- **Beginner:** Subsets, permutations, combinations
- **Intermediate:** Combination Sum I & II, word search, palindrome partitioning
- **Interview:** N-Queens, Sudoku Solver, expression add operators

## Completed Problems
*None verified yet. Add packages under `DSA/Backtracking/<Problem_Name>/`.*
