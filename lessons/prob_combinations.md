# Combinations & Committee Selection

## Core Idea
When **order does not matter**—such as choosing a committee, picking a subset of items, or counting pairs of points—we use **combinations** ($\binom{n}{k}$, read "$n$ choose $k$"). You can think of $\binom{n}{k}$ as taking the ordered arrangements $P(n, k)$ and dividing by $k!$ to remove the overcounting of identical groups in different orders.

## Key Formulas

### 1. Binomial Coefficient $\binom{n}{k}$
The number of ways to choose $k$ objects from $n$ distinct objects (order doesn't matter):
$$\binom{n}{k} = \frac{n!}{k!(n - k)!} = \frac{n(n - 1)\cdots(n - k + 1)}{k!}$$
Key special values and symmetry:
- $\binom{n}{0} = \binom{n}{n} = 1$, $\qquad \binom{n}{1} = n$, $\qquad \binom{n}{2} = \frac{n(n - 1)}{2}$
- **Symmetry:** $\binom{n}{k} = \binom{n}{n - k}$ (choosing $k$ to include is the same as choosing $n - k$ to leave out!)

### 2. Multi-Group Selection
When choosing $k_1$ from Group $1$ **and** $k_2$ from Group $2$ independently, multiply:
$$\binom{n_1}{k_1} \cdot \binom{n_2}{k_2}$$

### 3. Geometric Pair Counting
- **Handshakes / line segments** among $n$ points (no $3$ collinear): $\binom{n}{2} = \frac{n(n - 1)}{2}$.
- **Diagonals** of a convex $n$-gon: $\binom{n}{2} - n = \frac{n(n - 3)}{2}$ (subtract the $n$ exterior sides).

---

## Worked Examples

### Example 1: Basic Committee Selection
> *How many ways can a $3$-person committee be chosen from a group of $8$ people?*

Since order on the committee doesn't matter, compute $\binom{8}{3}$:
$$\binom{8}{3} = \frac{8 \times 7 \times 6}{3 \times 2 \times 1} = 8 \times 7 = \mathbf{56}$$

---

### Example 2: Committee with Group Requirements
> *A club has $6$ boys and $5$ girls. How many ways can a $4$-person team be chosen if it must contain exactly $2$ boys and $2$ girls?*

Choose the $2$ boys and $2$ girls separately, then multiply:
- Boys: $\binom{6}{2} = \frac{6 \times 5}{2} = 15$
- Girls: $\binom{5}{2} = \frac{5 \times 4}{2} = 10$

Total teams:
$$15 \times 10 = \mathbf{150}$$

---

### Example 3: Diagonals of a Polygon
> *How many diagonals does a convex $10$-sided polygon (decagon) have?*

Every pair of the $10$ vertices defines either a side or a diagonal. There are $\binom{10}{2} = \frac{10 \times 9}{2} = 45$ pairs of vertices, and $10$ of them are sides of the polygon:
$$\text{Diagonals} = 45 - 10 = \mathbf{35}$$

---

### Example 4: Symmetry Shortcut
> *Evaluate $\binom{12}{10}$.*

Using $\binom{n}{k} = \binom{n}{n - k}$:
$$\binom{12}{10} = \binom{12}{2} = \frac{12 \times 11}{2} = \mathbf{66}$$

---

## Quick Tips & Pitfalls
- **Order matters vs. order doesn't matter:** Choosing a *president, VP, and secretary* is $8 \times 7 \times 6$ (permutations), whereas choosing a *$3$-person committee* is $\binom{8}{3} = 56$ (combinations).
- **"At least" committees:** If a problem asks for "at least $1$ girl," it's often fastest to use complementary counting: $(\text{all } 4\text{-person teams}) - (\text{all-boy teams})$.
- **Avoid double-counting when splitting into "rest":** If you pick $1$ captain first ($\binom{8}{1}$) and then $2$ teammates ($\binom{7}{2}$), you get $8 \times 21 = 168$, which counts every $3$-person team $3$ times (once for each choice of captain). If all roles are identical, just use $\binom{8}{3}$!

---

**Parent Topic:** [Arrangements & Selections](/math_tree/lesson/prob_arrangements_sel)
