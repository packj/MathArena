# Quadratics & Parabolas

## Big Picture
Once a variable gets squared, algebra enters a whole new world. Unlike linear equations—which have one straight-line graph and at most one solution—**quadratics** ($ax^2 + bx + c = 0$, with $a \ne 0$) bend into symmetric U-shaped curves called **parabolas**. They can cross the $x$-axis twice, once, or not at all, and they always have a highest or lowest point. Quadratics show up constantly in contest problems about areas, projectile motion, number pairs, and optimization.

## Core Ideas & Toolkit
- **Three Ways to Solve:**
  1. **Factoring** when the roots are nice rational numbers.
  2. **Completing the square** to rewrite $x^2 + bx$ as $\left(x + \frac{b}{2}\right)^2 - \left(\frac{b}{2}\right)^2$.
  3. **The Quadratic Formula**, which works every single time:
$$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}.$$
- **The Discriminant ($\Delta = b^2 - 4ac$):** Tells you how many real solutions exist without solving: two if $\Delta > 0$, one repeated root if $\Delta = 0$, and none if $\Delta < 0$.
- **Vieta's Formulas:** If $r$ and $s$ are the roots of $ax^2 + bx + c = 0$, you don't even need to find $r$ and $s$ to know their sum and product:
$$r + s = -\frac{b}{a}, \qquad rs = \frac{c}{a}.$$
- **Vertex & Symmetry:** A parabola $y = a(x - h)^2 + k$ has its vertex (minimum or maximum) at $(h, k)$, with $h = -\frac{b}{2a}$ right halfway between the roots!

## How It Connects
Suppose you want the largest possible area of a rectangle with perimeter $20$. Letting the sides be $x$ and $10 - x$ gives area $A(x) = x(10 - x) = -x^2 + 10x$. Using the parabola's axis of symmetry—halfway between the roots $0$ and $10$—you immediately see the maximum happens at $x = 5$, giving area $25$. Algebraic roots and geometric parabolas are two sides of the same coin.

---

## Outline & Navigation
- [Solving Quadratics, Vieta's Formulas & Discriminant](/math_tree/lesson/alg_quad_solving) — Master factoring, completing the square, the quadratic formula, discriminant tests, and Vieta's root shortcuts.
- [Parabolas, Vertex Form & Quadratic Optimization](/math_tree/lesson/alg_parabolas) — Use vertex form, symmetry, and completing the square to graph parabolas and solve min/max problems.

**Parent Topic:** [Algebra](/math_tree/lesson/algebra)
