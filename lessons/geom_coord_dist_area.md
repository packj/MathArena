# Distance, Midpoint & Coordinate Polygons (Shoelace)

## Core Idea
Placing geometric figures on the coordinate plane turns lengths, midpoints, perpendicularity, and even polygon areas into pure arithmetic—most famously through the **Shoelace Formula**, which finds the area of *any* polygon directly from its vertex coordinates.

## Key Formulas

### 1. Distance & Midpoint
For two points $A(x_1, y_1)$ and $B(x_2, y_2)$:
- **Distance:** $AB = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$
- **Midpoint:** $M = \left(\frac{x_1 + x_2}{2},\ \frac{y_1 + y_2}{2}\right)$
- **Lattice points strictly between** $A$ and $B$ (when $x_1, y_1, x_2, y_2$ are integers):
  $$\gcd(|x_2 - x_1|,\, |y_2 - y_1|) - 1$$

### 2. Slope, Parallel & Perpendicular Lines
- **Slope:** $m = \frac{y_2 - y_1}{x_2 - x_1}$
- **Parallel lines:** $m_1 = m_2$
- **Perpendicular lines:** $m_1 \cdot m_2 = -1$ *(negative reciprocals)*

### 3. Shoelace Formula
For a polygon with vertices $(x_1, y_1), (x_2, y_2), \dots, (x_n, y_n)$ listed in clockwise or counterclockwise order (repeating $(x_1, y_1)$ at the end):
$$A = \frac{1}{2}\left|\sum_{i=1}^{n} (x_i y_{i+1} - y_i x_{i+1})\right|$$

---

## Worked Examples

### Example 1: Working Backwards from a Midpoint
> *The midpoint of segment $AB$ is $M(3, -1)$, and $A$ is at $(-1, 5)$. Find the length of $AB$.*

First find $B(x, y)$ using the midpoint formula:
$$\frac{-1 + x}{2} = 3 \implies x = 7, \qquad \frac{5 + y}{2} = -1 \implies y = -7$$
Now compute the distance from $A(-1, 5)$ to $B(7, -7)$:
$$AB = \sqrt{(7 - (-1))^2 + (-7 - 5)^2} = \sqrt{8^2 + (-12)^2} = \sqrt{64 + 144} = \sqrt{208} = \mathbf{4\sqrt{13}}$$

---

### Example 2: Area via the Shoelace Formula
> *Find the area of the quadrilateral with vertices $(0, 1)$, $(4, 0)$, $(5, 4)$, and $(1, 3)$ in counterclockwise order.*

List the vertices in order, repeating $(0, 1)$ at the end:
$$(0, 1) \to (4, 0) \to (5, 4) \to (1, 3) \to (0, 1)$$
Compute the two diagonal-product sums:
- $\sum x_i y_{i+1} = 0(0) + 4(4) + 5(3) + 1(1) = 0 + 16 + 15 + 1 = 32$
- $\sum y_i x_{i+1} = 1(4) + 0(5) + 4(1) + 3(0) = 4 + 0 + 4 + 0 = 8$

Take half the absolute difference:
$$A = \frac{1}{2}|32 - 8| = \frac{24}{2} = \mathbf{12}$$

---

### Example 3: Lattice Points on a Segment
> *How many integer lattice points lie strictly between $A(1, 2)$ and $B(13, 10)$ on segment $AB$?*

Find the horizontal and vertical spans:
$$\Delta x = |13 - 1| = 12, \qquad \Delta y = |10 - 2| = 8$$
Since $\gcd(12, 8) = 4$, the segment splits into $4$ equal steps of $(3, 2)$, giving:
$$4 - 1 = \mathbf{3}$$
strictly interior lattice points—namely $(4, 4)$, $(7, 6)$, and $(10, 8)$.

---

## Quick Tips & Pitfalls
- **Order matters in Shoelace:** Always list polygon vertices consecutively around the perimeter (clockwise or counterclockwise); scrambling the order gives the wrong area.
- **Don't forget the $\frac{1}{2}$:** In the Shoelace formula, students often compute $|S_1 - S_2|$ and forget to divide by $2$.
- **Use a bounding box as a backup:** If a coordinate polygon has only $3$ or $4$ vertices, enclosing it in an axis-aligned rectangle and subtracting right triangles is a great way to double-check your Shoelace answer.

---

**Parent Topic:** [Coordinate Geometry & Transformations](/math_tree/lesson/geom_coord_transform)
