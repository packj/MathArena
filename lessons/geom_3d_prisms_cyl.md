# Prisms & Cylinders (Volume & Surface Area)

## Core Idea
Prisms and cylinders are uniform 3D solids formed by extruding a flat base straight up to a congruent top. Their volume is always **base area $\times$ height**, and their lateral surface area is simply the **base perimeter $\times$ height** (imagine unrolling the side into a single flat rectangle).

## Key Formulas

### 1. Cubes & Rectangular Prisms
For a rectangular prism with length $l$, width $w$, and height $h$:
- **Volume:** $V = lwh$ *(for a cube of side $s$: $V = s^3$)*
- **Surface Area:** $SA = 2(lw + lh + wh)$ *(for a cube: $SA = 6s^2$)*
- **Space Diagonal** (corner-to-opposite-corner):
  $$d = \sqrt{l^2 + w^2 + h^2}$$

### 2. General Right Prisms
For any right prism with base area $B$, base perimeter $P$, and height $h$:
- **Volume:** $V = Bh$
- **Total Surface Area:** $SA = 2B + Ph$ *(two bases plus the lateral faces)*

### 3. Right Circular Cylinders
For a cylinder with base radius $r$ and height $h$:
- **Volume:** $V = \pi r^2 h$
- **Total Surface Area:** $SA = 2\pi r^2 + 2\pi r h$

---

## Worked Examples

### Example 1: Space Diagonal of a Rectangular Box
> *A rectangular box has dimensions $3$, $4$, and $12$. Find the length of its space diagonal.*

Apply the 3D Pythagorean theorem:
$$d = \sqrt{3^2 + 4^2 + 12^2} = \sqrt{9 + 16 + 144} = \sqrt{169} = \mathbf{13}$$

---

### Example 2: Surface Area of a Triangular Prism
> *A right triangular prism has height $10$, and its base is a right triangle with legs $6$ and $8$. Find its total surface area.*

First find the base area $B$:
$$B = \frac{1}{2}(6)(8) = 24$$
The hypotenuse of the right-triangle base is $\sqrt{6^2 + 8^2} = 10$, so the base perimeter is:
$$P = 6 + 8 + 10 = 24$$
Combine the two bases and the lateral area $Ph$:
$$SA = 2B + Ph = 2(24) + 24(10) = 48 + 240 = \mathbf{288}$$

---

### Example 3: Volume Conservation in Cylinders
> *A cylindrical tank of radius $4$ contains water to a depth of $9$. If all the water is poured into a wider cylindrical tank of radius $6$, what is the new depth of the water?*

The volume of water stays constant:
$$V = \pi(4^2)(9) = 144\pi$$
In the tank of radius $6$, let the new depth be $h$:
$$\pi(6^2)h = 144\pi \implies 36h = 144 \implies h = \mathbf{4}$$

---

## Quick Tips & Pitfalls
- **Radius vs. diameter:** Always halve the diameter before computing $\pi r^2 h$.
- **Open-top containers:** For an open box or open-top cylindrical cup, include only **one** base ($B + Ph$ or $\pi r^2 + 2\pi r h$) instead of two.
- **Volume scaling:** Doubling the radius of a cylinder multiplies its volume by $2^2 = 4$, not $2$.

---

**Parent Topic:** [3D Geometry](/math_tree/lesson/geom_3d)
