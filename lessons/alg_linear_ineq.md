# Linear & Compound Inequalities (with Integer Bounds)

## Core Idea
Solving linear inequalities works just like solving linear equations—with one critical rule: **multiplying or dividing by a negative number flips the inequality sign**. In competition math, inequalities are often paired with integer constraints, turning an interval bound into a counting or optimization problem.

## Key Formulas

### 1. Inequality Rules & Flipping
- Adding or subtracting any number preserves the inequality.
- Multiplying or dividing by a **positive** number preserves the inequality.
- Multiplying or dividing by a **negative** number **reverses** the inequality ($<$ becomes $>$, $\le$ becomes $\ge$).

### 2. Compound Inequalities
- **"And" chain ($a < f(x) \le b$):** Perform the same operation to all three parts simultaneously.
- **Separate conditions:** Solve each inequality independently, then take the **intersection** (overlap) of the solution sets.

### 3. Counting Integers in an Interval
For integers $a \le b$:
- **Both endpoints included ($a \le n \le b$):** $b - a + 1$ integers.
- **One endpoint included ($a \le n < b$ or $a < n \le b$):** $b - a$ integers.
- **Neither endpoint included ($a < n < b$):** $b - a - 1$ integers *(for $b > a$)*.

---

## Worked Examples

### Example 1: Compound Inequality with Negative Division
> *How many integers $x$ satisfy $-7 < 3 - 2x \le 11$?*

Subtract $3$ from all three parts:
$$-10 < -2x \le 8$$
Divide all three parts by $-2$, **flipping both inequality signs**:
$$5 > x \ge -4 \quad \Longleftrightarrow \quad -4 \le x < 5$$
The integers in $[-4, 5)$ are $-4, -3, -2, -1, 0, 1, 2, 3, 4$, for a total of $5 - (-4) = \mathbf{9}$ integers.

---

### Example 2: Intersection of Two Inequalities
> *How many integers $n$ satisfy both $4n - 7 < 2n + 5$ and $3(n + 1) \ge 2n + 1$?*

Solve each inequality separately:
1. $4n - 7 < 2n + 5 \implies 2n < 12 \implies n < 6$ (so $n \le 5$ for integers).
2. $3n + 3 \ge 2n + 1 \implies n \ge -2$.

Take the intersection: $-2 \le n \le 5$.

Count the integers from $-2$ to $5$ inclusive:
$$5 - (-2) + 1 = \mathbf{8}$$

---

### Example 3: Integer Optimization Word Problem
> *A club has $\$150$ to buy notebooks at $\$7$ each and pens at $\$2$ each. If they must buy at least $25$ items in total, what is the maximum number of notebooks they can buy?*

Let $x$ be the number of notebooks and $y$ be the number of pens:
- Item count: $x + y \ge 25 \implies y \ge 25 - x$.
- Budget: $7x + 2y \le 150$.

To maximize $x$ (the more expensive item), make $y$ as small as possible by setting $y = 25 - x$:
$$7x + 2(25 - x) \le 150$$
$$5x + 50 \le 150 \implies 5x \le 100 \implies x \le 20$$
Check $x = 20, y = 5$: $20 + 5 = 25$ items and $7(20) + 2(5) = 150 \le 150$. Thus the maximum is $\mathbf{20}$.

---

## Quick Tips & Pitfalls
- **Strict vs. inclusive bounds:** Always check whether $<$ or $\le$ is used before counting integers; $n < 6$ means $n \le 5$ for integers, not $n \le 6$.
- **Don't lose track of the flip:** Whenever you divide by $-2$, reverse *every* inequality sign in a compound chain immediately.
- **Round the right way in optimization:** If an inequality gives $x \le 14.8$ for an integer $x$, the maximum integer is $14$ (floor), not $15$.

---

**Parent Topic:** [Inequalities & Absolute Value](/math_tree/lesson/alg_inequalities_abs)
