# Composite Shapes & Shaded Regions

## Core Idea
Irregular or shaded regions rarely have their own named formula. Instead, express them by **adding** simple pieces together, **subtracting** unshaded cutouts from a larger bounding shape, or **correcting for overlaps** with Inclusion-Exclusion.

## Key Formulas

### 1. Subtraction & Decomposition
- **Cutout method:** $A_{\text{shaded}} = A_{\text{outer}} - A_{\text{unshaded}}$.
- **Rearrangement:** Congruent curved or triangular pieces can often be shifted or rotated to combine into a full circle, semicircle, or rectangle.

### 2. Circular Sectors, Arcs & Segments
For a circle of radius $r$ and a central angle $\theta$ (in degrees):
- **Arc length:** $L = \frac{\theta}{360^\circ} \cdot 2\pi r$
- **Sector area:** $A_{\text{sector}} = \frac{\theta}{360^\circ} \cdot \pi r^2$
- **Circular segment** (region between a chord and its arc):
  $$A_{\text{segment}} = A_{\text{sector}} - A_{\text{triangle}}$$

### 3. Overlapping Regions (Inclusion-Exclusion)
When two shapes $A$ and $B$ overlap inside a region:
$$\text{Area}(A \cup B) = \text{Area}(A) + \text{Area}(B) - \text{Area}(A \cap B)$$
Rearranging gives $\text{Area}(A \cap B) = \text{Area}(A) + \text{Area}(B) - \text{Area}(A \cup B)$.

---

## Worked Examples

### Example 1: Square Minus Four Quarter-Circles
> *Four quarter-circles of radius $3$ are centered at the four corners of a $6 \times 6$ square. Find the area of the region inside the square and outside all four quarter-circles.*

The area of the $6 \times 6$ square is:
$$A_{\text{square}} = 6^2 = 36$$
Since $3 + 3 = 6$, the quarter-circles touch at the midpoints of the sides without overlapping. Together, four quarter-circles of radius $3$ form **one complete circle** of radius $3$:
$$A_{\text{circles}} = 4 \times \frac{1}{4}\pi(3^2) = 9\pi$$
Subtracting the unshaded quarter-circles from the square gives:
$$A_{\text{shaded}} = \mathbf{36 - 9\pi}$$

---

### Example 2: Overlapping Lens in a Square
> *In a square of side length $4$, two quarter-circles of radius $4$ are drawn centered at opposite corners. Find the area of the overlapping lens-shaped region.*

Each quarter-circle has radius $4$, so its area is:
$$A_{\text{quarter}} = \frac{1}{4}\pi(4^2) = 4\pi$$
Together, the two quarter-circles completely cover the square ($4^2 = 16$), while counting the overlapping lens twice. By Inclusion-Exclusion:
$$A_{\text{overlap}} = A_{\text{quarter 1}} + A_{\text{quarter 2}} - A_{\text{square}} = 4\pi + 4\pi - 16 = \mathbf{8\pi - 16}$$

---

### Example 3: Area of a Circular Segment
> *A circular sector has radius $6$ and central angle $90^\circ$. Find the area of the circular segment between the chord connecting its endpoints and the arc.*

The $90^\circ$ sector is one-quarter of a circle of radius $6$:
$$A_{\text{sector}} = \frac{90^\circ}{360^\circ}\pi(6^2) = 9\pi$$
The triangle formed by the two radii and the chord is an isosceles right triangle with legs $6$ and $6$:
$$A_{\text{triangle}} = \frac{1}{2}(6)(6) = 18$$
Subtract the triangle from the sector:
$$A_{\text{segment}} = \mathbf{9\pi - 18}$$

---

## Quick Tips & Pitfalls
- **Combine partial circles first:** Two semicircles of the same radius make $1$ circle; four $90^\circ$ sectors make $1$ circle; six $60^\circ$ sectors make $1$ circle.
- **Check for overlaps:** Before adding areas of cutouts, verify they don't overlap—if they do, use Inclusion-Exclusion.
- **Keep $\pi$ exact:** Unless a problem asks for a decimal approximation, leave final answers in exact form like $36 - 9\pi$.

---

**Parent Topic:** [Area, Perimeter & Dissection](/math_tree/lesson/geom_area_perimeter)
