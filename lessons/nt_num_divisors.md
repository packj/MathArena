# Number of Divisors

## Core Idea
Listing all divisors of a large number is slow and error-prone. Instead, **prime factorization** turns counting divisors into a simple multiplication problem: every positive divisor chooses how many copies of each prime factor to include, independently.

## Key Formulas

### 1. The Divisor-Counting Formula $\tau(n)$
Suppose the prime factorization of a positive integer $n$ is:
$$n = p_1^{e_1} p_2^{e_2} \cdots p_k^{e_k}$$
For each prime $p_i$, a divisor can contain $0, 1, 2, \dots, e_i$ copies of $p_i$—that's $e_i + 1$ choices. By the Fundamental Counting Principle, the total number of positive divisors of $n$ is:
$$\tau(n) = (e_1 + 1)(e_2 + 1) \cdots (e_k + 1)$$

### 2. Odd Number of Divisors $\iff$ Perfect Square
Notice that $\tau(n)$ is odd if and only if **every** factor $(e_i + 1)$ is odd, which means every exponent $e_i$ is **even**. Therefore:
- A positive integer $n$ has an **odd number of divisors** if and only if $n$ is a **perfect square**.
- In particular, $\tau(n) = 3$ if and only if $n = p^2$ for a prime $p$.

### 3. Finding the Smallest $n$ with $d$ Divisors
To minimize $n$ for a target divisor count $d$:
1. Factor $d$ into integers $> 1$: $d = (e_1 + 1)(e_2 + 1)\cdots$.
2. Assign the **largest exponents** $e_i$ to the **smallest primes** ($2, 3, 5, \dots$).
3. Compare candidate factorizations (for example, $12 = 12$ vs. $6 \times 2$ vs. $4 \times 3$ vs. $3 \times 2 \times 2$).

---

## Worked Examples

### Example 1: Counting Positive Divisors
> *How many positive divisors does $360$ have?*

First find the prime factorization of $360$:
$$360 = 36 \times 10 = (2^2 \cdot 3^2) \cdot (2 \cdot 5) = 2^3 \cdot 3^2 \cdot 5^1$$
Add $1$ to each exponent and multiply:
$$\tau(360) = (3 + 1)(2 + 1)(1 + 1) = 4 \times 3 \times 2 = \mathbf{24}$$

---

### Example 2: Smallest Integer with a Given Divisor Count
> *What is the smallest positive integer with exactly $12$ positive divisors?*

We want $(e_1 + 1)(e_2 + 1)\cdots = 12$, assigning larger exponents to smaller primes ($2, 3, 5, \dots$):
- $12 = 12 \implies 2^{11} = 2048$
- $12 = 6 \times 2 \implies 2^5 \cdot 3^1 = 32 \cdot 3 = 96$
- $12 = 4 \times 3 \implies 2^3 \cdot 3^2 = 8 \cdot 9 = 72$
- $12 = 3 \times 2 \times 2 \implies 2^2 \cdot 3^1 \cdot 5^1 = 4 \cdot 3 \cdot 5 = \mathbf{60}$

The smallest value is $\mathbf{60}$.

---

### Example 3: Counting Numbers with an Odd Number of Divisors
> *How many positive integers less than $200$ have an odd number of positive divisors?*

An integer has an odd number of divisors if and only if it is a **perfect square**. The positive perfect squares less than $200$ are:
$$1^2, 2^2, 3^2, \dots, 14^2 = 196$$
(since $15^2 = 225 \ge 200$). Thus there are $\mathbf{14}$ such integers.

---

### Example 4: Divisors That Are Multiples of $k$
> *How many positive divisors of $720$ are multiples of $6$?*

Factor $720 = 2^4 \cdot 3^2 \cdot 5^1$. A divisor of $720$ is a multiple of $6 = 2 \cdot 3$ if and only if it equals $6 \cdot m$, where $m$ is a divisor of $\frac{720}{6} = 120$.

Since $120 = 2^3 \cdot 3^1 \cdot 5^1$, the number of such divisors is:
$$\tau(120) = (3 + 1)(1 + 1)(1 + 1) = 4 \times 2 \times 2 = \mathbf{16}$$

---

## Quick Tips & Pitfalls
- **Don't forget the exponent $1$:** A prime with no written exponent (like $5$ in $2^3 \cdot 3^2 \cdot 5$) has $e = 1$, so it contributes a factor of $(1 + 1) = 2$, not $1$.
- **Positive vs. all integer divisors:** Competition problems usually ask for *positive* divisors; if they ask for *all* integer divisors (including negatives), double your answer.
- **Check multiple ways to factor $d$:** For $d = 12$, $2^2 \cdot 3 \cdot 5 = 60$ beats $2^3 \cdot 3^2 = 72$. Always test all partitions of $d$ into factors $> 1$.

---

**Parent Topic:** [Factors & Multiples](/math_tree/lesson/nt_factors_multiples)
