# Sum & Product of Divisors

## Core Idea
You never need to list all divisors of a large number to find their sum or product. Using the prime factorization $n = p_1^{a_1} p_2^{a_2} \cdots p_k^{a_k}$, the sum of divisors $\sigma(n)$ factors cleanly into geometric sums, and pairing divisors $d$ with $n/d$ gives the product of all divisors in one line.

## Key Formulas

### 1. Sum of Divisors Function $\sigma(n)$
If $n = p_1^{a_1} p_2^{a_2} \cdots p_k^{a_k}$, then:
$$\sigma(n) = \prod_{i=1}^k \left(1 + p_i + p_i^2 + \dots + p_i^{a_i}\right) = \prod_{i=1}^k \frac{p_i^{a_i + 1} - 1}{p_i - 1}$$
Because $\sigma$ is multiplicative, $\sigma(ab) = \sigma(a)\sigma(b)$ whenever $\gcd(a, b) = 1$.

### 2. Proper Divisors, Perfect, and Abundant Numbers
- **Sum of proper divisors** (all positive divisors except $n$ itself): $s(n) = \sigma(n) - n$.
- **Classification of $n$:**
  - **Deficient:** $s(n) < n$ (equivalently, $\sigma(n) < 2n$).
  - **Perfect:** $s(n) = n$ (equivalently, $\sigma(n) = 2n$), such as $6$ and $28$.
  - **Abundant:** $s(n) > n$ (equivalently, $\sigma(n) > 2n$), such as $12$ and $18$.

### 3. Number and Product of Divisors
- **Number of divisors:** $\tau(n) = (a_1 + 1)(a_2 + 1)\cdots(a_k + 1)$.
- **Product of all positive divisors of $n$:**
  $$\prod_{d \mid n} d = n^{\tau(n)/2}$$
  *(Each pair $\{d, n/d\}$ multiplies to $n$, and there are $\tau(n)/2$ such pairs.)*

---

## Worked Examples

### Example 1: Sum of Divisors of a Composite Number
> *What is the sum of all positive divisors of $360$?*

First find the prime factorization of $360$:
$$360 = 36 \times 10 = (2^2 \cdot 3^2)(2 \cdot 5) = 2^3 \cdot 3^2 \cdot 5^1$$
Apply the $\sigma(n)$ formula:
$$\sigma(360) = (1 + 2 + 4 + 8)(1 + 3 + 9)(1 + 5) = 15 \times 13 \times 6$$
Multiply cleanly:
$$15 \times 6 \times 13 = 90 \times 13 = \mathbf{1170}$$

---

### Example 2: Counting Abundant Numbers
> *How many positive integers $n \le 20$ are abundant?*

A number $n$ is abundant when the sum of its proper divisors $s(n) > n$. Primes and prime powers are always deficient because $\sigma(p^k) = \frac{p^{k+1}-1}{p-1} < 2p^k$. Checking the remaining composite numbers up to $20$:
- $n = 6$: $1 + 2 + 3 = 6$ (perfect)
- $n = 10$: $1 + 2 + 5 = 8 < 10$ (deficient)
- $n = 12$: $1 + 2 + 3 + 4 + 6 = 16 > 12$ (**abundant**)
- $n = 14$: $1 + 2 + 7 = 10 < 14$ (deficient)
- $n = 15$: $1 + 3 + 5 = 9 < 15$ (deficient)
- $n = 18$: $1 + 2 + 3 + 6 + 9 = 21 > 18$ (**abundant**)
- $n = 20$: $1 + 2 + 4 + 5 + 10 = 22 > 20$ (**abundant**)

Thus there are $\mathbf{3}$ abundant numbers up to $20$ ($12, 18,$ and $20$).

---

### Example 3: Recovering $n$ from the Product of Its Divisors
> *The product of all positive divisors of a positive integer $n$ is $729$. What is $n$?*

Use the divisor-product formula $n^{\tau(n)/2} = 729$. Since $729 = 3^6$, $n$ can only have $3$ as a prime factor, so $n = 3^k$ for some positive integer $k$. Then $\tau(n) = k + 1$, and:
$$(3^k)^{(k+1)/2} = 3^6 \implies \frac{k(k+1)}{2} = 6 \implies k(k+1) = 12$$
Since $k > 0$, we get $k = 3$, so:
$$n = 3^3 = \mathbf{27}$$
*(Quick check: the divisors of $27$ are $1, 3, 9, 27$, and $1 \cdot 3 \cdot 9 \cdot 27 = 729$.)*

---

## Quick Tips & Pitfalls
- **Proper vs. all divisors:** Always check whether a problem asks for the sum of *all* divisors ($\sigma(n)$) or *proper* divisors ($\sigma(n) - n$).
- **Odd vs. even $\sigma(n)$:** $\sigma(n)$ is odd if and only if $n$ is a square or twice a square (since $1 + p + \dots + p^a$ is odd for $p = 2$, and for odd $p$ it is odd iff $a$ is even).
- **Odd $\tau(n)$ means perfect square:** In $n^{\tau(n)/2}$, if $\tau(n)$ is odd, $n$ is a perfect square so $n^{1/2}$ is still an integer!

---

**Parent Topic:** [Factors & Multiples](/math_tree/lesson/nt_factors_multiples)
