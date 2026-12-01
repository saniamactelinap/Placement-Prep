# Heap (PriorityQueue)

## When and Why Used
A Heap (`PriorityQueue` in Java, min-heap by default) gives $O(1)$ access to the min/max element with $O(\log N)$ insertion and removal.

## How to Recognize in an Interview
- Keywords: **"Top K"**, **"K-th largest/smallest"**, **"K closest"**, **"merge K sorted"**, or **"running median"**.
- Need to repeatedly extract the smallest/largest item as new items arrive.

## Core Sub-Patterns
- Fixed size-$K$ min-heap for $K$-th largest (or max-heap for $K$-th smallest)
- Two heaps (max-heap + min-heap) for streaming median
- $K$-way merge using a heap of pointers/iterators

## Practice Ladder
- **Beginner:** Kth largest element in a stream, last stone weight
- **Intermediate:** Kth largest element in an array, top K frequent elements, K closest points to origin
- **Interview:** Merge K sorted lists, find median from data stream, task scheduler

## Completed Problems
*None verified yet. Add packages under `DSA/Heap/<Problem_Name>/`.*
