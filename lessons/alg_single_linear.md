# Single-Variable Linear Equations

## Core Idea
A single-variable linear equation has the form $ax + b = cx + d$, where $x$ appears only to the first power. Every such equation can be solved by **clearing fractions**, **collecting $x$-terms on one side and constants on the other**, and **dividing by the coefficient of $x$**—while watching out for special cases with zero or infinitely many solutions.

## Key Formulas

### 1. Standard Solution Strategy
1. **Clear fractions/decimals:** Multiply every term on both sides by the least common multiple ($\text{lcm}$) of all denominators.
2. **Expand & combine:** Distribute parentheses carefully (watch minus signs!) and combine like terms on each side.
3. **Isolate $x$:** Move all $x$-terms to one side and all constants to the other to get $Ax = B$, then $x = \frac{B}{A}$ (when $A \ne 0$).

### 2. Special Cases of $Ax = B$
- **Unique solution ($A \ne 0$):** $x = \frac{B}{A}$.
- **No solution ($A = 0$ and $B \ne 0$):** Reduces to $0 = B$ (a contradiction, e.g., $0x = 5$).
- **Infinitely many solutions ($A = 0$ and $B = 0$):** Reduces to $0 = 0$ (an identity true for all $x$).

### 3. Proportions
If $\frac{a}{b} = \frac{c}{d}$ (with $b, d \ne 0$), **cross-multiply** to get a linear equation:
$$ad = bc$$

---

## Worked Examples

### Example 1: Parentheses and Negative Signs
> *Solve for $x$: $3(2x - 5) - 2(x + 4) = 5x - 19$.*

Distribute on the left side, paying close attention to $-2(x + 4) = -2x - 8$:
$$6x - 15 - 2x - 8 = 5x - 19$$
Combine like terms:
$$4x - 23 = 5x - 19$$
Subtract $4x$ and add $19$ to both sides:
$$-23 + 19 = 5x - 4x \implies x = \mathbf{-4}$$

---

### Example 2: Clearing Fractional Coefficients
> *Solve for $x$: $\dfrac{2x + 1}{3} - \dfrac{x - 4}{4} = \dfrac{5}{2}$.*

The denominators are $3, 4,$ and $2$, whose $\text{lcm}$ is $12$. Multiply every term by $12$:
$$12 \cdot \frac{2x + 1}{3} - 12 \cdot \frac{x - 4}{4} = 12 \cdot \frac{5}{2}$$
$$4(2x + 1) - 3(x - 4) = 6(5)$$
Distribute (remember $-3 \cdot (-4) = +12$):
$$8x + 4 - 3x + 12 = 30$$
$$5x + 16 = 30 \implies 5x = 14 \implies x = \mathbf{\frac{14}{5}}$$

---

### Example 3: Parameter for No Solution
> *For what value of $k$ does the equation $k(x - 2) + 3 = 4x + 7$ have no solution?*

Expand and group $x$-terms on the left and constants on the right:
$$kx - 2k + 3 = 4x + 7$$
$$(k - 4)x = 2k + 4$$
For the equation $Ax = B$ to have **no solution**, we need $A = 0$ and $B \ne 0$:
$$k - 4 = 0 \implies k = \mathbf{4}$$
*(Check: when $k = 4$, the equation becomes $0 \cdot x = 12$, which has no solution.)*

---

## Quick Tips & Pitfalls
- **Minus sign before a fraction:** In $-\frac{x - 4}{4}$, the minus sign applies to the *entire* numerator! Keep parentheses: $-3(x - 4) = -3x + 12$, not $-3x - 4$.
- **Multiply *every* term:** When clearing denominators by multiplying by $12$, don't forget to multiply standalone integers or fractions on the other side too.
- **Quick plug-in check:** Always substitute your answer back into the original equation to catch sign or arithmetic slips.

---

**Parent Topic:** [Linear Equations & Systems](/math_tree/lesson/alg_linear)
