# Perimeter & Basic Polygon Areas

## Core Idea
Perimeter measures the total boundary length around a figure, while area measures the flat space inside. Mastering the core formulas for rectangles, squares, and triangles—especially choosing a convenient base and perpendicular height—lets you solve forward and backward geometry problems effortlessly.

## Key Formulas

### 1. Rectangles & Squares
- **Rectangle** with length $l$ and width $w$:
  $$P = 2(l + w), \qquad A = lw$$
- **Square** with side $s$ and diagonal $d = s\sqrt{2}$:
  $$P = 4s, \qquad A = s^2 = \frac{d^2}{2}$$

### 2. Triangles
- **General triangle** with base $b$ and perpendicular height $h$:
  $$A = \frac{1}{2}bh$$
- **Right triangle** with legs $a, b$ and hypotenuse $c$:
  $$A = \frac{1}{2}ab$$
- **Equilateral triangle** with side $s$:
  $$P = 3s, \qquad A = \frac{\sqrt{3}}{4}s^2$$

### 3. Choosing the Right Base & Height
Any of a triangle's three sides can serve as the base $b$, as long as $h$ is the **perpendicular** distance from the opposite vertex to the line containing that base. Comparing $\frac{1}{2}b_1 h_1 = \frac{1}{2}b_2 h_2$ is a fast way to find an unknown altitude.

---

## Worked Examples

### Example 1: Rectangle Perimeter to Area
> *A rectangle has perimeter $34$ and its length is $5$ more than its width. Find its area.*

Let the width be $w$, so the length is $l = w + 5$. Use the perimeter formula:
$$2(w + w + 5) = 34 \implies 2w + 5 = 17 \implies 2w = 12 \implies w = 6$$
Thus $l = 6 + 5 = 11$, and the area is:
$$A = 11 \times 6 = \mathbf{66}$$

---

### Example 2: Altitude to the Hypotenuse via Area
> *A right triangle has legs of length $6$ and $8$. Find the length of the altitude to the hypotenuse.*

Compute the area using the two legs:
$$A = \frac{1}{2}(6)(8) = 24$$
Find the hypotenuse $c$ by the Pythagorean theorem:
$$c = \sqrt{6^2 + 8^2} = \sqrt{100} = 10$$
Now express the same area using the hypotenuse $c = 10$ as the base and $h$ as the altitude:
$$24 = \frac{1}{2}(10)h = 5h \implies h = \frac{24}{5} = \mathbf{4.8}$$

---

### Example 3: Equilateral Triangle Area from Perimeter
> *An equilateral triangle has perimeter $18$. Find its area.*

Since all three sides are equal, each side has length:
$$s = \frac{18}{3} = 6$$
Apply the equilateral triangle area formula:
$$A = \frac{\sqrt{3}}{4}(6^2) = \frac{36\sqrt{3}}{4} = \mathbf{9\sqrt{3}}$$

---

## Quick Tips & Pitfalls
- **Don't forget the $\frac{1}{2}$:** Triangle area is $\frac{1}{2}bh$, not $bh$; when working backwards from area $A$ to $b$ or $h$, remember to double $A$ first ($bh = 2A$).
- **Obtuse triangles:** The altitude $h$ can fall *outside* the base on an obtuse triangle, but $A = \frac{1}{2}bh$ still uses the original base length $b$, not the extended segment.
- **Square from diagonal:** If you are given a square's diagonal $d$ instead of its side, use $A = \frac{d^2}{2}$ directly without finding $s$ first.

---

**Parent Topic:** [Area, Perimeter & Dissection](/math_tree/lesson/geom_area_perimeter)
