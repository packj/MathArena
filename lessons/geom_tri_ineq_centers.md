# Triangle Inequality & Angle Bisectors, Medians, and Centers

## Core Idea
The sides and angles of any triangle are tightly constrained: the **triangle inequality** decides which side lengths can form a triangle, while special segments—**angle bisectors**, **medians**, **altitudes**, and **perpendicular bisectors**—meet at the four classic triangle centers with predictable length ratios.

## Key Formulas

### 1. Triangle Inequality & Side-Angle Order
- **Triangle Inequality:** For any triangle with side lengths $a, b, c$:
  $$|a - b| < c < a + b$$
  Equivalently, the sum of the two shorter sides must be strictly greater than the longest side.
- **Side-Angle Order:** In any triangle, the longest side is opposite the largest angle, and the shortest side is opposite the smallest angle.

### 2. Isosceles, Equilateral & Angle Bisector Theorem
- **Isosceles triangle:** Equal sides lie opposite equal base angles; the altitude to the base is also the median and angle bisector.
- **Equilateral triangle:** All sides equal $s$, all angles are $60^\circ$, and altitude $h = \frac{\sqrt{3}}{2}s$.
- **Angle Bisector Theorem:** If the angle bisector of $\angle A$ in $\triangle ABC$ meets $BC$ at $D$, then:
  $$\frac{BD}{DC} = \frac{AB}{AC}$$

### 3. The Four Triangle Centers
- **Centroid ($G$):** Intersection of the three **medians** (always inside). Splits each median in a $2:1$ ratio from vertex to midpoint: $AG = 2 \cdot GD$.
- **Incenter ($I$):** Intersection of the three **angle bisectors** (always inside). Equidistant from all three sides; this distance is the **inradius** $r$.
- **Circumcenter ($O$):** Intersection of the three **perpendicular bisectors**. Equidistant from all three vertices; this distance is the **circumradius** $R$.
- **Orthocenter ($H$):** Intersection of the three **altitudes**.

---

## Worked Examples

### Example 1: Counting Valid Integer Triangles
> *Two sides of a triangle have lengths $7$ and $12$. How many possible integer lengths can the third side have?*

Let $c$ be the length of the third side. By the triangle inequality:
$$12 - 7 < c < 12 + 7 \implies 5 < c < 19$$
Since $c$ must be an integer, $c$ can be any integer from $6$ to $18$ inclusive. The number of valid lengths is:
$$18 - 6 + 1 = \mathbf{13}$$

---

### Example 2: Angle Bisector Theorem
> *In $\triangle ABC$, $AB = 10$, $AC = 15$, and $BC = 20$. The angle bisector of $\angle A$ meets side $BC$ at $D$. Find $BD$.*

By the Angle Bisector Theorem:
$$\frac{BD}{DC} = \frac{AB}{AC} = \frac{10}{15} = \frac{2}{3}$$
So $BC$ is split into $2 + 3 = 5$ equal parts, with $BD$ taking $2$ parts:
$$BD = \frac{2}{5} \times 20 = \mathbf{8}$$

---

### Example 3: Centroid $2:1$ Median Ratio
> *In $\triangle ABC$, medians $AD$ and $BE$ intersect at centroid $G$. If $AG = 10$ and $GE = 4$, find $AD + BE$.*

The centroid divides every median in a $2:1$ ratio from the vertex to the midpoint:
- Since $AG = 10$, the shorter piece is $GD = \frac{10}{2} = 5$, so $AD = 10 + 5 = 15$.
- Since $GE = 4$, the longer piece is $BG = 2 \times 4 = 8$, so $BE = 8 + 4 = 12$.

Adding the two median lengths gives:
$$AD + BE = 15 + 12 = \mathbf{27}$$

---

## Quick Tips & Pitfalls
- **Strict inequality:** A triangle with sides $3, 4, 7$ is *degenerate* (a flat line segment), not a valid triangle. Always use $<$ rather than $\le$.
- **Which side gets which ratio?** In the Angle Bisector Theorem, match each segment of $BC$ to the *adjacent* side: $BD$ pairs with $AB$, and $DC$ pairs with $AC$.
- **Right triangles and centers:** In a right triangle, the **circumcenter** is the midpoint of the hypotenuse ($R = \frac{c}{2}$) and the **orthocenter** is the right-angle vertex.

---

**Parent Topic:** [General Triangles](/math_tree/lesson/geom_tri_general)
