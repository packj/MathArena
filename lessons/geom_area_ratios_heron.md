# Area Ratios, Dissection & Heron's Formula

## Core Idea
You can often find an area without ever computing a height—by comparing triangles that share a base or altitude, scaling areas by the **square** of a similarity ratio, or using **Heron's formula** directly from the three side lengths.

## Key Formulas

### 1. Same-Height & Same-Base Area Ratios
- **Same height:** If two triangles share the same altitude (for example, they have the same apex and collinear bases), the ratio of their areas equals the ratio of their bases:
  $$\frac{[\triangle ABD]}{[\triangle ADC]} = \frac{BD}{DC}$$
- **Same base:** If two triangles share a base, the ratio of their areas equals the ratio of their altitudes to that base.

### 2. Similarity Area Scaling ($k^2$)
If two figures are similar with linear scale factor $k$ (so every length in the second figure is $k$ times the corresponding length in the first):
- **Perimeter ratio:** $k$
- **Area ratio:** $k^2$

### 3. Heron's Formula & Pick's Theorem
- **Heron's Formula:** For a triangle with sides $a, b, c$ and semiperimeter $s = \frac{a+b+c}{2}$:
  $$A = \sqrt{s(s - a)(s - b)(s - c)}$$
- **Pick's Theorem:** For any simple polygon whose vertices lie on integer lattice points, with $I$ interior lattice points and $B$ boundary lattice points:
  $$A = I + \frac{B}{2} - 1$$

---

## Worked Examples

### Example 1: Same-Height Area Ratios
> *In $\triangle ABC$, point $D$ lies on $BC$ such that $BD : DC = 2 : 5$, and $M$ is the midpoint of $AD$. If the area of $\triangle ABC$ is $56$, find the area of $\triangle ABM$.*

Triangles $\triangle ABD$ and $\triangle ABC$ share the same altitude from $A$, so their areas are in the ratio of their bases:
$$[\triangle ABD] = \frac{BD}{BC}[\triangle ABC] = \frac{2}{2 + 5} \times 56 = \frac{2}{7} \times 56 = 16$$
Next, $M$ is the midpoint of $AD$, so $\triangle ABM$ and $\triangle DBM$ have equal bases ($AM = MD$) and share the same altitude from $B$. Thus:
$$[\triangle ABM] = \frac{1}{2}[\triangle ABD] = \frac{1}{2}(16) = \mathbf{8}$$

---

### Example 2: Similarity Area Scaling ($k^2$)
> *In $\triangle ABC$, segment $DE$ is parallel to $BC$, with $D$ on $AB$ and $E$ on $AC$. If $AD = 4$, $DB = 6$, and the area of $\triangle ADE$ is $12$, find the area of trapezoid $DBCE$.*

Since $DE \parallel BC$, $\triangle ADE \sim \triangle ABC$. The side scale factor from $\triangle ADE$ to $\triangle ABC$ is:
$$k = \frac{AB}{AD} = \frac{4 + 6}{4} = \frac{10}{4} = \frac{5}{2}$$
Therefore, the area scales by $k^2 = \left(\frac{5}{2}\right)^2 = \frac{25}{4}$:
$$[\triangle ABC] = \frac{25}{4} \times 12 = 75$$
Subtract $\triangle ADE$ to get the trapezoid:
$$[DBCE] = 75 - 12 = \mathbf{63}$$

---

### Example 3: Heron's Formula
> *Find the area of a triangle with side lengths $13$, $14$, and $15$.*

First compute the semiperimeter $s$:
$$s = \frac{13 + 14 + 15}{2} = \frac{42}{2} = 21$$
Apply Heron's formula:
$$A = \sqrt{21(21 - 13)(21 - 14)(21 - 15)} = \sqrt{21 \cdot 8 \cdot 7 \cdot 6}$$
Factor instead of multiplying out:
$$A = \sqrt{(3 \cdot 7) \cdot 2^3 \cdot 7 \cdot (2 \cdot 3)} = \sqrt{2^4 \cdot 3^2 \cdot 7^2} = 2^2 \cdot 3 \cdot 7 = \mathbf{84}$$

---

## Quick Tips & Pitfalls
- **Square the scale factor:** A common trap is using $k$ instead of $k^2$ for areas. Remember: length $\to k$, area $\to k^2$, volume $\to k^3$.
- **Don't multiply out inside Heron's radical:** Prime-factor each term $(s, s-a, s-b, s-c)$ and pull out pairs.
- **Check the part vs. whole:** In $\triangle ADE \sim \triangle ABC$, the side ratio is $\frac{AD}{AB}$, not $\frac{AD}{DB}$.

---

**Parent Topic:** [Area, Perimeter & Dissection](/math_tree/lesson/geom_area_perimeter)
