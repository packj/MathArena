# 2-Variable Systems (Substitution / Elimination)

## Core Idea
A system of two linear equations in two unknowns ($x$ and $y$) can be solved by **substitution** (solving one equation for a variable and plugging it into the other) or **elimination** (adding or subtracting multiples of the equations to cancel a variable). On competition problems, you can often add or subtract the two equations directly to find $x + y$ or $x - y$ without even solving for $x$ and $y$ separately!

## Key Formulas

### 1. Substitution Method
Best when one variable already has coefficient $1$ or $-1$:
1. Solve one equation for $y$ (or $x$) in terms of the other variable.
2. Substitute into the second equation to get a single-variable linear equation.
3. Back-substitute to find the other variable.

### 2. Elimination Method
Best when coefficients align easily:
1. Multiply one or both equations by constants so that the coefficients of $x$ (or $y$) are equal or opposite.
2. Add or subtract the equations to eliminate that variable.

### 3. Number of Solutions (Geometric Meaning)
For $a_1 x + b_1 y = c_1$ and $a_2 x + b_2 y = c_2$:
- **Unique solution** (intersecting lines): $\frac{a_1}{a_2} \ne \frac{b_1}{b_2}$
- **No solution** (parallel lines): $\frac{a_1}{a_2} = \frac{b_1}{b_2} \ne \frac{c_1}{c_2}$
- **Infinitely many solutions** (same line): $\frac{a_1}{a_2} = \frac{b_1}{b_2} = \frac{c_1}{c_2}$

---

## Worked Examples

### Example 1: Elimination
> *Solve the system $3x + 2y = 19$ and $5x - 2y = 5$. What is $x + y$?*

Notice $+2y$ and $-2y$ are already opposites. Add the two equations directly:
$$(3x + 2y) + (5x - 2y) = 19 + 5 \implies 8x = 24 \implies x = 3$$
Substitute $x = 3$ into $3x + 2y = 19$:
$$9 + 2y = 19 \implies 2y = 10 \implies y = 5$$
Thus $x + y = 3 + 5 = \mathbf{8}$.

---

### Example 2: Direct Combination Shortcut
> *If $4x + 7y = 29$ and $7x + 4y = 37$, what is $x + y$?*

You don't need to find $x$ and $y$ individually! Add the two equations:
$$11x + 11y = 66$$
Divide both sides by $11$:
$$x + y = \mathbf{6}$$

---

### Example 3: Infinitely Many Solutions
> *For what value of $k$ does the system $2x + 3y = 8$ and $6x + ky = 24$ have infinitely many solutions?*

For the two equations to represent the exact same line, the second equation must be a constant multiple of the first. Since $6x = 3 \cdot (2x)$ and $24 = 3 \cdot 8$, the multiplier is $3$:
$$k = 3 \cdot 3 = \mathbf{9}$$

---

## Quick Tips & Pitfalls
- **Look before you grind:** Before eliminating $x$ or $y$, check if adding or subtracting the equations gives $x + y$ or $x - y$ directly.
- **Distribute negatives when subtracting:** If you subtract $(2x - 3y = 5)$ from $(2x + y = 9)$, write $(2x + y) - (2x - 3y) = 4y$, not $-2y$.
- **Word problem check:** In 2-variable word problems (like tickets or mixtures), make sure your final answer matches what was asked (e.g., number of adult tickets, not child tickets).

---

**Parent Topic:** [Systems of Linear Equations](/math_tree/lesson/alg_linear_systems)
