# Pyramids, Cones & Spheres

## Core Idea
Pyramids and cones taper to a single apex, which cuts their volume to **one-third** of the corresponding prism or cylinder. Spheres have no flat faces, and their surface area and volume depend solely on the radius $r$.

## Key Formulas

### 1. Pyramids
For a pyramid with base area $B$ and perpendicular height $h$:
- **Volume:** $V = \frac{1}{3}Bh$
- **Regular pyramid surface area** (with base perimeter $P$ and slant height $l$):
  $$SA = B + \frac{1}{2}Pl$$

### 2. Cones & Frustums
For a right circular cone with base radius $r$, height $h$, and slant height $l = \sqrt{r^2 + h^2}$:
- **Volume:** $V = \frac{1}{3}\pi r^2 h$
- **Total Surface Area:** $SA = \pi r^2 + \pi r l$
- **Frustum** (sliced parallel to the base): Treat it as **(big cone/pyramid) $-$ (removed top cone/pyramid)**, using similarity scaling ($k^3$ for volume).

### 3. Spheres & Hemispheres
For a sphere of radius $r$:
- **Volume:** $V = \frac{4}{3}\pi r^3$
- **Surface Area:** $SA = 4\pi r^2$
- **Solid hemisphere:** Volume $V = \frac{2}{3}\pi r^3$; Total Surface Area $SA = 2\pi r^2 + \pi r^2 = 3\pi r^2$ *(don't forget the flat circular base!)*.

---

## Worked Examples

### Example 1: Surface Area of a Square Pyramid
> *A right square pyramid has base side length $10$ and height $12$. Find its total surface area.*

The base is a $10 \times 10$ square, so $B = 10^2 = 100$ and perimeter $P = 4(10) = 40$.
The distance from the center of the square to the midpoint of a side is $\frac{10}{2} = 5$. Together with the height $12$, this forms a right triangle whose hypotenuse is the slant height $l$:
$$l = \sqrt{5^2 + 12^2} = \sqrt{169} = 13$$
Add the base area and the lateral area:
$$SA = B + \frac{1}{2}Pl = 100 + \frac{1}{2}(40)(13) = 100 + 260 = \mathbf{360}$$

---

### Example 2: Frustum Volume via Similarity
> *A cone of radius $6$ and height $8$ is sliced parallel to its base at height $4$, removing the top cone. Find the volume of the remaining frustum.*

The volume of the full cone is:
$$V_{\text{big}} = \frac{1}{3}\pi(6^2)(8) = 96\pi$$
The removed top cone has height $8 - 4 = 4$, so it is similar to the full cone with linear scale factor $k = \frac{4}{8} = \frac{1}{2}$. Volume scales by $k^3 = \left(\frac{1}{2}\right)^3 = \frac{1}{8}$:
$$V_{\text{top}} = \frac{1}{8}(96\pi) = 12\pi$$
Subtract the top cone from the full cone:
$$V_{\text{frustum}} = 96\pi - 12\pi = \mathbf{84\pi}$$

---

### Example 3: Total Surface Area of a Solid Hemisphere
> *A solid hemisphere has radius $3$. Find its total surface area.*

A solid hemisphere has two parts:
- **Curved dome** (half of a sphere): $\frac{1}{2}(4\pi r^2) = 2\pi(3^2) = 18\pi$.
- **Flat circular base:** $\pi r^2 = \pi(3^2) = 9\pi$.

Adding both parts gives:
$$SA = 18\pi + 9\pi = \mathbf{27\pi}$$

---

## Quick Tips & Pitfalls
- **Height $h$ vs. slant height $l$:** Volume always uses the perpendicular height $h$; lateral surface area of a cone or regular pyramid always uses the slant height $l$.
- **Don't forget $\frac{1}{3}$:** Pyramids and cones always have the $\frac{1}{3}$ factor compared to prisms and cylinders.
- **Solid hemisphere base:** A hollow hemispherical bowl has $SA = 2\pi r^2$, whereas a *solid* hemisphere includes the flat disk and has $SA = 3\pi r^2$.

---

**Parent Topic:** [3D Geometry](/math_tree/lesson/geom_3d)
