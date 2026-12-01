# Linked List

## When and Why Used
Linked lists store nodes connected by references, allowing $O(1)$ insertion/deletion given a node pointer without contiguous reallocation.

## How to Recognize in an Interview
- Input is a `ListNode` chain; you must reorder, reverse, detect cycles, or merge lists in $O(1)$ extra space.

## Core Sub-Patterns
- Dummy head node to simplify edge cases at head
- Fast and slow pointers (middle node, Floyd's cycle detection)
- In-place pointer reversal (`prev`, `curr`, `next`)

## Practice Ladder
- **Beginner:** Reverse linked list, middle of linked list, merge two sorted lists
- **Intermediate:** Linked list cycle II, remove Nth node from end, add two numbers, reorder list
- **Interview:** Reverse nodes in $k$-group, copy list with random pointer, LRU Cache

## Completed Problems
*None verified yet. Add packages under `DSA/Linked_List/<Problem_Name>/`.*
