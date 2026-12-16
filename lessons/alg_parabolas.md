# Parabolas, Vertex Form & Quadratic Optimization

## Core Idea
Every quadratic function $f(x) = ax^2 + bx + c$ ($a \ne 0$) graphs as a parabola whose highest or lowest point is its **vertex**. By rewriting the quadratic in **vertex form** (or using the axis-of-symmetry formula), you can read off the minimum or maximum value immediately without calculus.

## Key Formulas

### 1. Standard Form vs. Vertex Form
- **Standard form:** $y = ax^2 + bx + c$
  - Opens **upward** (has a **minimum**) if $a > 0$.
  - Opens **downward** (has a **maximum**) if $a < 0$.
- **Vertex form:** $y = a(x - h)^2 + k$, where **$(h, k)$ is the vertex** and **$x = h$ is the axis of symmetry**.

### 2. Finding the Vertex Quickly
- **Formula:** $h = -\dfrac{b}{2a}$ and $k = f(h)$.
- **By symmetry (from roots):** If $r_1$ and $r_2$ are the $x$-intercepts, then $h = \dfrac{r_1 + r_2}{2}$.
- **Completing the square:** Factor $a$ out of the $x^2$ and $x$ terms, then add and subtract $\left(\frac{\text{coeff of } x}{2}\right)^2$ inside the parentheses.

### 3. Quadratic Optimization
To maximize or minimize a quadratic quantity $f(x)$:
1. Express the target quantity in terms of a single variable $x$.
2. Find the vertex $(h, k)$: the optimal value is $k$, achieved at $x = h$.

---

## Worked Examples

### Example 1: Completing the Square to Vertex Form
> *Find the vertex of the parabola $y = 2x^2 - 12x + 23$.*

Factor $2$ out of the $x$-terms:
$$y = 2(x^2 - 6x) + 23$$
Complete the square inside the parentheses using $(-6/2)^2 = 9$:
$$y = 2(x^2 - 6x + 9 - 9) + 23 = 2(x - 3)^2 - 18 + 23 = 2(x - 3)^2 + 5$$
Comparing with $a(x - h)^2 + k$, the vertex is $\mathbf{(3, 5)}$.

---

### Example 2: Area Optimization Word Problem
> *A farmer has $80$ meters of fencing to enclose a rectangular pen along a straight barn wall (so only three sides need fencing). What is the maximum possible area of the pen, in square meters?*

Let $x$ be the length of each side perpendicular to the barn wall. Then the side parallel to the wall has length $80 - 2x$, and the area is:
$$A(x) = x(80 - 2x) = -2x^2 + 80x$$
The roots of $A(x) = 0$ are $x = 0$ and $x = 40$, so by symmetry the vertex occurs halfway between them at:
$$x = \frac{0 + 40}{2} = 20$$
Substitute $x = 20$ to get the maximum area:
$$A(20) = 20(80 - 40) = 20 \times 40 = \mathbf{800}$$

---

### Example 3: Finding a Parabola from Its Vertex and a Point
> *A parabola has vertex $(2, -3)$ and passes through $(5, 15)$. What is its $y$-intercept?*

Start with vertex form using $(h, k) = (2, -3)$:
$$y = a(x - 2)^2 - 3$$
Plug in the point $(5, 15)$ to solve for $a$:
$$15 = a(5 - 2)^2 - 3 \implies 18 = 9a \implies a = 2$$
So the equation is $y = 2(x - 2)^2 - 3$. Set $x = 0$ to find the $y$-intercept:
$$y = 2(0 - 2)^2 - 3 = 8 - 3 = 5$$
The $y$-intercept is $\mathbf{(0, 5)}$.

---

## Quick Tips & Pitfalls
- **Watch the sign of $h$:** In $y = 2(x - 3)^2 + 5$, the vertex is $(3, 5)$, not $(-3, 5)$; in $y = 2(x + 3)^2 + 5$, the vertex is $(-3, 5)$.
- **Multiply by $a$ when completing the square:** When pulling $-9$ out of $2(x^2 - 6x + 9 - 9)$, remember to multiply by $2$ to get $-18$, not $-9$.
- **Distinguish "where" from "what":** Check whether a problem asks for the $x$-value where the max/min occurs ($h$) or the max/min value itself ($k$).

---

**Parent Topic:** [Quadratics & Parabolas](/math_tree/lesson/alg_quadratics)
