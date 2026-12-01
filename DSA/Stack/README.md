# Stack

## When and Why Used
A Stack (LIFO — use `ArrayDeque<T>` in Java, not legacy `Stack`) tracks the most recent unresolved element, enabling $O(N)$ bracket matching, expression parsing, and monotonic queries.

## How to Recognize in an Interview
- Nested structures (parentheses, HTML tags, directory paths).
- "Next greater/smaller element to the left/right" -> **Monotonic Stack**.
- Undo/backtracking simulation.

## Core Sub-Patterns
- Bracket/delimiter matching
- Monotonic increasing/decreasing stack (storing indices)
- Min-stack / two-stack state tracking

## Practice Ladder
- **Beginner:** Valid parentheses, min stack, implement queue using stacks
- **Intermediate:** Daily temperatures, next greater element, evaluate reverse Polish notation, asteroid collision
- **Interview:** Largest rectangle in histogram, basic calculator

## Completed Problems
*None verified yet. Add packages under `DSA/Stack/<Problem_Name>/`.*
