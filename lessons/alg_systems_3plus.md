# 3+ Variable & Symmetric Systems

## Core Idea
When a system has three or more variables, brute-force substitution gets messy fast. Instead, look for **symmetry** (adding or multiplying all equations at once) or **clever linear combinations** that jump straight to the target expression without ever solving for each variable individually.

## Key Formulas

### 1. Cyclic & Symmetric Sums
When variables appear in a balanced cycle (such as $x+y$, $y+z$, $z+x$), **add all equations together** first to find $x + y + z$:
$$(x + y) + (y + z) + (z + x) = 2(x + y + z)$$
Once you know $x + y + z$, subtract any single pair equation to isolate the missing variable.

### 2. Targeted Linear Combinations
If you are asked for an expression like $a + b + c$ from two equations in $a, b, c$:
- Look for constants $p, q$ such that $p(\text{Eq. 1}) + q(\text{Eq. 2})$ directly produces the desired coefficients.
- You do **not** need enough equations to find $a, b,$ and $c$ individually!

### 3. Systematic Elimination (Gaussian Style)
For general $3 \times 3$ systems:
1. Pick one variable (the one with coefficient $\pm 1$) to eliminate from **two different pairs** of equations.
2. Solve the resulting $2 \times 2$ system, then back-substitute.

---

## Worked Examples

### Example 1: Symmetric Pair Sums
> *Suppose $x + y = 12$, $y + z = 17$, and $x + z = 19$. Find the value of $z$.*

Add all three equations together:
$$(x + y) + (y + z) + (x + z) = 12 + 17 + 19$$
$$2(x + y + z) = 48 \implies x + y + z = 24$$
Subtract $x + y = 12$ from $x + y + z = 24$:
$$z = 24 - 12 = \mathbf{12}$$

---

### Example 2: Solving a $3 \times 3$ System by Elimination
> *Solve the system for $y$:*
> $$x + y + z = 10$$
> $$2x - y + z = 6$$
> $$x + 2y - z = 3$$

Eliminate $z$ from two pairs of equations:
- **Equation 1 $+$ Equation 3:** $(x + y + z) + (x + 2y - z) = 10 + 3 \implies 2x + 3y = 13$.
- **Equation 2 $-$ Equation 1:** $(2x - y + z) - (x + y + z) = 6 - 10 \implies x - 2y = -4$, so $x = 2y - 4$.

Substitute $x = 2y - 4$ into $2x + 3y = 13$:
$$2(2y - 4) + 3y = 13 \implies 7y - 8 = 13 \implies 7y = 21 \implies y = \mathbf{3}$$

---

### Example 3: Clever Linear Combination
> *If $3a + 5b + 7c = 34$ and $2a + 3b + 4c = 21$, what is the value of $a + b + c$?*

Notice that we only have two equations for three variables, so $a, b,$ and $c$ aren't uniquely determined—yet $a + b + c$ *is*! Compare the coefficients:
$$2(2a + 3b + 4c) - (3a + 5b + 7c) = (4a + 6b + 8c) - (3a + 5b + 7c) = a + b + c$$
Apply the same combination to the right-hand sides:
$$a + b + c = 2(21) - 34 = 42 - 34 = \mathbf{8}$$

---

## Quick Tips & Pitfalls
- **Don't solve for everything if you don't have to:** Always check whether adding, subtracting, or scaling the given equations gives the target expression in one step.
- **Eliminate the *same* variable twice:** In a $3 \times 3$ system, eliminating $z$ from Eqs. 1 & 2 and $x$ from Eqs. 2 & 3 leaves you with three variables still in play—always eliminate the same variable in both pairs.
- **Check your combination on all three variables:** In Example 3, verify that $2(2) - 3 = 1$, $2(3) - 5 = 1$, and $2(4) - 7 = 1$ all match before trusting the shortcut.

---

**Parent Topic:** [Systems of Linear Equations](/math_tree/lesson/alg_linear_systems)
