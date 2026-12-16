# Circumference, Arc Length & Sector Area

## Core Idea
Every arc and sector of a circle is simply a **fraction of the whole circle**. If a central angle is $\theta$ degrees (out of $360^\circ$), then the arc length is $\frac{\theta}{360}$ of the circumference, and the sector area is $\frac{\theta}{360}$ of the full circle's area.

## Key Formulas

### 1. Whole Circle (Radius $r$, Diameter $d = 2r$)
- **Circumference:** $C = 2\pi r = \pi d$
- **Area:** $A = \pi r^2$

### 2. Arc Length & Sector Area (Central Angle $\theta$ in Degrees)
- **Arc length:**
  $$L = \frac{\theta}{360^\circ} \cdot 2\pi r$$
- **Sector area:**
  $$A_{\text{sector}} = \frac{\theta}{360^\circ} \cdot \pi r^2 = \frac{1}{2} r L$$

### 3. Circular Segment (Sector Minus Triangle)
The area of the region between a chord and its arc is:
$$A_{\text{segment}} = A_{\text{sector}} - A_{\triangle}$$
*(For a $90^\circ$ sector of radius $r$, $A_{\text{segment}} = \frac{1}{4}\pi r^2 - \frac{1}{2}r^2$.)*

---

## Worked Examples

### Example 1: Finding Arc Length and Sector Area
> *A circle has radius $12$. What is the length of a $60^\circ$ arc, and what is the area of the corresponding sector?*

A $60^\circ$ central angle is $\frac{60}{360} = \frac{1}{6}$ of the full circle:
- **Arc length:** $\frac{1}{6} \cdot 2\pi (12) = \mathbf{4\pi}$
- **Sector area:** $\frac{1}{6} \cdot \pi (12^2) = \frac{144\pi}{6} = \mathbf{24\pi}$

---

### Example 2: Perimeter of a Sector
> *A sector of a circle of radius $9$ has a central angle of $120^\circ$. What is the total perimeter of the sector?*

A $120^\circ$ angle is $\frac{120}{360} = \frac{1}{3}$ of the circle, so the curved arc has length:
$$L = \frac{1}{3} \cdot 2\pi(9) = 6\pi$$
Don't forget the **two straight radii** bounding the sector!
$$\text{Perimeter} = 6\pi + 9 + 9 = \mathbf{18 + 6\pi}$$

---

### Example 3: Shaded Circular Segment
> *In a circle of radius $6$, a central angle of $90^\circ$ cuts off a sector. What is the area of the shaded circular segment between the chord and the arc?*

Subtract the right triangle's area from the quarter-circle's area:
- **Sector area:** $\frac{90}{360} \cdot \pi(6^2) = \frac{1}{4}(36\pi) = 9\pi$
- **Triangle area:** $\frac{1}{2}(6)(6) = 18$

$$A_{\text{segment}} = \mathbf{9\pi - 18}$$

---

## Quick Tips & Pitfalls
- **Radius vs. Diameter:** Always check whether a problem gives $r$ or $d$ before using $\pi r^2$—a common trap is plugging the diameter directly into $\pi r^2$!
- **Perimeter of a sector includes two radii:** The *arc length* is just the curved edge, whereas the *perimeter of a sector* is $\text{arc length} + 2r$.
- **Keep $\pi$ exact unless told otherwise:** Leave answers in terms of $\pi$ (like $9\pi - 18$) rather than approximating $\pi \approx 3.14$.

---

**Parent Topic:** [Circles](/math_tree/lesson/geom_circles)
