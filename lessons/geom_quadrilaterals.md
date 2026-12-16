# Quadrilaterals (Trapezoids, Rhombi, Parallelograms)

## Core Idea
Special quadrilaterals are defined by parallel sides, equal sides, or perpendicular diagonals. Breaking them into right triangles along altitudes or diagonals turns every area and side-length question into basic triangle geometry.

## Key Formulas

### 1. Parallelograms & Rectangles
- **Parallelogram:** Opposite sides are parallel and equal, opposite angles are equal, and **diagonals bisect each other**.
  $$A = bh$$
  *(where $h$ is the perpendicular height to base $b$, not the slanted side).*

### 2. Rhombi & Kites
- Both have **perpendicular diagonals** ($d_1 \perp d_2$), so their area is half the product of the diagonals:
  $$A = \frac{1}{2} d_1 d_2$$
- **Rhombus:** All four sides are equal ($s$), and the diagonals bisect each other at right angles, forming four congruent right triangles with legs $\frac{d_1}{2}$ and $\frac{d_2}{2}$:
  $$\left(\frac{d_1}{2}\right)^2 + \left(\frac{d_2}{2}\right)^2 = s^2$$

### 3. Trapezoids
- **Trapezoid** with parallel bases $b_1, b_2$ and perpendicular height $h$:
  $$A = \frac{b_1 + b_2}{2} \cdot h = m \cdot h$$
  where $m = \frac{b_1 + b_2}{2}$ is the **midsegment** (joining the midpoints of the two non-parallel legs).
- **Isosceles trapezoid:** Equal legs and equal base angles; dropping altitudes from the shorter base cuts off two congruent right triangles of horizontal leg $\frac{b_2 - b_1}{2}$.

---

## Worked Examples

### Example 1: Rhombus Area from Perimeter and Diagonal
> *A rhombus has perimeter $52$ and one diagonal of length $10$. Find its area.*

Each of the four equal sides has length $s = \frac{52}{4} = 13$. The diagonals bisect each other at right angles, so one half-diagonal is $\frac{10}{2} = 5$. Let the other half-diagonal be $x$:
$$x^2 + 5^2 = 13^2 \implies x^2 = 169 - 25 = 144 \implies x = 12$$
Thus the second diagonal has length $d_2 = 2(12) = 24$, and the area is:
$$A = \frac{1}{2} d_1 d_2 = \frac{1}{2}(10)(24) = \mathbf{120}$$

---

### Example 2: Isosceles Trapezoid Area
> *An isosceles trapezoid has parallel bases of length $8$ and $18$, and legs of length $13$. Find its area.*

Drop perpendicular altitudes from both ends of the top base ($8$) to the bottom base ($18$). By symmetry, each outer horizontal piece has length:
$$\frac{18 - 8}{2} = 5$$
In each right triangle, the hypotenuse is $13$ and the horizontal leg is $5$, so the height is:
$$h = \sqrt{13^2 - 5^2} = \sqrt{144} = 12$$
Now apply the trapezoid area formula:
$$A = \frac{8 + 18}{2} \times 12 = 13 \times 12 = \mathbf{156}$$

---

### Example 3: Parallelogram Altitudes
> *A parallelogram has adjacent sides of length $12$ and $15$. If the altitude to the side of length $12$ has length $10$, what is the altitude to the side of length $15$?*

Compute the area using the side of length $12$ and its perpendicular altitude $10$:
$$A = 12 \times 10 = 120$$
The same area equals the side of length $15$ times its perpendicular altitude $h$:
$$15h = 120 \implies h = \mathbf{8}$$

---

## Quick Tips & Pitfalls
- **Never multiply adjacent slanted sides:** The area of a parallelogram is $b \cdot h$, not $a \cdot b$ (unless it is a rectangle).
- **Rhombus = parallelogram + kite:** You can use *either* $A = bh$ *or* $A = \frac{1}{2}d_1 d_2$ for a rhombus, depending on whether you know height or diagonals.
- **Drop two altitudes in a trapezoid:** Dropping altitudes from the shorter base splits any trapezoid into a central rectangle and two right triangles.

---

**Parent Topic:** [Area, Perimeter & Dissection](/math_tree/lesson/geom_area_perimeter)
