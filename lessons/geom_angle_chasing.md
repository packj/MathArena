# Parallel Lines, Transversals & Angle Chasing

## Core Idea
Angle chasing starts with a few basic facts—angles on a straight line sum to $180^\circ$, triangle angles sum to $180^\circ$, and parallel lines preserve angles across any transversal—and propagates known angles around a diagram. When a figure has a "bend" between parallel lines, drawing an **auxiliary parallel line** through the vertex splits the angle into two easy pieces.

## Key Formulas

### 1. Basic Angle Relationships
- **Vertical angles** (opposite angles at an intersection) are **equal**.
- **Linear pair** (adjacent angles on a straight line) are **supplementary** (sum to $180^\circ$).
- **Triangle angle sum:** $\angle A + \angle B + \angle C = 180^\circ$.
- **Exterior angle theorem:** An exterior angle of a triangle equals the sum of the two remote interior angles.

### 2. Parallel Lines Cut by a Transversal
When parallel lines $\ell_1 \parallel \ell_2$ are cut by a transversal:
- **Corresponding angles** are equal.
- **Alternate interior angles** (Z-shape) are equal.
- **Same-side (consecutive) interior angles** (C-shape) sum to $180^\circ$.

### 3. Auxiliary Parallel Lines & Bisectors
- Drawing a line parallel to $\ell_1$ and $\ell_2$ through a middle vertex turns a zig-zag into two pairs of alternate interior angles.
- In $\triangle ABC$, if the internal angle bisectors of $\angle B$ and $\angle C$ meet at $I$, then $\angle BIC = 90^\circ + \frac{1}{2}\angle A$.

---

## Worked Examples

### Example 1: Auxiliary Parallel Line in a Zig-Zag
> *Two parallel lines $\ell_1$ and $\ell_2$ are connected by a two-segment path $A - B - C$, where $A$ lies on $\ell_1$, $C$ lies on $\ell_2$, and $B$ lies between $\ell_1$ and $\ell_2$. If $AB$ makes a $35^\circ$ angle with $\ell_1$ and $BC$ makes a $48^\circ$ angle with $\ell_2$ (both opening toward the same side as $\angle ABC$), what is $\angle ABC$?*

Draw a third line $\ell_3$ through $B$ parallel to both $\ell_1$ and $\ell_2$. It splits $\angle ABC$ into two parts:
- The upper part equals $35^\circ$ by alternate interior angles with $\ell_1$.
- The lower part equals $48^\circ$ by alternate interior angles with $\ell_2$.

Add the two parts together:
$$\angle ABC = 35^\circ + 48^\circ = \mathbf{83^\circ}$$

---

### Example 2: Angle Bisectors in a Triangle
> *In $\triangle ABC$, $\angle A = 52^\circ$. The angle bisectors of $\angle B$ and $\angle C$ meet at point $I$. What is $\angle BIC$?*

First find the sum of $\angle B$ and $\angle C$:
$$\angle B + \angle C = 180^\circ - 52^\circ = 128^\circ$$
Since $BI$ and $CI$ bisect $\angle B$ and $\angle C$:
$$\angle IBC + \angle ICB = \frac{1}{2}(\angle B + \angle C) = \frac{1}{2}(128^\circ) = 64^\circ$$
Now use the angle sum in $\triangle BIC$:
$$\angle BIC = 180^\circ - 64^\circ = \mathbf{116^\circ}$$

---

### Example 3: Same-Side Interior Angles
> *Two parallel lines are cut by a transversal. One interior angle measures $(3x + 15)^\circ$, and its same-side interior angle measures $(2x + 25)^\circ$. What is the measure of the larger of these two angles?*

Same-side interior angles are supplementary, so their sum is $180^\circ$:
$$(3x + 15) + (2x + 25) = 180 \implies 5x + 40 = 180 \implies 5x = 140 \implies x = 28$$
Compute both angles:
$$3(28) + 15 = 99^\circ, \qquad 2(28) + 25 = 81^\circ$$
The larger angle measures $\mathbf{99^\circ}$.

---

## Quick Tips & Pitfalls
- **Don't assume lines are parallel** just because they look parallel in a diagram—only use parallel-line angle rules when parallelism is given or proven.
- **Label every known angle with variables or numbers** directly on your sketch as you go, and look for triangles whose angles are now almost all known.
- **Equal vs. supplementary:** When parallel lines are cut by a transversal, every angle in the diagram is either $\theta$ or $180^\circ - \theta$. If two angles are clearly one acute and one obtuse, they sum to $180^\circ$.

---

**Parent Topic:** [Angles & Polygons](/math_tree/lesson/geom_angles_polygons)
