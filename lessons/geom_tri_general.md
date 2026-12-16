# General Triangles

## Big Picture
Even without a $90^\circ$ angle, triangles are packed with structure. General Triangles focuses on two big questions: *What can exist inside a single triangle?* (side bounds, medians, angle bisectors, and centers) and *How do two triangles compare?* (congruence and similarity). Learning to spot similar triangles is one of the highest-payoff skills in all of middle-school contest math.

## Core Ideas & Toolkit
- **Triangle inequality:** For sides $a, b, c$, we always need $a + b > c$. This quickly eliminates impossible configurations in counting and optimization problems.
- **Special segments and centers:**
  - The three **medians** meet at the **centroid**, which splits each median in a $2:1$ ratio from vertex to midpoint.
  - The three **angle bisectors** meet at the **incenter** (center of the inscribed circle), and an angle bisector divides the opposite side in the ratio of the adjacent sides:
    $$\frac{BD}{DC} = \frac{AB}{AC}$$
- **Congruence and similarity:** Congruent triangles ($\cong$) have equal sides and angles; similar triangles ($\sim$) have equal angles and proportional sides:
  $$\frac{a_1}{a_2} = \frac{b_1}{b_2} = \frac{c_1}{c_2} = k$$
  Parallel lines inside a triangle automatically create similar triangles!

## How It Connects
Special segments and similarity constantly team up. Suppose you connect the midpoints of two sides of $\triangle ABC$ to form a midline $MN$. By **SAS similarity** (ratio $1:2$), $\triangle AMN \sim \triangle ABC$, which proves $MN$ is parallel to $BC$ and half its length—a fact you can then combine with **centroid** or **angle bisector** properties to find unknown segments.

---

## Outline & Navigation
- [Triangle Inequality & Angle Bisectors/Medians/Centers](/math_tree/lesson/geom_tri_ineq_centers) — Triangle inequality, isosceles/equilateral properties, centroids, incenters, and the angle bisector theorem.
- [Congruence & Similar Triangles](/math_tree/lesson/geom_tri_congruence_sim) — SSS/SAS/ASA congruence, AA/SAS similarity, and parallel-line triangle proportions.

**Parent Topic:** [Triangles](/math_tree/lesson/geom_triangles)
