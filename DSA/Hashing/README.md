# Hashing

## When and Why Used
`HashMap` and `HashSet` provide $O(1)$ average-time lookup, insertion, and membership checking—trading $O(N)$ extra space to eliminate $O(N)$ inner scans.

## How to Recognize in an Interview
- Brute force checks every pair $(i, j)$ looking for a complement or match.
- You need fast frequency counts, duplicate detection, grouping by key, or tracking seen prefix values.

## Core Sub-Patterns
- Complement lookup (`target - nums[i]`)
- Frequency map (`map.getOrDefault(x, 0) + 1`)
- Prefix-sum + HashMap for subarray count/length

## Practice Ladder
- **Beginner:** Contains duplicate, valid anagram, first non-repeating character
- **Intermediate:** Two Sum, Group Anagrams, Top K Frequent Elements, Longest Consecutive Sequence
- **Interview:** Subarray Sum Equals K, LRU Cache (`HashMap` + doubly linked list)

## Completed Problems
*None verified yet. Add packages under `DSA/Hashing/<Problem_Name>/`.*
