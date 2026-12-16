# Cross-Sections, Nets & Unit-Cube Counting

## Core Idea
Visualizing 3D solids from 2D drawings—whether unfolding a solid into a **net**, slicing it with a plane, or counting **unit cubes** in a larger block—becomes systematic when you count by **layers**, **exposed faces**, or **cube position** (corner, edge, face, interior).

## Key Formulas

### 1. 2D Nets & Shortest Surface Paths
- A **net** unfolds all faces of a 3D solid flat without overlap.
- In a cube net, two faces separated by **one** square in a straight strip fold to become **opposite faces**.
- To find the shortest path between two points on the surface of a box or cube, **unfold** the adjacent faces they cross into a flat rectangle and use the Pythagorean theorem.

### 2. Painted-Cube Formula ($n \times n \times n$ for $n \ge 2$)
When an $n \times n \times n$ cube is painted on all $6$ faces and cut into $n^3$ unit cubes:
- **$3$ painted faces** (corners): $8$
- **$2$ painted faces** (edges, excluding corners): $12(n - 2)$
- **$1$ painted face** (centers of faces): $6(n - 2)^2$
- **$0$ painted faces** (hidden interior): $(n - 2)^3$

### 3. Unit-Cube Counting & Surface Area
- Count stacked unit cubes **layer by layer** (bottom to top) or **column by column** (sum the heights on a top-down grid).
- When $N$ unit cubes are glued along $k$ shared faces, the total exposed surface area is $6N - 2k$ (each shared face hides $2$ unit squares).

---

## Worked Examples

### Example 1: Painted-Cube Problem
> *A $5 \times 5 \times 5$ cube is painted red on all six faces and then cut into $125$ unit cubes. How many unit cubes have **exactly two** red faces?*

Unit cubes with exactly two painted faces lie along the $12$ edges of the big cube, excluding the $2$ corner cubes at the ends of each edge. With $n = 5$:
$$\text{Count} = 12(n - 2) = 12(5 - 2) = 12 \times 3 = \mathbf{36}$$

---

### Example 2: Shortest Path on a Cube via Unfolding
> *An ant is at one corner of a $1 \times 1 \times 1$ unit cube and wants to crawl along the surface to the opposite corner. What is the shortest possible distance?*

To reach the opposite corner, the ant must cross at least two faces. Unfold two adjacent $1 \times 1$ faces into a flat $2 \times 1$ rectangle, with the ant at $(0, 0)$ and the opposite corner at $(2, 1)$. The straight-line distance is:
$$d = \sqrt{2^2 + 1^2} = \mathbf{\sqrt{5}}$$

---

### Example 3: Removing a Corner Cube
> *One $1 \times 1 \times 1$ corner cube is removed from a $2 \times 2 \times 2$ cube. What is the surface area of the remaining solid?*

The original $2 \times 2 \times 2$ cube has surface area:
$$SA_{\text{original}} = 6(2^2) = 24$$
Removing one corner cube takes away $3$ outer $1 \times 1$ squares, **but** it exposes $3$ new inner $1 \times 1$ squares at the corner pocket. Because $-3 + 3 = 0$, the surface area does not change:
$$SA_{\text{new}} = \mathbf{24}$$

---

## Quick Tips & Pitfalls
- **Sanity-check painted cubes:** The four counts $8 + 12(n-2) + 6(n-2)^2 + (n-2)^3$ must always sum to $n^3$.
- **Unfold every possible pair of faces:** On a rectangular box with unequal dimensions $l, w, h$, check all three unfoldings: $\sqrt{(l+w)^2 + h^2}$, $\sqrt{(l+h)^2 + w^2}$, and $\sqrt{(w+h)^2 + l^2}$, and pick the smallest.
- **View-from-6-sides trick:** For stacked unit cubes without overhangs or tunnels, you can compute surface area by counting the visible squares from the top, bottom, front, back, left, and right.

---

**Parent Topic:** [3D Geometry](/math_tree/lesson/geom_3d)
