# Primes & Prime Factorization

## Big Picture
Prime numbers—$2, 3, 5, 7, 11, \dots$—are the atoms of arithmetic. Just as every molecule is built from atoms, every whole number greater than $1$ is built by multiplying primes. Once you break a number into primes, problems about products, sums, divisibility, and even giant factorials like $100!$ become transparent.

## Core Ideas & Toolkit
- **The Fundamental Theorem of Arithmetic (FTA):** Every integer $n > 1$ has a **unique** prime factorization (up to the order of factors):
  $$n = p_1^{a_1} p_2^{a_2} \cdots p_k^{a_k}$$
  If a prime $p$ divides a product $a \cdot b$, then $p$ must divide $a$ or $p$ must divide $b$.
- **Parity of Primes:** Almost all primes are odd—$2$ is the **only even prime**! Whenever a competition problem says two primes add or subtract to an odd number, one of those primes *must* be $2$.
- **Legendre's Formula (Primes in $n!$):** To find the highest power of a prime $p$ that divides $n! = 1 \cdot 2 \cdots n$, count multiples of $p$, $p^2$, $p^3$, and so on:
  $$v_p(n!) = \left\lfloor \frac{n}{p} \right\rfloor + \left\lfloor \frac{n}{p^2} \right\rfloor + \left\lfloor \frac{n}{p^3} \right\rfloor + \dots$$
  Setting $p = 5$ counts the trailing zeros of $n!$ (since $2$s are always more plentiful than $5$s).

## How It Connects
Suppose a problem asks: *How many trailing zeros does $50!$ have, and what is the highest power of $12$ dividing $50!$?* Using **Legendre's Formula**, you count $v_5(50!) = 10 + 2 = 12$ trailing zeros. Then, using **FTA**, since $12 = 2^2 \cdot 3$, you find $v_2(50!) = 47$ and $v_3(50!) = 22$, so $12$ divides $50!$ up to $\min(\lfloor 47/2 \rfloor, 22) = 22$ times.

---

## Outline & Navigation
- [Prime Numbers & Fundamental Theorem of Arithmetic](/math_tree/lesson/nt_prime_fta) — Unique prime factorization, prime-sum/product puzzles, and twin/consecutive primes.
- [Trailing Zeros & Legendre's Formula](/math_tree/lesson/nt_legendre_zeros) — Finding the highest power of a prime dividing $n!$ and counting trailing zeros.

**Parent Topic:** [Number Theory](/math_tree/lesson/number_theory)
