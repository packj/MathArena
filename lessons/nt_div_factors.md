# Divisibility, Factors & Multiples

## Big Picture
When does one whole number divide evenly into another? That simple question drives a huge share of middle-school competition problems. Whether you are finding a missing digit in a 6-digit number, synchronizing two repeating events, or counting how many rectangles have area $360$, you are using divisibility, factors, and multiples.

## Core Ideas & Toolkit
- **Digit Tests for Divisibility:** Because our number system uses powers of $10$, you can check divisibility without long division:
  - **Last $k$ digits** test powers of $2$ and $5$ (e.g., last $2$ digits for $4$ or $25$; last $3$ digits for $8$).
  - **Digit sum** tests $3$ and $9$, and **alternating digit sum** tests $11$.
  - **Coprime splitting:** To test $72$, test $8$ and $9$ separately (since $\gcd(8, 9) = 1$).
- **$\gcd$ and $\operatorname{lcm}$:** The greatest common divisor ($\gcd$) takes the **minimum** exponent of each shared prime, while the least common multiple ($\operatorname{lcm}$) takes the **maximum** exponent. Together they satisfy:
  $$\gcd(a, b) \cdot \operatorname{lcm}(a, b) = a \cdot b$$
- **Counting Divisors:** If $n = p_1^{a_1} p_2^{a_2} \cdots p_k^{a_k}$, the number of positive divisors of $n$ is:
  $$\tau(n) = (a_1 + 1)(a_2 + 1)\cdots(a_k + 1)$$

## How It Connects
Imagine a problem asking for the smallest positive multiple of $12$ that has exactly $15$ divisors. First, **divisibility** tells you the number must be a multiple of $12 = 2^2 \cdot 3^1$. Next, **divisor counting** tells you $(a_1 + 1)(a_2 + 1)\cdots = 15 = 3 \times 5$, which forces exponents like $4$ and $2$. Matching the smaller prime $2$ with the larger exponent $4$ gives $2^4 \cdot 3^2 = 144$. Digit rules and factor structure work hand in hand!

---

## Outline & Navigation
- [Divisibility Rules & Digit Tests](/math_tree/lesson/nt_divisibility_rules) — Fast digit-based tests for $2, 3, 4, 5, 8, 9, 11$, and composite numbers.
- [Factors & Multiples](/math_tree/lesson/nt_factors_multiples) — $\gcd$, $\operatorname{lcm}$, the Euclidean algorithm, and counting or summing divisors.

**Parent Topic:** [Number Theory](/math_tree/lesson/number_theory)
