# Linear Diophantine, SFFT & Parity Arguments

## Core Idea
Diophantine equations ask for **integer** solutions, which turns out to be far more restrictive than solving over the real numbers. Three workhorse tools—**linear Diophantine stepping**, **Simon's Favorite Factoring Trick (SFFT)**, and **parity**—either parameterize all solutions, factor the equation into divisor pairs, or prove no solution exists in one line.

## Key Formulas

### 1. Linear Diophantine Equations ($ax + by = c$)
- **Existence:** Integer solutions exist if and only if $\gcd(a, b) \mid c$.
- **All solutions:** If $(x_0, y_0)$ is one solution and $d = \gcd(a, b)$, then every integer solution has the form:
  $$x = x_0 + \frac{b}{d}t, \qquad y = y_0 - \frac{a}{d}t \qquad (t \in \mathbb{Z})$$

### 2. Simon's Favorite Factoring Trick (SFFT)
To solve $axy + bx + cy = d$ in integers, multiply by $a$ (if $a \ne 1$) and add $bc$ to both sides to factor:
$$xy + bx + cy = d \iff (x + c)(y + b) = d + bc$$
Then match $(x + c, y + b)$ to every integer factor pair of $d + bc$.

### 3. Parity Arguments
- $\text{Even} \pm \text{Even} = \text{Even}$, $\text{Odd} \pm \text{Odd} = \text{Even}$, and $\text{Even} \pm \text{Odd} = \text{Odd}$.
- Adding or subtracting an **odd** number always flips parity; doing so an odd number of times flips the starting parity.

---

## Worked Examples

### Example 1: Counting Positive Solutions to $ax + by = c$
> *How many pairs of positive integers $(x, y)$ satisfy $5x + 7y = 100$?*

Rearrange to isolate $5x$:
$$5x = 100 - 7y$$
Since the left side and $100$ are multiples of $5$, $7y$ must be divisible by $5$, which forces $5 \mid y$. Test positive multiples of $5$ for $y$:
- $y = 5 \implies 5x = 100 - 35 = 65 \implies x = 13$ (valid)
- $y = 10 \implies 5x = 100 - 70 = 30 \implies x = 6$ (valid)
- $y = 15 \implies 5x = 100 - 105 = -5 \implies x = -1$ (not positive)

Any larger $y$ gives $x < 0$. Thus there are $\mathbf{2}$ pairs: $(13, 5)$ and $(6, 10)$.

---

### Example 2: Simon's Favorite Factoring Trick (SFFT)
> *How many ordered pairs of positive integers $(x, y)$ satisfy $xy - 3x - 5y = 1$?*

Add $(-3)(-5) = 15$ to both sides so the left side factors:
$$xy - 3x - 5y + 15 = 1 + 15 \implies (x - 5)(y - 3) = 16$$
Since $x, y \ge 1$, we require $x - 5 \ge -4$ and $y - 3 \ge -2$.
- **Positive factor pairs of $16$:** $(1, 16), (2, 8), (4, 4), (8, 2), (16, 1)$. All $5$ give $x \ge 6$ and $y \ge 4$, so all $5$ are valid.
- **Negative factor pairs of $16$:** $(-1, -16), (-2, -8), (-4, -4), (-8, -2), (-16, -1)$. In the first three pairs, $y - 3 \le -4 \implies y \le -1$; in the last two pairs, $x - 5 \le -8 \implies x \le -3$. None give positive $(x, y)$.

Therefore, there are $\mathbf{5}$ ordered pairs.

---

### Example 3: Parity Invariant
> *A grasshopper starts at $0$ on a number line and makes $11$ jumps, each of length $1$ or $3$ (either left or right). How many distinct even integers can the grasshopper land on after $11$ jumps?*

Every jump adds or subtracts an **odd** integer ($\pm 1$ or $\pm 3$), which flips the parity of the grasshopper's position. Starting at $0$ (even):
- After $1$ jump: odd.
- After $2$ jumps: even.
- In general, after $k$ jumps, the position has the same parity as $k$.

Since $11$ is odd, after $11$ jumps the grasshopper **must** be at an odd integer. Thus it can land on $\mathbf{0}$ even integers.

---

## Quick Tips & Pitfalls
- **Check both positive and negative factor pairs in SFFT:** Even when $x, y > 0$, expressions like $(x - 5)(y - 3) = 16$ can sometimes admit negative factor pairs if the shifts are large enough (e.g., $x - 5 = -2 \implies x = 3 > 0$!). Always check the lower bounds $x \ge 1, y \ge 1$.
- **Step by $b/d$ and $a/d$:** Once you find one solution to $ax + by = c$, you don't need to guess any more—just add $b/d$ to $x$ and subtract $a/d$ from $y$.
- **Parity first:** Before doing casework on a grid, game, or Diophantine equation, check whether the two sides can even have the same parity.

---

**Parent Topic:** [Modular Arithmetic & Diophantine Equations](/math_tree/lesson/nt_mod_diophantine)
