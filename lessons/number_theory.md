# Number Theory

## Big Picture
Number theory is the study of the **integers**—the whole numbers we count with, plus zero and negatives. Even though integers seem simple, they hide astonishing patterns! In math competitions like MATHCOUNTS and the AMC, number theory problems rarely require messy calculations. Instead, they reward you for seeing the hidden structure inside numbers: how they break into primes, what remainders they leave, and how their digits behave.

## Core Ideas & Toolkit
- **Prime Factorization (The DNA of Numbers):** Every integer $n > 1$ breaks down uniquely into prime building blocks:
  $$n = p_1^{a_1} p_2^{a_2} \cdots p_k^{a_k}$$
  Once you know a number's prime factorization, you can immediately count its divisors, find $\gcd$ and $\operatorname{lcm}$, or check if it is a perfect square.
- **Divisibility & Remainders:** Instead of caring about the exact size of a huge number like $7^{2025}$, modular arithmetic tracks only its remainder when divided by $m$ (written $a \equiv b \pmod m$).
- **Place Value & Bases:** Writing a number in base $10$ (or base $b$) turns digit puzzles into clean algebraic equations:
  $$\overline{ab}_{10} = 10a + b$$

## How It Connects
Suppose a problem asks: *What is the units digit of $37^{100}$?* You do not multiply $37$ by itself $100$ times! Instead, you combine **place value** (only the units digit $7$ matters) with **modular arithmetic** (powers of $7 \bmod 10$ cycle every $4$ steps: $7, 9, 3, 1, \dots$). Since $100$ is divisible by $4$, the cycle lands on $1$. Every branch of number theory works together like this to turn giant problems into quick mental math.

---

## Outline & Navigation
- [Divisibility, Factors & Multiples](/math_tree/lesson/nt_div_factors) — Divisibility tests, $\gcd$/$\operatorname{lcm}$, and formulas for counting or summing divisors.
- [Primes & Prime Factorization](/math_tree/lesson/nt_primes) — Prime building blocks, the Fundamental Theorem of Arithmetic, and powers of primes in $n!$.
- [Digits, Place Value & Bases](/math_tree/lesson/nt_digits_bases) — Digit puzzles, palindromes, cryptarithms, and counting in non-decimal bases.
- [Powers & Roots](/math_tree/lesson/nt_powers) — Perfect squares, cubes, and algebraic patterns like $a^2 - b^2$ in integers.
- [Modular Arithmetic & Diophantine Equations](/math_tree/lesson/nt_mod_diophantine) — Remainders, congruences, the Chinese Remainder Theorem, and solving equations in integers.

**Parent:** [Math Tree](/math_tree)
