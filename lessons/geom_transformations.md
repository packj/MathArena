# Reflections, Rotations & Translations

## Core Idea
Rigid motions—**translations**, **reflections**, and **rotations**—preserve distances and angles, while **dilations** scale lengths by a factor $k$. On the coordinate plane, each transformation follows a crisp $(x, y)$ rule, and reflections unlock shortest-path problems by straightening bent paths.

## Key Formulas

### 1. Translations & Reflections
- **Translation** by $(a, b)$: $(x, y) \mapsto (x + a, y + b)$
- **Reflection across $x$-axis:** $(x, y) \mapsto (x, -y)$
- **Reflection across $y$-axis:** $(x, y) \mapsto (-x, y)$
- **Reflection across $y = x$:** $(x, y) \mapsto (y, x)$
- **Reflection across $y = -x$:** $(x, y) \mapsto (-y, -x)$

### 2. Rotations (About the Origin) & Dilations
- **$90^\circ$ counterclockwise** (or $270^\circ$ clockwise): $(x, y) \mapsto (-y, x)$
- **$180^\circ$:** $(x, y) \mapsto (-x, -y)$
- **$90^\circ$ clockwise** (or $270^\circ$ counterclockwise): $(x, y) \mapsto (y, -x)$
- **Dilation** centered at the origin by factor $k$: $(x, y) \mapsto (kx, ky)$

### 3. Shortest-Path Reflection Principle
To minimize $AP + PB$ where $P$ lies on a line $\ell$ and $A, B$ are on the same side of $\ell$:
1. Reflect $A$ across $\ell$ to $A'$.
2. Since $AP = A'P$, the shortest path is the straight segment $A'B$.

---

## Worked Examples

### Example 1: Chaining Coordinate Transformations
> *Point $P(3, -5)$ is reflected across the line $y = x$, and the resulting point is then rotated $90^\circ$ counterclockwise about the origin. What are the final coordinates?*

First reflect $(3, -5)$ across $y = x$ by swapping $x$ and $y$:
$$(3, -5) \mapsto (-5, 3)$$
Next rotate $(-5, 3)$ by $90^\circ$ counterclockwise about the origin using $(x, y) \mapsto (-y, x)$:
$$(-5, 3) \mapsto \mathbf{(-3, -5)}$$

---

### Example 2: Shortest-Path Reflection
> *A hiker starts at $A(1, 3)$, walks to a point $P$ on the $x$-axis to collect water, and then walks to $B(7, 5)$. What is the minimum possible total distance $AP + PB$?*

Reflect $A(1, 3)$ across the $x$-axis to $A'(1, -3)$. For any point $P$ on the $x$-axis, $AP = A'P$, so:
$$AP + PB = A'P + PB$$
By the triangle inequality, $A'P + PB$ is minimized when $P$ lies on the straight segment $A'B$:
$$A'B = \sqrt{(7 - 1)^2 + (5 - (-3))^2} = \sqrt{6^2 + 8^2} = \sqrt{100} = \mathbf{10}$$

---

### Example 3: Symmetry of Regular Polygons
> *A regular $n$-gon has $12$ lines of symmetry. What is the smallest positive angle (in degrees) through which it can be rotated about its center to map onto itself?*

A regular $n$-gon has exactly $n$ lines of symmetry, so $n = 12$. Rotating it by $\frac{1}{12}$ of a full turn maps each vertex to the next vertex:
$$\theta = \frac{360^\circ}{12} = \mathbf{30^\circ}$$

---

## Quick Tips & Pitfalls
- **Test with $(1, 0)$:** If you ever forget a rotation rule, test where $(1, 0)$ goes: a $90^\circ$ CCW rotation sends $(1, 0) \to (0, 1)$, matching $(x, y) \mapsto (-y, x)$.
- **Order of transformations matters:** Reflecting across $y = x$ and then rotating $90^\circ$ CCW does **not** give the same result as rotating first and reflecting second.
- **Reflection across $x = c$ or $y = c$:** To reflect $(x, y)$ across $x = c$, the new $x$-coordinate is $2c - x$ (same $y$).

---

**Parent Topic:** [Coordinate Geometry & Transformations](/math_tree/lesson/geom_coord_transform)
