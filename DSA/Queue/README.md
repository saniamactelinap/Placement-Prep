# Queue

## When and Why Used
A Queue (FIFO — `ArrayDeque` or `LinkedList` implementing `Queue` / `Deque` in Java) processes items in arrival order, powering BFS, level-order traversal, and rate-limiting windows.

## How to Recognize in an Interview
- Shortest path in an unweighted graph/grid or level-by-level processing.
- Sliding window max/min (**Monotonic Deque**).
- Task scheduling or circular buffer simulation.

## Core Sub-Patterns
- Standard FIFO BFS queue
- Double-ended monotonic `Deque` for $O(N)$ window extremes
- Circular queue design

## Practice Ladder
- **Beginner:** Implement stack using queues, number of recent calls
- **Intermediate:** Design circular queue, rotting oranges (multi-source BFS), binary tree level order traversal
- **Interview:** Sliding window maximum, shortest path in binary matrix

## Completed Problems
*None verified yet. Add packages under `DSA/Queue/<Problem_Name>/`.*
