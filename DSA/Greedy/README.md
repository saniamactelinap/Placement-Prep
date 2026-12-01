# Greedy

## When and Why Used
Greedy algorithms make a locally optimal choice at each step when a mathematical exchange argument guarantees it leads to a global optimum—often in $O(N \log N)$ after sorting.

## How to Recognize in an Interview
- Choices don't require revisiting past decisions (unlike DP).
- Problems involve interval scheduling, merging, jump reachability, or sorting by deadline/end-time.

## Core Sub-Patterns
- Sort intervals by end time (activity selection / non-overlapping intervals)
- Sort by start time + track running max end
- Furthest reach / two-pass greedy (candy, gas station)

## Practice Ladder
- **Beginner:** Assign cookies, lemonade change, best time to buy and sell stock II
- **Intermediate:** Jump game I & II, gas station, non-overlapping intervals, partition labels
- **Interview:** Minimum number of platforms / meeting rooms, job sequencing

## Completed Problems
*None verified yet. Add packages under `DSA/Greedy/<Problem_Name>/`.*
