# Inscribed Angles, Chords & Secants

## Core Idea
Angles and segments inside or around a circle are governed by the arcs they intercept. Relating **inscribed angles** to **central angles** and **chords** to their distances from the center turns circle angle-chasing and length problems into simple arithmetic.

## Key Formulas

### 1. Inscribed Angle & Thales' Theorem
- **Inscribed Angle Theorem:** An inscribed angle is **half** the measure of its intercepted arc (and half the central angle):
  $$\angle ABC = \frac{1}{2}\,\widehat{AC}$$
- **Same-arc angles:** Any two inscribed angles that intercept the same arc are equal.
- **Thales' Theorem:** An angle inscribed in a semicircle (subtending a diameter) is always $90^\circ$.

### 2. Chords & Distance from the Center
- A radius perpendicular to a chord **bisects** the chord (and its arc).
- If a circle of radius $r$ has a chord of length $L$ at distance $d$ from the center, then by the Pythagorean theorem:
  $$\left(\frac{L}{2}\right)^2 + d^2 = r^2$$
- Equal chords are equidistant from the center, and longer chords are closer to the center.

### 3. Cyclic Quadrilaterals & Chord/Secant Angles
- **Cyclic Quadrilateral:** A quadrilateral inscribed in a circle has **opposite angles summing to $180^\circ$**:
  $$\angle A + \angle C = 180^\circ, \qquad \angle B + \angle D = 180^\circ$$
- **Two chords intersecting inside** a circle form an angle equal to **half the sum** of the intercepted arcs: $\theta = \frac{1}{2}(\widehat{AC} + \widehat{BD})$.
- **Two secants intersecting outside** a circle form an angle equal to **half the difference** of the intercepted arcs: $\theta = \frac{1}{2}(\widehat{BD} - \widehat{AC})$.

---

## Worked Examples

### Example 1: Thales' Theorem & Cyclic Quadrilaterals
> *Points $A, B, C, D$ lie on a circle in that order, with $AC$ a diameter. If $\angle CAB = 34^\circ$ and $\angle ACD = 25^\circ$, find $\angle DAB$.*

Since $AC$ is a diameter, Thales' theorem gives $\angle ADC = 90^\circ$. In right $\triangle ADC$:
$$\angle DAC = 90^\circ - 25^\circ = 65^\circ$$
Because $B$ and $D$ lie on opposite sides of diameter $AC$, $\angle DAB$ is the sum of $\angle DAC$ and $\angle CAB$:
$$\angle DAB = 65^\circ + 34^\circ = \mathbf{99^\circ}$$

---

### Example 2: Chord-Distance Relation
> *A chord of length $24$ in a circle is $5$ units from the center. What is the length of a chord in the same circle that is $12$ units from the center?*

First find the radius $r$ using the half-chord $\frac{24}{2} = 12$ and distance $5$:
$$r^2 = 12^2 + 5^2 = 144 + 25 = 169 \implies r = 13$$
Now let $L$ be the length of the chord at distance $12$ from the center:
$$\left(\frac{L}{2}\right)^2 + 12^2 = 13^2 \implies \left(\frac{L}{2}\right)^2 = 169 - 144 = 25 \implies \frac{L}{2} = 5$$
Doubling the half-chord gives $L = \mathbf{10}$.

---

### Example 3: Secants Intersecting Outside a Circle
> *Secants $PAB$ and $PCD$ are drawn from an external point $P$ to a circle, with $A$ between $P$ and $B$, and $C$ between $P$ and $D$. If $\widehat{BD} = 104^\circ$ and $\widehat{AC} = 38^\circ$, find $\angle P$.*

An angle formed outside a circle by two secants is half the difference of the far arc and near arc:
$$\angle P = \frac{1}{2}\left(\widehat{BD} - \widehat{AC}\right) = \frac{1}{2}(104^\circ - 38^\circ) = \frac{66^\circ}{2} = \mathbf{33^\circ}$$

---

## Quick Tips & Pitfalls
- **Drop the perpendicular to a chord:** Whenever a problem gives a chord length and radius (or distance to the center), draw the perpendicular from the center to split the chord into a right triangle.
- **Inside = average, outside = half-difference:** Remember $+$ for chords crossing *inside* the circle and $-$ for secants/tangents meeting *outside*.
- **Spot hidden cyclic quads:** If opposite angles of a quadrilateral add to $180^\circ$ (such as two right angles sharing a hypotenuse), all four vertices lie on a circle.

---

**Parent Topic:** [Circles](/math_tree/lesson/geom_circles)
