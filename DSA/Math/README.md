# Mathematical Algorithms

## When and Why Used
Number theory, modular arithmetic, and combinatorics frequently appear in HackerRank and CodeChef assessments to avoid $O(N)$ or $O(\sqrt{N})$ bottlenecks.

## How to Recognize in an Interview
- Large bounds ($10^9$ or $10^{18}$) requiring modulo $10^9 + 7$.
- Divisibility, prime checks, GCD/LCM, fast exponentiation, or digit manipulation.

## Core Sub-Patterns
- Euclidean GCD (`gcd(a, b) = gcd(b, a % b)`)
- Sieve of Eratosthenes ($O(N \log \log N)$ primes)
- Binary (modular) exponentiation ($O(\log E)$)

## Practice Ladder
- **Beginner:** Palindrome number, GCD/LCM, count primes (Sieve)
- **Intermediate:** Pow(x, n), trailing zeroes in factorial, modular exponentiation
- **Interview:** Count primes / prime factorization queries, combinatorics mod $10^9 + 7$

## Completed Problems
*None verified yet. Add packages under `DSA/Math/<Problem_Name>/`.*
