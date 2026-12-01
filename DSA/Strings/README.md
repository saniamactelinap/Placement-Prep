# Strings

## When and Why Used
Strings represent immutable character sequences in Java (`String`). Most string problems test frequency counting, palindrome checks, pattern matching, or efficient construction using `StringBuilder`.

## How to Recognize in an Interview
- Input involves words, sentences, substrings, anagrams, palindromes, or parsing rules.
- Repeated string concatenation inside a loop (always switch to `StringBuilder` to avoid $O(N^2)$ copying).

## Core Sub-Patterns
- Fixed-size frequency array (`int[26]` or `int[128]`)
- Two-pointer palindrome expansion / verification
- Sliding window over character counts

## Practice Ladder
- **Beginner:** Reverse words, valid palindrome, valid anagram
- **Intermediate:** Longest substring without repeating characters, group anagrams, string compression
- **Interview:** Minimum window substring, longest palindromic substring, decode string

## Completed Problems
*None verified yet. Add packages under `DSA/Strings/<Problem_Name>/`.*
