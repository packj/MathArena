# Congruence & Similar Triangles

## Core Idea
Two triangles are **congruent** ($\cong$) if they have the exact same shape and size, and **similar** ($\sim$) if they have the exact same shape (equal corresponding angles) and proportional sides. Whenever you see **parallel lines** cutting a triangle or **shared/vertical angles**, similar triangles let you set up proportions to find unknown lengths immediately.

## Key Formulas

### 1. Congruence Criteria ($\cong$)
- **SSS** (three pairs of equal sides)
- **SAS** (two pairs of equal sides and the **included** angle)
- **ASA / AAS** (two pairs of equal angles and a corresponding side)
- **HL** (Hypotenuse-Leg, for right triangles only)
*(Watch out: **SSA** and **AAA** do **not** guarantee congruence!)*

### 2. Similarity Criteria ($\sim$)
- **AA** (two pairs of equal angles—the most common!)
- **SAS** (two pairs of proportional sides with the included angle equal)
- **SSS** (all three pairs of sides in the same ratio)

### 3. Similarity Scaling Ratios
If $\triangle ABC \sim \triangle DEF$ with side scale factor $k = \frac{\text{side of } ABC}{\text{side of } DEF}$:
- **Lengths** (sides, altitudes, medians, perimeters) scale by **$k$**.
- **Areas** scale by **$k^2$**.

---

## Worked Examples

### Example 1: Parallel Line Inside a Triangle (AA Similarity)
> *In $\triangle ABC$, point $D$ lies on $AB$ and point $E$ lies on $AC$ such that $DE \parallel BC$. If $AD = 4$, $DB = 6$, and $DE = 6$, what is $BC$?*

Because $DE \parallel BC$, corresponding angles are equal ($\angle ADE = \angle B$ and $\angle AED = \angle C$), so $\triangle ADE \sim \triangle ABC$ by AA similarity.

Find the total side $AB = AD + DB = 4 + 6 = 10$. Set up the proportion:
$$\frac{AD}{AB} = \frac{DE}{BC} \implies \frac{4}{10} = \frac{6}{BC}$$
Cross-multiplying gives $4 \cdot BC = 60$, so $BC = \mathbf{15}$.

---

### Example 2: Bowtie / Hourglass Similar Triangles
> *In trapezoid $ABCD$ with $AB \parallel CD$, diagonals $AC$ and $BD$ intersect at $P$. If $AB = 9$, $CD = 15$, and $AP = 6$, what is $PC$?*

Since $AB \parallel CD$, alternate interior angles give $\angle PAB = \angle PCD$ and $\angle PBA = \angle PDC$, so $\triangle PAB \sim \triangle PCD$ by AA similarity.

Match corresponding sides (opposite equal angles):
$$\frac{AP}{PC} = \frac{AB}{CD} \implies \frac{6}{PC} = \frac{9}{15} = \frac{3}{5}$$
Solving gives $3 \cdot PC = 30$, so $PC = \mathbf{10}$.

---

### Example 3: Area Scaling in Similar Triangles
> *Two similar triangles have corresponding bases of length $4$ and $10$. If the smaller triangle has area $12$, what is the area of the larger triangle?*

The linear scale factor from smaller to larger is $k = \frac{10}{4} = \frac{5}{2}$. Area scales by $k^2$:
$$\text{Area}_{\text{large}} = 12 \times \left(\frac{5}{2}\right)^2 = 12 \times \frac{25}{4} = \mathbf{75}$$

---

## Quick Tips & Pitfalls
- **Match vertices in order:** When writing $\triangle ABC \sim \triangle DEF$, always order the letters so equal angles sit in matching positions ($\angle A = \angle D$, $\angle B = \angle E$, $\angle C = \angle F$). That prevents matching the wrong sides!
- **Use $AD / AB$, not $AD / DB$, for parallel bases:** In Example 1, the side of $\triangle ABC$ is $AB = AD + DB$, not $DB$.
- **Square the ratio for area:** If you double every side of a triangle, the area multiplies by $2^2 = 4$, not $2$.

---

**Parent Topic:** [General Triangles](/math_tree/lesson/geom_tri_general)
