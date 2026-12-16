# Direct & Inverse Proportions

## Core Idea
Two quantities are **directly proportional** when their ratio is constant, and **inversely proportional** when their product is constant. Identifying which invariant holds—or combining multiple dependencies into joint variation—lets you scale from one known state to another cleanly.

## Key Formulas

### 1. Direct Variation ($y \propto x$)
When $y$ varies directly with $x$, there is a constant $k \ne 0$ such that:
$$y = kx \quad \Longleftrightarrow \quad \frac{y_1}{x_1} = \frac{y_2}{x_2}$$
More generally, if $y \propto x^n$, then $y = kx^n$.

### 2. Inverse Variation ($y \propto \frac{1}{x}$)
When $y$ varies inversely with $x$, their product is constant:
$$y = \frac{k}{x} \quad \Longleftrightarrow \quad x_1 y_1 = x_2 y_2$$
Doubling $x$ halves $y$; tripling $x$ divides $y$ by $3$.

### 3. Joint & Combined Variation
If $z$ varies directly with $x$ and inversely with $y$, write:
$$z = \frac{kx}{y} \quad \Longleftrightarrow \quad \frac{z_1 y_1}{x_1} = \frac{z_2 y_2}{x_2}$$

---

## Worked Examples

### Example 1: Direct Variation with a Power
> *If $y$ is directly proportional to $x^2$, and $y = 20$ when $x = 2$, what is $y$ when $x = 5$?*

Use $y = kx^2$ and plug in $(x, y) = (2, 20)$:
$$20 = k(2^2) = 4k \implies k = 5$$
Now substitute $x = 5$:
$$y = 5(5^2) = 5 \times 25 = \mathbf{125}$$

---

### Example 2: Inverse Variation (Work Crew)
> *It takes $6$ painters $10$ hours to paint a fence. Working at the same constant rate, how many hours would it take $15$ painters to paint the same fence?*

More painters means less time, with the total painter-hours held constant ($p_1 t_1 = p_2 t_2$):
$$6 \times 10 = 15 \times t \implies 60 = 15t \implies t = \mathbf{4\text{ hours}}$$

---

### Example 3: Combined Variation
> *A variable $z$ varies directly with $x$ and inversely with $y$. If $z = 12$ when $x = 4$ and $y = 3$, find $z$ when $x = 10$ and $y = 5$.*

Write $z = \frac{kx}{y}$ and solve for $k$:
$$12 = \frac{k \cdot 4}{3} \implies 36 = 4k \implies k = 9$$
Substitute $x = 10$ and $y = 5$:
$$z = \frac{9 \cdot 10}{5} = \mathbf{18}$$

---

## Quick Tips & Pitfalls
- **Check the direction first:** Ask yourself, "If $x$ doubles, does $y$ double (direct) or halve (inverse)?" before writing any equation.
- **Scale factors save time:** If $y \propto x^2$ and $x$ is multiplied by $\frac{5}{2}$, then $y$ is multiplied by $\left(\frac{5}{2}\right)^2 = \frac{25}{4}$, giving $20 \times \frac{25}{4} = 125$ without even finding $k$.
- **Don't forget powers or roots:** "Directly proportional to $x^2$" is *not* the same as "directly proportional to $x$."

---

**Parent Topic:** [Ratios, Proportions & Mixtures](/math_tree/lesson/arith_ratios_proportions)
