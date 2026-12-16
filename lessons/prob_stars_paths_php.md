# Stars-and-Bars, Lattice Paths & Binomial/Pigeonhole

## Core Idea
Three classic counting tools appear everywhere in combinatorics: **Stars-and-Bars** counts ways to distribute identical items into distinct boxes; **Lattice Paths** count shortest grid routes using combinations; and the **Pigeonhole Principle** guarantees a minimum overlap in the worst-case scenario.

## Key Formulas

### 1. Stars-and-Bars (Distributing $n$ Identical Items into $k$ Distinct Boxes)
- **Allowing empty boxes** ($x_1 + x_2 + \dots + x_k = n$ with $x_i \ge 0$):
  $$\binom{n + k - 1}{k - 1}$$
- **At least $1$ per box** ($x_1 + x_2 + \dots + x_k = n$ with $x_i \ge 1$):
  Pre-place $1$ item in each box first (leaving $n - k$ items), giving:
  $$\binom{n - 1}{k - 1}$$

### 2. Lattice Paths on a Grid
To walk from $(0, 0)$ to $(a, b)$ taking only steps **Right** ($R$) and **Up** ($U$):
- Every shortest path has $a + b$ total steps: $a$ Rights and $b$ Ups.
- Number of paths $= \binom{a + b}{a} = \binom{a + b}{b}$.

### 3. Pigeonhole Principle
- **Basic:** If $n + 1$ items are placed into $n$ boxes, at least one box contains at least $2$ items.
- **Generalized:** If $N$ items are placed into $k$ boxes, at least one box contains at least $\left\lceil \frac{N}{k} \right\rceil$ items.

---

## Worked Examples

### Example 1: Stars-and-Bars (Non-Negative Integers)
> *How many ways can $10$ identical candies be distributed among $4$ children if some children may receive $0$ candies?*

Here $n = 10$ identical stars and $k = 4$ distinct boxes (requiring $k - 1 = 3$ dividers):
$$\binom{10 + 4 - 1}{4 - 1} = \binom{13}{3} = \frac{13 \times 12 \times 11}{3 \times 2 \times 1} = \mathbf{286}$$

---

### Example 2: Stars-and-Bars (Positive Integers)
> *How many ordered triples $(x, y, z)$ of **positive** integers satisfy $x + y + z = 10$?*

Give $1$ to each of $x, y, z$ first, leaving $10 - 3 = 7$ to distribute freely among $3$ variables:
$$\binom{10 - 1}{3 - 1} = \binom{9}{2} = \frac{9 \times 8}{2} = \mathbf{36}$$

---

### Example 3: Lattice Paths Through a Specific Point
> *How many shortest grid paths from $(0, 0)$ to $(5, 4)$ pass through $(2, 2)$?*

Split the trip into two independent stages:
- From $(0, 0)$ to $(2, 2)$: $\binom{2 + 2}{2} = \binom{4}{2} = 6$ paths.
- From $(2, 2)$ to $(5, 4)$ ($3$ steps Right, $2$ steps Up): $\binom{3 + 2}{2} = \binom{5}{2} = 10$ paths.

Multiply the stages:
$$6 \times 10 = \mathbf{60}$$

---

### Example 4: Pigeonhole Principle (Worst-Case Guarantee)
> *A drawer contains $8$ red socks, $6$ blue socks, and $5$ green socks. How many socks must you pull out in the dark to guarantee you have at least $3$ socks of the same color?*

Think of the **worst case**: you avoid getting $3$ of any color for as long as possible by taking $2$ red, $2$ blue, and $2$ green ($6$ socks total). The very next sock **must** create a group of $3$:
$$2 + 2 + 2 + 1 = \mathbf{7}$$

---

## Quick Tips & Pitfalls
- **Identical items, distinct boxes:** Stars-and-Bars applies **only** when the items are *identical* and the boxes are *distinct*. If the items are distinct, each item has $k$ choices ($k^n$).
- **Check $\ge 0$ vs. $\ge 1$:** Read carefully whether variables are *non-negative* integers ($\binom{n+k-1}{k-1}$) or *positive* integers ($\binom{n-1}{k-1}$).
- **For Pigeonhole "guarantee" questions, build the worst case:** Don't divide blindly—ask "what is the maximum number I can pick *without* succeeding?" and then add $1$.

---

**Parent Topic:** [Advanced Counting](/math_tree/lesson/prob_advanced_counting)
