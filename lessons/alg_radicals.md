# Radical Simplification & Radical Equations

## Core Idea
Radicals obey the same algebraic rules as exponents, so you can pull out perfect-power factors, combine "like" radicals, and clear roots from denominators by multiplying by a **conjugate**. When solving equations with square roots, squaring both sides can create **extraneous solutions**, so you must always plug your answers back into the original equation.

## Key Formulas

### 1. Simplifying & Rationalizing
- **Product/Quotient rules** ($a, b \ge 0$): $\sqrt{ab} = \sqrt{a}\sqrt{b}$ and $\sqrt{\frac{a}{b}} = \frac{\sqrt{a}}{\sqrt{b}}$ ($b > 0$).
- **Rationalizing a monomial denominator:** Multiply top and bottom by $\sqrt{b}$: $\frac{1}{\sqrt{b}} = \frac{\sqrt{b}}{b}$.
- **Rationalizing a binomial denominator:** Multiply top and bottom by the **conjugate** $a \mp \sqrt{b}$:
  $$\frac{1}{a + \sqrt{b}} = \frac{a - \sqrt{b}}{a^2 - b}$$

### 2. Nested Radicals
To simplify $\sqrt{A \pm 2\sqrt{B}}$, find two numbers $m, n > 0$ with $m + n = A$ and $mn = B$. Then:
$$\sqrt{A \pm 2\sqrt{B}} = \sqrt{(\sqrt{m} \pm \sqrt{n})^2} = \sqrt{m} \pm \sqrt{n} \quad (m > n)$$

### 3. Solving Radical Equations
1. **Isolate** the radical on one side of the equation.
2. **Square** both sides (or cube for cube roots) and solve the resulting equation.
3. **Check every candidate** in the *original* equation to reject extraneous roots (since $\sqrt{\text{anything}} \ge 0$).

---

## Worked Examples

### Example 1: Simplifying and Combining Radicals
> *Simplify: $\sqrt{75} - \sqrt{12} + \dfrac{6}{\sqrt{3}}$.*

Factor out perfect squares and rationalize the denominator:
- $\sqrt{75} = \sqrt{25 \cdot 3} = 5\sqrt{3}$
- $\sqrt{12} = \sqrt{4 \cdot 3} = 2\sqrt{3}$
- $\dfrac{6}{\sqrt{3}} = \dfrac{6\sqrt{3}}{3} = 2\sqrt{3}$

Combine the like radicals:
$$5\sqrt{3} - 2\sqrt{3} + 2\sqrt{3} = \mathbf{5\sqrt{3}}$$

---

### Example 2: Denesting a Nested Radical
> *Express $\sqrt{11 + 6\sqrt{2}}$ in the form $a + b\sqrt{2}$, where $a$ and $b$ are positive integers.*

First rewrite $6\sqrt{2}$ as $2\sqrt{9 \cdot 2} = 2\sqrt{18}$, so the expression becomes:
$$\sqrt{11 + 2\sqrt{18}}$$
Find two positive numbers whose sum is $11$ and whose product is $18$: they are $9$ and $2$. Thus:
$$\sqrt{11 + 2\sqrt{18}} = \sqrt{(\sqrt{9} + \sqrt{2})^2} = \sqrt{9} + \sqrt{2} = \mathbf{3 + \sqrt{2}}$$
*(Check: $(3 + \sqrt{2})^2 = 9 + 6\sqrt{2} + 2 = 11 + 6\sqrt{2}$.)*

---

### Example 3: Radical Equation with an Extraneous Root
> *Solve for $x$: $\sqrt{2x + 7} = x - 4$.*

The radical is already isolated. Square both sides:
$$2x + 7 = (x - 4)^2 = x^2 - 8x + 16$$
Rearrange into a quadratic:
$$x^2 - 10x + 9 = 0 \implies (x - 1)(x - 9) = 0$$
Check both candidates in the original equation $\sqrt{2x + 7} = x - 4$:
- $x = 1$: $\sqrt{2(1) + 7} = 3$, but $1 - 4 = -3 \ne 3$ *(extraneous!)*.
- $x = 9$: $\sqrt{2(9) + 7} = 5$, and $9 - 4 = 5$ *(valid)*.

Thus the only solution is $x = \mathbf{9}$.

---

## Quick Tips & Pitfalls
- **$\sqrt{x^2} = |x|$, not $x$:** When taking the square root of a square, keep the result non-negative (e.g., $\sqrt{(-3)^2} = 3$).
- **Never distribute a radical over addition:** $\sqrt{a + b} \ne \sqrt{a} + \sqrt{b}$; for example, $\sqrt{9 + 16} = 5 \ne 3 + 4$.
- **Always check after squaring:** Squaring both sides turns $A = -B$ into $A^2 = B^2$, which is why extraneous solutions appear.

---

**Parent Topic:** [Polynomials, Exponents & Radicals](/math_tree/lesson/alg_poly_exp_rad)
