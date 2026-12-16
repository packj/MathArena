# GCD & LCM

## Core Idea
The **Greatest Common Divisor (GCD)** is the largest positive integer that divides two numbers, while the **Least Common Multiple (LCM)** is the smallest positive integer that both numbers divide. Prime factorization gives you both at once (take $\min$ exponents for GCD, $\max$ exponents for LCM), and for large numbers without obvious factors, the **Euclidean Algorithm** finds the GCD in just a few subtractions or remainders.

## Key Formulas

### 1. Prime Factorization Method
If $a = p_1^{e_1} p_2^{e_2} \cdots$ and $b = p_1^{f_1} p_2^{f_2} \cdots$ (allowing exponent $0$ for missing primes):
- $\gcd(a, b) = p_1^{\min(e_1, f_1)} p_2^{\min(e_2, f_2)} \cdots$
- $\text{lcm}(a, b) = p_1^{\max(e_1, f_1)} p_2^{\max(e_2, f_2)} \cdots$

### 2. Fundamental Product Identity (Two Numbers)
For any positive integers $a$ and $b$:
$$\gcd(a, b) \cdot \text{lcm}(a, b) = a \cdot b$$
*(Note: This identity holds for **two** numbers, not three or more!)*

### 3. Euclidean Algorithm
For $a > b > 0$, if $a = bq + r$, then:
$$\gcd(a, b) = \gcd(b, r)$$
Also very useful: $\gcd(a, b) = \gcd(a - b, b)$. In particular, any common divisor of $a$ and $b$ must divide $a - b$ (and any linear combination $ax + by$).

---

## Worked Examples

### Example 1: Using $\gcd(a, b) \cdot \text{lcm}(a, b) = ab$
> *Two positive integers have $\gcd(a, b) = 12$ and $\text{lcm}(a, b) = 360$. If $a = 60$, what is $b$?*

Apply the product identity:
$$12 \times 360 = 60 \times b \implies b = \frac{12 \times 360}{60} = 12 \times 6 = \mathbf{72}$$

---

### Example 2: Euclidean Algorithm on Algebraic/Large Numbers
> *What is $\gcd(2025, 2040)$?*

Instead of factoring $2025$ and $2040$, subtract them:
$$\gcd(2025, 2040) = \gcd(2025, 2040 - 2025) = \gcd(2025, 15)$$
Since $2025$ ends in $5$ and its digit sum is $2 + 0 + 2 + 5 = 9$ (divisible by $3$), $2025$ is divisible by $15$ ($2025 = 15 \times 135$). Therefore:
$$\gcd(2025, 2040) = \mathbf{15}$$

---

### Example 3: Counting Pairs with Given GCD and LCM
> *How many ordered pairs $(a, b)$ of positive integers satisfy $\gcd(a, b) = 6$ and $\text{lcm}(a, b) = 180$?*

Write $a = 6x$ and $b = 6y$ where $\gcd(x, y) = 1$. Since $\gcd(a, b) \cdot \text{lcm}(a, b) = ab$:
$$6 \times 180 = (6x)(6y) \implies xy = \frac{180}{6} = 30$$
Factor $30 = 2 \cdot 3 \cdot 5$. Because $\gcd(x, y) = 1$, each of the $3$ distinct prime factors ($2, 3, 5$) must go **entirely** to $x$ or **entirely** to $y$. That gives $2^3 = \mathbf{8}$ ordered pairs $(x, y)$, and thus $\mathbf{8}$ ordered pairs $(a, b)$.

---

## Quick Tips & Pitfalls
- **Consecutive integers are always coprime:** $\gcd(n, n + 1) = 1$ for every integer $n$, because any common divisor must divide $(n + 1) - n = 1$.
- **Don't apply $\gcd \cdot \text{lcm} = abc$ to $3$ numbers:** For three numbers, use prime factorizations ($\min$ and $\max$ exponents) instead.
- **Ordered vs. unordered pairs:** In Example 3, there are $8$ *ordered* pairs $(a, b)$, which correspond to $4$ *unordered* sets $\{a, b\}$. Always check which one the problem asks for!

---

**Parent Topic:** [Factors & Multiples](/math_tree/lesson/nt_factors_multiples)
