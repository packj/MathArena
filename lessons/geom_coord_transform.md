# Coordinate Geometry & Transformations

## Big Picture
Coordinate geometry puts a grid behind every shape so you can solve geometry using algebra—and transformations move shapes around that grid without changing their size or angles. When a problem gives you coordinates, lattice points, or reflections across a line, this branch turns visual guesswork into exact, mechanical calculations.

## Core Ideas & Toolkit
- **Distance and midpoint:** Between $A(x_1, y_1)$ and $B(x_2, y_2)$, the midpoint is $\left(\frac{x_1+x_2}{2}, \frac{y_1+y_2}{2}\right)$ and the distance comes from the Pythagorean theorem:
  $$d = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$$
- **Shoelace formula:** You can find the area of *any* polygon with known vertex coordinates $(x_1,y_1), \dots, (x_n,y_n)$ in order by cross-multiplying:
  $$\text{Area} = \frac{1}{2}\left|\sum_{i=1}^n (x_i y_{i+1} - x_{i+1} y_i)\right|$$
- **Rigid & similarity motions:** Translations shift $(x,y) \mapsto (x+a, y+b)$; reflections flip across a line (e.g., $(x,y) \mapsto (y,x)$ across $y=x$); rotations turn around a center; and dilations scale lengths by $k$.

## How It Connects
Coordinate formulas and transformations solve classic "shortest path" problems in seconds. Suppose you want the shortest path from $A(1, 2)$ to the $x$-axis and then to $B(7, 6)$. Instead of testing points on the $x$-axis, **reflect** $B(7, 6)$ across the $x$-axis to $B'(7, -6)$. Because reflections preserve distances, the shortest bent path equals the straight-line **distance** from $A(1, 2)$ to $B'(7, -6)$, which is $\sqrt{(7-1)^2 + (-6-2)^2} = 10$.

---

## Outline & Navigation
- [Distance, Midpoint & Coordinate Polygons (Shoelace)](/math_tree/lesson/geom_coord_dist_area) — Distance and midpoint formulas, lattice points, and polygon area via the Shoelace formula.
- [Reflections, Rotations & Translations](/math_tree/lesson/geom_transformations) — Symmetry, coordinate reflections and rotations, dilations, and shortest-path reflection.

**Parent Topic:** [Geometry](/math_tree/lesson/geometry)
