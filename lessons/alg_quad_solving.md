# Solving Quadratics, Vieta's Formulas & Discriminant

## Core Idea
A quadratic equation $ax^2 + bx + c = 0$ ($a \ne 0$) can be solved by factoring, completing the square, or the quadratic formula. Even better, **Vieta's Formulas** let you find the sum and product of the roots directly from the coefficients without ever solving for the roots themselves, while the **discriminant** tells you how many real solutions exist.

## Key Formulas

### 1. Solving $ax^2 + bx + c = 0$
- **Factoring:** Look for two numbers $p, q$ with $p + q = b$ and $pq = ac$ (when $a = 1$, just $p + q = b$ and $pq = c$).
- **Quadratic Formula:**
  $$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$$

### 2. The Discriminant ($\Delta = b^2 - 4ac$)
- $\Delta > 0$: **two distinct real roots**
- $\Delta = 0$: **exactly one real root** (a repeated/double root, meaning the quadratic is a constant times a perfect square)
- $\Delta < 0$: **no real roots** (two complex conjugate roots)

### 3. Vieta's Formulas
If $r_1$ and $r_2$ are the roots of $ax^2 + bx + c = 0$:
$$r_1 + r_2 = -\frac{b}{a}, \qquad r_1 r_2 = \frac{c}{a}$$
From these, you can compute symmetric expressions immediately:
- $r_1^2 + r_2^2 = (r_1 + r_2)^2 - 2r_1 r_2$
- $(r_1 - r_2)^2 = (r_1 + r_2)^2 - 4r_1 r_2$
- $\frac{1}{r_1} + \frac{1}{r_2} = \frac{r_1 + r_2}{r_1 r_2}$

---

## Worked Examples

### Example 1: Symmetric Expressions with Vieta's Formulas
> *If $r$ and $s$ are the roots of $2x^2 - 6x + 3 = 0$, what is $r^2 + s^2$?*

By Vieta's Formulas:
$$r + s = -\frac{-6}{2} = 3, \qquad rs = \frac{3}{2}$$
Now use the identity $r^2 + s^2 = (r + s)^2 - 2rs$:
$$r^2 + s^2 = 3^2 - 2\left(\frac{3}{2}\right) = 9 - 3 = \mathbf{6}$$

---

### Example 2: Double Root via the Discriminant
> *For what positive value of $k$ does the equation $x^2 + kx + 9 = 0$ have exactly one real solution?*

A quadratic has exactly one real solution when its discriminant equals $0$:
$$\Delta = k^2 - 4(1)(9) = k^2 - 36 = 0$$
Solving gives $k^2 = 36$, so $k = \pm 6$. Since $k$ must be positive, $k = \mathbf{6}$.

*(Notice that $x^2 + 6x + 9 = (x + 3)^2$, confirming the single root $x = -3$.)*

---

### Example 3: Completing the Square & Reciprocal Roots
> *The roots of $x^2 - 5x + k = 0$ satisfy $\frac{1}{r_1} + \frac{1}{r_2} = \frac{5}{2}$. What is $k$?*

By Vieta's Formulas, $r_1 + r_2 = 5$ and $r_1 r_2 = k$. Combine the fractions:
$$\frac{1}{r_1} + \frac{1}{r_2} = \frac{r_1 + r_2}{r_1 r_2} = \frac{5}{k}$$
Setting $\frac{5}{k} = \frac{5}{2}$ gives $k = \mathbf{2}$.

*(Quick check: for $x^2 - 5x + 2 = 0$, $\Delta = 25 - 8 = 17 > 0$, so the roots are real and nonzero.)*

---

### Example 4: Solving by Substitution
> *What is the sum of all real solutions to $x^4 - 13x^2 + 36 = 0$?*

Let $u = x^2$. The equation becomes:
$$u^2 - 13u + 36 = 0 \implies (u - 4)(u - 9) = 0$$
So $x^2 = 4$ or $x^2 = 9$, giving four real solutions: $x \in \{-3, -2, 2, 3\}$. Their sum is:
$$(-3) + (-2) + 2 + 3 = \mathbf{0}$$

---

## Quick Tips & Pitfalls
- **Watch the minus sign in Vieta's:** The sum of the roots is $-\frac{b}{a}$, **not** $\frac{b}{a}$. Remember to divide by $a$ when $a \ne 1$.
- **Move everything to one side first:** Always rewrite the equation in the standard form $ax^2 + bx + c = 0$ before reading $a, b, c$ for Vieta's Formulas or the discriminant.
- **Check if roots are real:** When a problem asks for the sum or product of *real* roots, verify that $\Delta \ge 0$ so you don't accidentally include non-real complex roots.

---

**Parent Topic:** [Quadratics & Parabolas](/math_tree/lesson/alg_quadratics)
