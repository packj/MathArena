# Tangents, Power of a Point & Inscribed/Circumscribed Figures

## Core Idea
When lines touch a circle tangentially or pass through it from a common point, their segment lengths lock into exact products and equalities. **Power of a Point** unifies chord, secant, and tangent segment lengths, while equal-tangent properties unlock polygons inscribed in or circumscribed about circles.

## Key Formulas

### 1. Tangent Properties & Pitot's Theorem
- **Perpendicularity:** A tangent line is perpendicular to the radius drawn to the point of tangency.
- **Two-Tangent Theorem:** Two tangent segments from an external point $P$ to a circle have equal length: $PA = PB$.
- **Pitot's Theorem (Circumscribed Quadrilateral):** If a circle is inscribed in quadrilateral $ABCD$, the sums of opposite sides are equal:
  $$AB + CD = BC + DA$$

### 2. Power of a Point
For any point $P$ and a circle, every line through $P$ intersecting the circle at $A$ and $B$ has the same product $PA \cdot PB$:
- **Chord-Chord (inside):** $PA \cdot PB = PC \cdot PD$.
- **Secant-Secant (outside):** $PA \cdot PB = PC \cdot PD$ (measure both segments *from $P$*!).
- **Tangent-Secant (outside):** $PT^2 = PA \cdot PB$.

### 3. Inscribed & Circumscribed Triangles
- **Inradius ($r$):** For any triangle with area $A$ and semiperimeter $s = \frac{a+b+c}{2}$, $A = rs$.
- **Right triangle inradius:** For legs $a, b$ and hypotenuse $c$:
  $$r = \frac{a + b - c}{2}$$
- **Right triangle circumradius:** $R = \frac{c}{2}$ (half the hypotenuse).

---

## Worked Examples

### Example 1: Circumscribed Quadrilateral (Pitot's Theorem)
> *A circle is inscribed in quadrilateral $ABCD$. If $AB = 9$, $BC = 12$, and $CD = 14$, find $DA$.*

By Pitot's theorem (which follows from pairing equal tangent segments from each vertex), the sums of opposite sides are equal:
$$AB + CD = BC + DA$$
Substitute the given lengths:
$$9 + 14 = 12 + DA \implies 23 = 12 + DA \implies DA = \mathbf{11}$$

---

### Example 2: Power of a Point (Tangent-Secant)
> *From an external point $P$, tangent $PT$ and secant $PAB$ are drawn to a circle, with $A$ between $P$ and $B$. If $PT = 12$ and $PA = 8$, find $AB$.*

By Power of a Point for a tangent and a secant:
$$PT^2 = PA \cdot PB$$
Plug in $PT = 12$ and $PA = 8$:
$$12^2 = 8 \cdot PB \implies 144 = 8 \cdot PB \implies PB = 18$$
Since $A$ lies between $P$ and $B$:
$$AB = PB - PA = 18 - 8 = \mathbf{10}$$

---

### Example 3: Inradius of a Right Triangle
> *Find the radius of the circle inscribed in a right triangle with legs $9$ and $12$.*

First find the hypotenuse $c$ using the Pythagorean theorem (or the $3$-$4$-$5$ triple scaled by $3$):
$$c = \sqrt{9^2 + 12^2} = \sqrt{81 + 144} = \sqrt{225} = 15$$
Now apply the right-triangle inradius formula:
$$r = \frac{a + b - c}{2} = \frac{9 + 12 - 15}{2} = \frac{6}{2} = \mathbf{3}$$

---

## Quick Tips & Pitfalls
- **Measure from $P$, not from $A$:** In $PA \cdot PB = PC \cdot PD$, $PB$ is the *entire* secant from $P$ to $B$, not the internal chord $AB$.
- **Mark equal tangents:** Whenever a circle is inscribed in a polygon, label the equal tangent pieces from each vertex ($x, x, y, y, z, z$)—this solves almost every perimeter-and-tangent problem.
- **Check $A = rs$:** If a triangle isn't right-angled, you can still find its inradius $r$ immediately once you know its area and perimeter via $r = \frac{A}{s}$.

---

**Parent Topic:** [Circles](/math_tree/lesson/geom_circles)
