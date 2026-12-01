# Trees

## When and Why Used
Trees model hierarchical relationships. Binary trees are typically solved recursively by combining left and right subtree results (DFS), or level by level using a `Queue` (BFS).

## How to Recognize in an Interview
- Input is a `TreeNode` root with `left` and `right` references.
- Problems ask for depth, diameter, path sums, views, symmetry, or Lowest Common Ancestor (LCA).

## Core Sub-Patterns
- Preorder / Inorder / Postorder DFS
- Level-order BFS (`Queue<TreeNode>` with level size loop)
- Bottom-up subtree return values (height, diameter, balanced check)

## Practice Ladder
- **Beginner:** Maximum depth, invert binary tree, same tree, symmetric tree
- **Intermediate:** Level order traversal, diameter of binary tree, lowest common ancestor, binary tree right side view
- **Interview:** Binary tree maximum path sum, serialize and deserialize binary tree

## Completed Problems
*None verified yet. Add packages under `DSA/Trees/<Problem_Name>/`.*
