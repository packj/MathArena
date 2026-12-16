# Trailing Zeros & Legendre's Formula

## Core Idea
Factorials like $n!$ grow huge very quickly, so you never want to multiply them out. **Legendre's Formula** lets you find the exact exponent of any prime $p$ in the prime factorization of $n!$—which also tells you how many trailing zeros $n!$ has, or whether a given number divides $n!$.

## Key Formulas

### 1. Legendre's Formula (Exponent of a Prime $p$ in $n!$)
For any prime $p$ and positive integer $n$, the highest power $p^k$ that divides $n!$ is:
$$v_p(n!) = \left\lfloor \frac{n}{p} \right\rfloor + \left\lfloor \frac{n}{p^2} \right\rfloor + \left\lfloor \frac{n}{p^3} \right\rfloor + \dots$$
Keep dividing by higher powers of $p$ (or repeatedly integer-dividing the previous quotient by $p$) until the quotient is $0$.

### 2. Trailing Zeros of $n!$
A trailing zero comes from a factor of $10 = 2 \times 5$. Because $n!$ always has far more factors of $2$ than factors of $5$, the number of trailing zeros in $n!$ is simply the exponent of $5$:
$$\text{Trailing zeros of } n! = v_5(n!) = \left\lfloor \frac{n}{5} \right\rfloor + \left\lfloor \frac{n}{25} \right\rfloor + \left\lfloor \frac{n}{125} \right\rfloor + \dots$$

### 3. Composite Divisors ($a^k \mid n!$)
If the base $a$ is **composite**, factor $a$ into primes first! The **limiting prime** (usually the largest prime factor, or the one with the highest required exponent) determines $k$.

---

## Worked Examples

### Example 1: Trailing Zeros
> *In how many zeros does the decimal representation of $2002!$ end?*

Apply Legendre's Formula with $p = 5$:
- $\lfloor 2002 / 5 \rfloor = 400$
- $\lfloor 400 / 5 \rfloor = 80$
- $\lfloor 80 / 5 \rfloor = 16$
- $\lfloor 16 / 5 \rfloor = 3$
- $\lfloor 3 / 5 \rfloor = 0$

Total trailing zeros: $400 + 80 + 16 + 3 = \mathbf{499}$.

---

### Example 2: Composite Power Dividing $n!$
> *What is the greatest integer $k$ such that $80!$ is divisible by $45^k$?*

Factor $45 = 3^2 \times 5$. Each copy of $45$ needs **two** $3$'s and **one** $5$:
- Count of $5$'s in $80!$: $\lfloor 80/5 \rfloor + \lfloor 80/25 \rfloor = 16 + 3 = 19$.
- Count of $3$'s in $80!$: $\lfloor 80/3 \rfloor + \lfloor 80/9 \rfloor + \lfloor 80/27 \rfloor = 26 + 8 + 2 = 36$.

Since each $45$ uses $3^2$, the $3$'s can form $\lfloor 36 / 2 \rfloor = 18$ copies, while the $5$'s can form $19$ copies.
The limiting factor is $3^2$, so $k = \min(18, 19) = \mathbf{18}$.

---

### Example 3: Least $n$ Such That $m$ Divides $n!$
> *What is the least positive integer $n$ such that $1560$ divides $n!$?*

Factor $1560$:
$$1560 = 10 \times 156 = (2 \times 5) \times (12 \times 13) = 2^3 \times 3 \times 5 \times 13$$
To have a factor of $13$, we need $n \ge 13$. Does $13!$ already contain $2^3 \times 3 \times 5$? Yes—$13!$ has plenty of $2$'s, $3$'s, and $5$'s. So the least $n$ is $\mathbf{13}$.

*(Watch out: if a small prime has a high exponent—for example $1000 = 2^3 \times 5^3$—you need three factors of $5$, which doesn't happen until $n = \mathbf{15}$!)*

---

## Quick Tips & Pitfalls
- **Repeated division shortcut:** Instead of computing $5, 25, 125, 625$, just divide the previous integer quotient by $p$: $2002 \xrightarrow{\div 5} 400 \xrightarrow{\div 5} 80 \xrightarrow{\div 5} 16 \xrightarrow{\div 5} 3$.
- **Don't forget repeated prime powers:** For $45^k = (3^2 \cdot 5)^k$, divide the exponent of $3$ by $2$ before taking the minimum.
- **Check all prime factors** when finding the smallest $n$ such that $m \mid n!$: the largest prime factor isn't always the bottleneck if another prime appears to a high power (like $5^3$ in $1000$).

---

**Parent Topic:** [Primes & Prime Factorization](/math_tree/lesson/nt_primes)
