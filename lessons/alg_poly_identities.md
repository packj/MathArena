# Polynomial Identities, Factoring & Rational Expressions

## Core Idea
Algebraic identities turn messy expansions, large arithmetic calculations, and rational expressions into quick cancellations. Recognizing patterns like **difference of squares**, **sum/difference of cubes**, and **squares of sums** lets you factor and simplify in seconds.

## Key Formulas

### 1. Essential Polynomial Identities
- **Square of a sum/difference:**
  $$(a \pm b)^2 = a^2 \pm 2ab + b^2$$
- **Difference of squares:**
  $$a^2 - b^2 = (a - b)(a + b)$$
- **Sum and difference of cubes:**
  $$a^3 + b^3 = (a + b)(a^2 - ab + b^2)$$
  $$a^3 - b^3 = (a - b)(a^2 + ab + b^2)$$
- **Sophie Germain Identity:**
  $$a^4 + 4b^4 = (a^2 - 2ab + 2b^2)(a^2 + 2ab + 2b^2)$$

### 2. Symmetric Sums
From $a + b$ and $ab$, you can find higher powers:
- $a^2 + b^2 = (a + b)^2 - 2ab$
- $a^3 + b^3 = (a + b)^3 - 3ab(a + b)$

### 3. Rational Expressions
Always **factor** numerators and denominators completely before canceling common factors, and check that any solution does not make a denominator equal to $0$ (extraneous roots).

---

## Worked Examples

### Example 1: Difference of Squares in Arithmetic
> *Evaluate $2026^2 - 2024^2$.*

Apply $a^2 - b^2 = (a - b)(a + b)$:
$$2026^2 - 2024^2 = (2026 - 2024)(2026 + 2024) = 2 \times 4050 = \mathbf{8100}$$

---

### Example 2: Symmetric Sum of Cubes
> *If $x + \frac{1}{x} = 4$, what is $x^3 + \frac{1}{x^3}$?*

Set $a = x$ and $b = \frac{1}{x}$, so $ab = 1$. Using $a^3 + b^3 = (a + b)^3 - 3ab(a + b)$:
$$x^3 + \frac{1}{x^3} = 4^3 - 3(1)(4) = 64 - 12 = \mathbf{52}$$

---

### Example 3: Simplifying a Rational Expression
> *For $x \ne \pm 3$, simplify $\dfrac{x^2 - 9}{x^2 + 6x + 9} \div \dfrac{x - 3}{x + 3}$.*

Factor both polynomials and multiply by the reciprocal:
$$\frac{(x - 3)(x + 3)}{(x + 3)^2} \cdot \frac{x + 3}{x - 3}$$
Cancel $(x - 3)$ and both $(x + 3)$ factors:
$$= \mathbf{1}$$

---

### Example 4: Factoring by Grouping
> *Factor $x^3 - 3x^2 - 4x + 12$ completely.*

Group the first two terms and the last two terms:
$$x^2(x - 3) - 4(x - 3) = (x^2 - 4)(x - 3) = \mathbf{(x - 2)(x + 2)(x - 3)}$$

---

## Quick Tips & Pitfalls
- **Never distribute $(a + b)^2$ as $a^2 + b^2$:** Always include the middle term $2ab$.
- **Cancel factors, not terms:** You can cancel $(x + 3)$ in $\frac{(x+3)(x-1)}{x+3}$, but you **cannot** cancel $x$ in $\frac{x + 3}{x + 5}$.
- **Check for extraneous solutions:** After solving a rational equation by clearing denominators, plug your answers back into the original denominators to ensure none equal $0$.

---

**Parent Topic:** [Polynomials, Exponents & Radicals](/math_tree/lesson/alg_poly_exp_rad)
