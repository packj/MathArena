# Arithmetic & Geometric Sequences & Series

## Core Idea
Sequence and series problems test your ability to spot a constant difference (arithmetic), a constant ratio (geometric), or a clean pairing/telescoping pattern—turning a long sum or far-away term into a quick formula.

## Key Formulas

### 1. Arithmetic Sequences (Constant Difference $d$)
- **$n$-th term:** $a_n = a_1 + (n - 1)d$, or more generally $a_n = a_m + (n - m)d$.
- **Number of terms** from $a_1$ to $a_n$: $n = \frac{a_n - a_1}{d} + 1$ *(don't forget the $+1$!)*.
- **Sum of $n$ terms:**
  $$S_n = n \cdot \frac{a_1 + a_n}{2} = \frac{n}{2}\bigl(2a_1 + (n-1)d\bigr)$$
- **Useful special sums:**
  - First $n$ positive integers: $1 + 2 + \dots + n = \frac{n(n+1)}{2}$
  - First $n$ positive odd integers: $1 + 3 + 5 + \dots + (2n-1) = n^2$

### 2. Geometric Sequences (Constant Ratio $r$)
- **$n$-th term:** $a_n = a_1 r^{n-1}$.
- **Finite sum** ($r \ne 1$): $S_n = a_1 \frac{r^n - 1}{r - 1}$.
- **Infinite sum** ($|r| < 1$): $S_\infty = \frac{a_1}{1 - r}$.

### 3. Pairing & Telescoping Tricks
When terms alternate in sign or cancel in a chain, **group consecutive pairs** or **simplify the general $k$-th term** before adding or multiplying.

---

## Worked Examples

### Example 1: Finding a Distant Term Without $a_1$
> *In an arithmetic sequence, the $7^{\text{th}}$ term is $30$, and the $11^{\text{th}}$ term is $60$. What is the $21^{\text{st}}$ term?*

Use the step difference directly:
$$11 - 7 = 4 \text{ steps} \implies 4d = 60 - 30 = 30 \implies d = 7.5$$
Now jump from the $11^{\text{th}}$ term to the $21^{\text{st}}$ term ($10$ steps):
$$a_{21} = a_{11} + 10d = 60 + 10(7.5) = \mathbf{135}$$

---

### Example 2: Arithmetic Sum Word Problem
> *The first row of a movie theater has $11$ seats. Each successive row has one more seat than the previous row. What is the number of seats if there are $30$ rows?*

Here $a_1 = 11$, $d = 1$, and $n = 30$. Find the last row:
$$a_{30} = 11 + (30 - 1)(1) = 40$$
Multiply the number of rows by the average of the first and last row:
$$S_{30} = 30 \cdot \frac{11 + 40}{2} = 15 \times 51 = \mathbf{765}$$

---

### Example 3: Pairing Alternating Terms
> *The $n^{\text{th}}$ term of a sequence is $a_n = (-1)^{n+1}(3n + 2)$. What is $a_1 + a_2 + \dots + a_{100}$?*

Write out the first few terms and group them in pairs:
$$a_1 + a_2 = 5 - 8 = -3, \qquad a_3 + a_4 = 11 - 14 = -3$$
Every pair $(a_{2k-1} + a_{2k})$ equals $-3$. Since there are $100 / 2 = 50$ pairs:
$$S_{100} = 50 \times (-3) = \mathbf{-150}$$

---

### Example 4: Recursive Sequences
> *A sequence is defined by $a_1 = a_2 = 1$ and $a_{n+2} = a_{n+1} + 2a_n$ for $n > 0$. What is the least $k$ for which $a_k > 1000$?*

For small $k$, just compute term-by-term carefully:
$$1,\ 1,\ 3,\ 5,\ 11,\ 21,\ 43,\ 85,\ 171,\ 341,\ 683,\ 1365$$
Counting from $a_1 = 1$, the first term over $1000$ is $a_{12} = 1365$, so $k = \mathbf{12}$.

---

## Quick Tips & Pitfalls
- **Off-by-one errors:** Always check the number of terms with $\frac{\text{last} - \text{first}}{d} + 1$.
- **Middle term = average:** For an arithmetic sequence with an *odd* number of terms, $\text{Sum} = (\text{number of terms}) \times (\text{middle term})$.
- **Odd vs. even sums:** $1 + 3 + \dots + (2n-1) = n^2$, and $2 + 4 + \dots + 2n = n(n+1)$.

---

**Parent Topic:** [Patterns, Sequences & Calendar/Clock](/math_tree/lesson/arith_patterns_calendar)
