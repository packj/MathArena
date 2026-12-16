# Coordinate Lines, Slope & Intercepts

## Core Idea
Every non-vertical line in the coordinate plane is completely determined by its **slope** (steepness) and one **point** (often an intercept). Converting between standard form, point-slope form, and slope-intercept form lets you read off intercepts, test for parallel or perpendicular lines, and find intersections cleanly.

## Key Formulas

### 1. Slope & Forms of a Line
- **Slope** through $(x_1, y_1)$ and $(x_2, y_2)$ ($x_1 \ne x_2$):
  $$m = \frac{y_2 - y_1}{x_2 - x_1}$$
- **Slope-intercept form:** $y = mx + b$, where $m$ is the slope and $(0, b)$ is the $y$-intercept.
- **Point-slope form:** $y - y_1 = m(x - x_1)$.
- **Intercepts:** Set $x = 0$ to find the **$y$-intercept**; set $y = 0$ to find the **$x$-intercept**.

### 2. Parallel & Perpendicular Lines
For non-vertical lines with slopes $m_1$ and $m_2$:
- **Parallel:** $m_1 = m_2$ (same slope, different $y$-intercepts).
- **Perpendicular:** $m_1 m_2 = -1$, so $m_2 = -\dfrac{1}{m_1}$ *(negative reciprocal)*.

### 3. Intersection of Two Lines
The intersection point $(x, y)$ satisfies both line equations simultaneously—solve the $2 \times 2$ linear system by substitution or elimination.

---

## Worked Examples

### Example 1: Line Through Two Points and Its $x$-Intercept
> *Find the $x$-intercept of the line passing through $(-2, 9)$ and $(4, -3)$.*

Compute the slope:
$$m = \frac{-3 - 9}{4 - (-2)} = \frac{-12}{6} = -2$$
Use point-slope form with $(4, -3)$:
$$y - (-3) = -2(x - 4) \implies y + 3 = -2x + 8 \implies y = -2x + 5$$
To find the $x$-intercept, set $y = 0$:
$$0 = -2x + 5 \implies x = \frac{5}{2}$$
The $x$-intercept is $\mathbf{\left(\frac{5}{2}, 0\right)}$.

---

### Example 2: Perpendicular Line
> *Line $\ell$ is perpendicular to $3x - 2y = 8$ and passes through $(6, 1)$. What is the equation of $\ell$ in slope-intercept form?*

First, rewrite $3x - 2y = 8$ in slope-intercept form to read its slope:
$$2y = 3x - 8 \implies y = \frac{3}{2}x - 4$$
The given line has slope $m_1 = \frac{3}{2}$, so the perpendicular slope is the negative reciprocal:
$$m_2 = -\frac{2}{3}$$
Use point-slope form through $(6, 1)$:
$$y - 1 = -\frac{2}{3}(x - 6) \implies y - 1 = -\frac{2}{3}x + 4 \implies \mathbf{y = -\frac{2}{3}x + 5}$$

---

### Example 3: Intersection of Two Lines
> *Find the coordinates of the intersection of the lines $y = 2x - 5$ and $x + 3y = 13$.*

Substitute $y = 2x - 5$ into $x + 3y = 13$:
$$x + 3(2x - 5) = 13$$
$$x + 6x - 15 = 13 \implies 7x = 28 \implies x = 4$$
Substitute $x = 4$ back into $y = 2x - 5$:
$$y = 2(4) - 5 = 3$$
The lines intersect at $\mathbf{(4, 3)}$.

---

## Quick Tips & Pitfalls
- **Subtract in the same order for slope:** Always pair $(y_2 - y_1)$ with $(x_2 - x_1)$—reversing only the top or only the bottom flips the sign of $m$.
- **Don't forget the negative sign for perpendicular slopes:** Perpendicular to $\frac{3}{2}$ is $-\frac{2}{3}$, not $\frac{2}{3}$.
- **Horizontal vs. vertical lines:** A horizontal line is $y = c$ (slope $0$); a vertical line is $x = c$ (undefined slope), and they are perpendicular to each other.

---

**Parent Topic:** [Functions, Lines & Logs](/math_tree/lesson/alg_functions_logs)
