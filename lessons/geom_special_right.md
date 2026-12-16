# Special Right Triangles (30-60-90 & 45-45-90)

## Core Idea
Two right triangles—the **$45^\circ\text{-}45^\circ\text{-}90^\circ$** triangle (half a square) and the **$30^\circ\text{-}60^\circ\text{-}90^\circ$** triangle (half an equilateral triangle)—show up constantly in geometry. Knowing their exact side ratios lets you find missing lengths instantly without trigonometry or messy square roots.

## Key Formulas

### 1. The $45^\circ\text{-}45^\circ\text{-}90^\circ$ Triangle (Isosceles Right Triangle)
- **Side ratio** opposite $(45^\circ, 45^\circ, 90^\circ)$:
  $$1 : 1 : \sqrt{2}$$
- If each leg is $s$, the hypotenuse is $s\sqrt{2}$.
- If the hypotenuse is $h$, each leg is $\frac{h}{\sqrt{2}} = \frac{h\sqrt{2}}{2}$, and the area is $\frac{h^2}{4}$.

### 2. The $30^\circ\text{-}60^\circ\text{-}90^\circ$ Triangle
- **Side ratio** opposite $(30^\circ, 60^\circ, 90^\circ)$:
  $$1 : \sqrt{3} : 2$$
- Let $s$ be the **short leg** (opposite $30^\circ$):
  - Long leg (opposite $60^\circ$) $= s\sqrt{3}$
  - Hypotenuse (opposite $90^\circ$) $= 2s$

### 3. Equilateral Triangle Altitude & Area
Splitting an equilateral triangle of side $s$ down its altitude creates two $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangles with hypotenuse $s$ and short leg $\frac{s}{2}$:
$$\text{Altitude} = \frac{s\sqrt{3}}{2}, \qquad \text{Area} = \frac{s^2\sqrt{3}}{4}$$

---

## Worked Examples

### Example 1: Diagonal of a Square ($45^\circ\text{-}45^\circ\text{-}90^\circ$)
> *A square has a diagonal of length $10$. What is the area of the square?*

The diagonal splits the square into two $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangles with hypotenuse $10$. Each side of the square is:
$$s = \frac{10}{\sqrt{2}}$$
Squaring to find the area gives:
$$\text{Area} = s^2 = \left(\frac{10}{\sqrt{2}}\right)^2 = \frac{100}{2} = \mathbf{50}$$

---

### Example 2: Using the $30^\circ\text{-}60^\circ\text{-}90^\circ$ Ratio
> *In right triangle $ABC$ with $\angle C = 90^\circ$ and $\angle A = 30^\circ$, the leg $AC$ (adjacent to $30^\circ$) has length $6\sqrt{3}$. What is the perimeter of $\triangle ABC$?*

Since $\angle A = 30^\circ$, we have $\angle B = 60^\circ$, so $AC$ is opposite the $60^\circ$ angle (the long leg).
- Long leg $= s\sqrt{3} = 6\sqrt{3} \implies$ short leg $BC = s = 6$.
- Hypotenuse $AB = 2s = 12$.

The perimeter is:
$$6 + 6\sqrt{3} + 12 = \mathbf{18 + 6\sqrt{3}}$$

---

### Example 3: Dropping an Altitude to Create Special Triangles
> *In $\triangle PQR$, $PQ = 8$, $QR = 10$, and $\angle Q = 60^\circ$. What is the area of $\triangle PQR$?*

Drop an altitude $PH$ from $P$ to $QR$. Then $\triangle PHQ$ is a $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle with hypotenuse $PQ = 8$:
- Short leg $QH = \frac{8}{2} = 4$
- Altitude $PH = 4\sqrt{3}$

Now use base $QR = 10$ and height $PH = 4\sqrt{3}$:
$$\text{Area} = \frac{1}{2}(10)(4\sqrt{3}) = \mathbf{20\sqrt{3}}$$

---

## Quick Tips & Pitfalls
- **Match the side to the right angle:** In a $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle, $2s$ is always the **hypotenuse** (opposite $90^\circ$), **never** the leg opposite $60^\circ$.
- **Always find the short leg first:** When given the hypotenuse or the $60^\circ$ leg, convert to the short leg $s$ first (divide by $2$ or by $\sqrt{3}$), then scale to the other sides.
- **Create special triangles by dropping altitudes:** Whenever you see a $30^\circ$, $45^\circ$, $60^\circ$, $120^\circ$, $135^\circ$, or $150^\circ$ angle in a non-right triangle or trapezoid, dropping a perpendicular often unlocks a $30^\circ\text{-}60^\circ\text{-}90^\circ$ or $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle.

---

**Parent Topic:** [Right Triangles & Trigonometry](/math_tree/lesson/geom_tri_right_trig)
