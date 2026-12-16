# Difference of Squares & Integer Power Patterns

## Core Idea
The identity $a^2 - b^2 = (a - b)(a + b)$ turns differences of squares into divisor-pair problems over the integers, and turns products like $(1 - 1/k^2)$ into telescoping chains. For equations involving exponentials like $2^x - 3^y = 1$, combining **modular arithmetic** with **difference of squares** traps the exponents immediately.

## Key Formulas

### 1. Difference of Squares in Integers
$$a^2 - b^2 = (a - b)(a + b)$$
- The factors $(a - b)$ and $(a + b)$ always have the **same parity** (both even or both odd).
- Therefore, an integer $N$ can be written as $a^2 - b^2$ iff $N$ is **odd** or **divisible by $4$** (never $N \equiv 2 \pmod 4$).

### 2. Useful Power & Sum Factorizations
- $a^n - b^n = (a - b)(a^{n-1} + a^{n-2}b + \dots + b^{n-1})$ for all $n \ge 1$.
- **Telescoping ratio:** $1 - \frac{1}{k^2} = \frac{(k - 1)(k + 1)}{k^2}$.

### 3. Bounding & Parity for Integer Powers
- **Adjacent squares:** $(n + 1)^2 - n^2 = 2n + 1$, so no integer lies strictly between $n^2$ and $(n + 1)^2$.
- Check small moduli (mod $3$, mod $4$, mod $8$) to force exponents to be even, odd, or bounded.

---

## Worked Examples

### Example 1: Solving $a^2 - b^2 = N$ in Positive Integers
> *How many pairs of positive integers $(a, b)$ satisfy $a^2 - b^2 = 45$?*

Factor the left side:
$$(a - b)(a + b) = 45$$
Since $a, b > 0$, we have $0 < a - b < a + b$. List all factor pairs $(d_1, d_2)$ of $45$ with $d_1 < d_2$:
- $(1, 45) \implies a - b = 1,\ a + b = 45 \implies a = 23,\ b = 22$
- $(3, 15) \implies a - b = 3,\ a + b = 15 \implies a = 9,\ b = 6$
- $(5, 9) \implies a - b = 5,\ a + b = 9 \implies a = 7,\ b = 2$

All three pairs give valid positive integers $(a, b)$, so there are $\mathbf{3}$ pairs.

---

### Example 2: Telescoping Product with $1 - \frac{1}{k^2}$
> *Evaluate $\left(1 - \frac{1}{2^2}\right)\left(1 - \frac{1}{3^2}\right)\cdots\left(1 - \frac{1}{20^2}\right)$.*

Rewrite each factor using $1 - \frac{1}{k^2} = \frac{(k - 1)(k + 1)}{k^2}$:
$$\left(\frac{1 \cdot 3}{2 \cdot 2}\right)\left(\frac{2 \cdot 4}{3 \cdot 3}\right)\left(\frac{3 \cdot 5}{4 \cdot 4}\right)\cdots\left(\frac{19 \cdot 21}{20 \cdot 20}\right)$$
Group the $(k-1)/k$ fractions and $(k+1)/k$ fractions separately, or cancel diagonally—every middle term cancels:
$$= \frac{1}{2} \cdot \frac{21}{20} = \mathbf{\frac{21}{40}}$$

---

### Example 3: Exponential Diophantine Equation
> *Find all pairs of positive integers $(x, y)$ such that $2^x - 3^y = 1$.*

Reduce modulo $3$: since $3^y \equiv 0 \pmod 3$, we need $2^x \equiv 1 \pmod 3$. Because $2^1 \equiv 2$ and $2^2 \equiv 1 \pmod 3$, $x$ must be even: write $x = 2k$ for a positive integer $k$.

Substitute $x = 2k$ and factor using difference of squares:
$$2^{2k} - 1 = 3^y \implies (2^k - 1)(2^k + 1) = 3^y$$
Thus both $2^k - 1$ and $2^k + 1$ must be powers of $3$. However, their difference is $(2^k + 1) - (2^k - 1) = 2$, so they cannot both be divisible by $3$. Therefore, the smaller factor must equal $1$:
$$2^k - 1 = 1 \implies 2^k = 2 \implies k = 1$$
This gives $x = 2(1) = 2$ and $3^y = 2^2 - 1 = 3 \implies y = 1$. So $(x, y) = \mathbf{(2, 1)}$ is the only solution.

---

## Quick Tips & Pitfalls
- **Same-parity filter:** When solving $(a - b)(a + b) = N$, immediately discard any factor pair $(d_1, d_2)$ where one factor is even and the other is odd—they give half-integers for $a$ and $b$.
- **Don't forget negative or zero solutions** if the problem asks for *integers* instead of *positive integers* (e.g., $b = 0$ is valid for non-negative integers).
- **Adjacent powers of $2$:** $(2^k - 1)$ and $(2^k + 1)$ are consecutive odd numbers, so $\gcd(2^k - 1, 2^k + 1) = 1$.

---

**Parent Topic:** [Powers & Roots](/math_tree/lesson/nt_powers)
