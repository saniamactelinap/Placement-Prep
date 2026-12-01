# Graphs (BFS, DFS & Shortest Paths)

## When and Why Used
Graphs model arbitrary relationships (networks, grids, dependencies, states) as vertices and edges using an adjacency list (`List<List<Integer>>`).

## How to Recognize in an Interview
- Entities have connections, dependencies, prerequisites, islands/grids, or transformations between states.
- **BFS** for shortest unweighted path / minimum steps; **DFS** for connectivity, cycle detection, and exhaustive exploration.

## Core Sub-Patterns
- Grid / Adjacency-list DFS & BFS with `visited` tracking
- Kahn's algorithm (BFS topological sort) for DAG dependencies
- Union-Find (Disjoint Set Union) for dynamic connectivity
- Dijkstra's algorithm (`PriorityQueue`) for non-negative weighted shortest paths

## Practice Ladder
- **Beginner:** Number of islands, flood fill, BFS/DFS traversal
- **Intermediate:** Course schedule I & II (topological sort), clone graph, rotting oranges, bipartite check
- **Interview:** Network delay time (Dijkstra), word ladder, accounts merge (Union-Find)

## Completed Problems
*None verified yet. Add packages under `DSA/Graphs/<Problem_Name>/`.*
