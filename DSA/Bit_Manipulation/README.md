# Bit Manipulation

## When and Why Used
Bitwise operators (`&`, `|`, `^`, `~`, `<<`, `>>`, `>>>`) manipulate binary representations directly in $O(1)$ per operation, often eliminating extra space.

## How to Recognize in an Interview
- Finding a unique non-duplicate number (`x ^ x = 0`).
- Checking/setting/clearing specific flags or generating subsets via bitmasks ($2^N$ for $N \le 20$).

## Core Sub-Patterns
- XOR cancellation (`singleNumber`)
- Brian Kernighan's trick (`n & (n - 1)` clears lowest set bit)
- Bitmask subset enumeration (`1 << n`)

## Practice Ladder
- **Beginner:** Single number, number of 1 bits, power of two, missing number
- **Intermediate:** Counting bits, single number II / III, subsets via bitmask
- **Interview:** Maximum XOR of two numbers, divide two integers without `*`/`/`

## Completed Problems
*None verified yet. Add packages under `DSA/Bit_Manipulation/<Problem_Name>/`.*
