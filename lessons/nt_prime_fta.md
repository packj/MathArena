# Prime Numbers & Fundamental Theorem of Arithmetic

## Core Idea
Every integer greater than $1$ factors uniquely into primes, which serve as the "atoms" of arithmetic. In competition problems, pairing unique prime factorization with **parity** (the fact that $2$ is the only even prime) and **modular arithmetic** (especially mod $3$) cracks prime-sum and prime-gap puzzles immediately.

## Key Formulas

### 1. Fundamental Theorem of Arithmetic (FTA)
Every integer $n > 1$ can be written uniquely (up to the order of factors) as:
$$n = p_1^{a_1} p_2^{a_2} \cdots p_k^{a_k}$$
where $p_1 < p_2 < \dots < p_k$ are primes and $a_i \ge 1$ are integers.

### 2. Parity of Primes ($p = 2$ is Special)
- $2$ is the **only even prime**; every prime $p > 2$ is odd.
- Whenever a sum or difference of two primes is **odd** (or a sum of three primes is **even**), at least one of the primes must be $2$.

### 3. Modular Restrictions on Primes
- Every prime $p > 3$ satisfies $p \equiv 1$ or $5 \pmod 6$ (equivalently, $p \equiv \pm 1 \pmod 6$).
- In any arithmetic progression of primes with common difference not divisible by $3$ (such as $p, p+2, p+4$), one term is divisible by $3$, forcing that term to equal $3$.

---

## Worked Examples

### Example 1: Prime-Sum and Product Puzzle
> *The sum of three prime numbers is $44$. If the difference between the two largest primes is $4$, what is the product of all three primes?*

The sum of three odd integers is odd, yet $44$ is even. Therefore, one of the three primes must be even, so the smallest prime is $2$. Let the other two primes be $p$ and $p + 4$:
$$2 + p + (p + 4) = 44 \implies 2p + 6 = 44 \implies 2p = 38 \implies p = 19$$
Check that $19$ and $19 + 4 = 23$ are both prime—they are! The product of the three primes is:
$$2 \times 19 \times 23 = 38 \times 23 = \mathbf{874}$$

---

### Example 2: Using Unique Prime Factorization
> *If $2^a \cdot 3^b \cdot 5^c = 18000$ for positive integers $a, b, c$, what is $a + b + c$?*

Factor $18000$ into primes:
$$18000 = 18 \times 1000 = (2 \cdot 3^2) \times (2^3 \cdot 5^3) = 2^4 \cdot 3^2 \cdot 5^3$$
By the Fundamental Theorem of Arithmetic, the exponents must match: $a = 4$, $b = 2$, and $c = 3$. Thus:
$$a + b + c = 4 + 2 + 3 = \mathbf{9}$$

---

### Example 3: Prime Triplets
> *Find all prime numbers $p$ such that $p$, $p + 2$, and $p + 4$ are all prime.*

Consider $p \pmod 3$:
- If $p \equiv 1 \pmod 3$, then $p + 2 \equiv 3 \equiv 0 \pmod 3$, so $3 \mid (p + 2)$. Since $p + 2 > 3$, it cannot be prime.
- If $p \equiv 2 \pmod 3$, then $p + 4 \equiv 6 \equiv 0 \pmod 3$, so $3 \mid (p + 4)$, which again cannot be prime.
- Thus we must have $p \equiv 0 \pmod 3$. Since $p$ is prime, $p = 3$.

Checking $p = 3$ gives $(3, 5, 7)$, which are all prime. So $p = \mathbf{3}$ is the only solution.

---

## Quick Tips & Pitfalls
- **$1$ is NOT prime:** Never count $1$ as a prime number; $2$ is the smallest prime.
- **Think mod $2$ and mod $3$ first:** Most prime-puzzle constraints collapse immediately when you check parity ($2$) and divisibility by $3$.
- **Testing primality:** To check if $n$ is prime, you only need to test prime divisors up to $\sqrt{n}$.

---

**Parent Topic:** [Primes & Prime Factorization](/math_tree/lesson/nt_primes)
