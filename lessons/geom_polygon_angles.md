# Interior/Exterior Angles & Regular Polygons

## Core Idea
Any convex $n$-gon can be triangulated from one vertex into $n - 2$ triangles, which immediately gives its interior angle sum, while walking once around its perimeter shows that the exterior angles *always* sum to $360^\circ$. For regular polygons, exterior angles and circumscribed circles make finding side counts, angles, and symmetry properties effortless.

## Key Formulas

### 1. Interior & Exterior Angle Sums ($n$-gon)
- **Sum of interior angles:** $(n - 2) \cdot 180^\circ$.
- **Sum of exterior angles** (one at each vertex): **$360^\circ$** for *every* convex polygon, regardless of $n$.
- **For a regular $n$-gon:**
  $$\text{Each exterior angle} = \frac{360^\circ}{n}, \qquad \text{Each interior angle} = 180^\circ - \frac{360^\circ}{n} = \frac{(n - 2) \cdot 180^\circ}{n}$$

### 2. Diagonals of an $n$-gon
Each of the $n$ vertices connects to $n - 3$ non-adjacent vertices, and each diagonal is counted twice:
$$\text{Number of diagonals} = \frac{n(n - 3)}{2}$$

### 3. Regular Polygons & Inscribed Circles
Every regular $n$-gon can be inscribed in a circle, where each side subtends a central arc of $\frac{360^\circ}{n}$. Any inscribed angle formed by vertices of the polygon equals half the arc it subtends.

---

## Worked Examples

### Example 1: Finding the Number of Sides from an Interior Angle
> *Each interior angle of a regular polygon measures $156^\circ$. How many sides does the polygon have?*

Instead of solving $\frac{(n - 2)180}{n} = 156$, find the exterior angle first:
$$\text{Exterior angle} = 180^\circ - 156^\circ = 24^\circ$$
Since the exterior angles sum to $360^\circ$:
$$n = \frac{360^\circ}{24^\circ} = \mathbf{15}$$

---

### Example 2: Diagonals and Interior Angle Sum
> *A convex polygon has $35$ diagonals. What is the sum of its interior angles?*

Use the diagonal formula to find $n$:
$$\frac{n(n - 3)}{2} = 35 \implies n(n - 3) = 70$$
Since $10 \times 7 = 70$, we get $n = 10$ (a decagon). Now compute the sum of its interior angles:
$$(10 - 2) \times 180^\circ = 8 \times 180^\circ = \mathbf{1440^\circ}$$

---

### Example 3: Angles Between Diagonals of a Regular Polygon
> *In a regular octagon $ABCDEFGH$, what is the measure of $\angle ACE$?*

Circumscribe a circle around the regular octagon. Each of the $8$ sides subtends an arc of:
$$\frac{360^\circ}{8} = 45^\circ$$
The inscribed angle $\angle ACE$ subtends the arc $EFGHA$, which spans $4$ sides ($EF, FG, GH, HA$):
$$\widehat{EA} = 4 \times 45^\circ = 180^\circ$$
By the inscribed angle theorem, $\angle ACE$ is half of this arc:
$$\angle ACE = \frac{1}{2}(180^\circ) = \mathbf{90^\circ}$$

---

## Quick Tips & Pitfalls
- **Always use exterior angles for regular polygons:** Finding $n$ from $360^\circ / \text{ext}$ is much faster and less error-prone than solving $\frac{(n-2)180}{n} = \theta$.
- **Subtract $3$ in the diagonal formula, not $2$:** A vertex cannot form a diagonal with itself or its two adjacent neighbors, leaving $n - 3$ choices.
- **Inscribed circle trick:** Whenever you see an angle formed by diagonals of a regular $n$-gon, count the sides in the intercepted arc and multiply by $\frac{180^\circ}{n}$.

---

**Parent Topic:** [Angles & Polygons](/math_tree/lesson/geom_angles_polygons)
