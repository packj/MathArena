# Pythagorean Theorem, Triples & Basic Trig

## Core Idea
In any right triangle, the **Pythagorean Theorem** connects the two legs and the hypotenuse: $a^2 + b^2 = c^2$. Memorizing common **Pythagorean triples** (and their scaled multiples) lets you spot missing sides in seconds, while **SOH-CAH-TOA** connects acute angles to side ratios.

## Key Formulas

### 1. Pythagorean Theorem & Converse
In a triangle with sides $a \le b \le c$:
- **Right triangle:** $a^2 + b^2 = c^2$ (where $c$ is the hypotenuse, opposite the $90^\circ$ angle)
- **Acute triangle:** $a^2 + b^2 > c^2$
- **Obtuse triangle:** $a^2 + b^2 < c^2$

### 2. Common Primitive Pythagorean Triples (and Multiples!)
- $(3, 4, 5) \to (6, 8, 10),\ (9, 12, 15),\ (12, 16, 20),\ (15, 20, 25)$
- $(5, 12, 13) \to (10, 24, 26)$
- $(8, 15, 17)$
- $(7, 24, 25)$
- $(9, 40, 41)$

### 3. Basic Right-Triangle Trigonometry (SOH-CAH-TOA)
For an acute angle $\theta$ in a right triangle:
$$\sin\theta = \frac{\text{Opposite}}{\text{Hypotenuse}}, \qquad \cos\theta = \frac{\text{Adjacent}}{\text{Hypotenuse}}, \qquad \tan\theta = \frac{\text{Opposite}}{\text{Adjacent}}$$
And $\sin^2\theta + \cos^2\theta = 1$.

---

## Worked Examples

### Example 1: Scaling a Pythagorean Triple
> *A right triangle has hypotenuse $65$ and one leg of length $25$. What is the length of the other leg?*

Factor out $\gcd(25, 65) = 5$:
$$25 = 5 \cdot 5, \qquad 65 = 5 \cdot 13$$
We recognize the $(5, 12, 13)$ triple scaled by $5$! So the other leg is:
$$5 \cdot 12 = \mathbf{60}$$

---

### Example 2: 3D Pythagorean Theorem (Box Diagonal)
> *What is the length of the space diagonal of a rectangular box with dimensions $3 \times 4 \times 12$?*

Apply the Pythagorean Theorem twice (or use $d = \sqrt{l^2 + w^2 + h^2}$):
- Base diagonal: $\sqrt{3^2 + 4^2} = 5$ (a $3\text{-}4\text{-}5$ triangle).
- Space diagonal: $\sqrt{5^2 + 12^2} = \mathbf{13}$ (a $5\text{-}12\text{-}13$ triangle!).

---

### Example 3: Basic Trigonometry
> *In right triangle $ABC$ with $\angle C = 90^\circ$, $\sin A = \frac{8}{17}$ and $AB = 34$. What is the length of leg $AC$?*

Since $\sin A = \frac{\text{Opposite}}{\text{Hypotenuse}} = \frac{BC}{AB} = \frac{8}{17}$ and $AB = 34$:
$$BC = 34 \cdot \frac{8}{17} = 16$$
Now $(16, AC, 34)$ is $2 \times (8, 15, 17)$, so:
$$AC = 2 \times 15 = \mathbf{30}$$

---

## Quick Tips & Pitfalls
- **Identify which side is the hypotenuse:** A triangle with legs $5$ and $13$ does **not** have third side $12$—the hypotenuse is always the *longest* side, opposite $90^\circ$!
- **Factor out the GCD first:** Before computing $36^2 + 48^2$, notice $36 = 12 \cdot 3$ and $48 = 12 \cdot 4$, so the hypotenuse is immediately $12 \cdot 5 = 60$.
- **Difference of squares saves time:** When finding a leg $b = \sqrt{c^2 - a^2}$, use $c^2 - a^2 = (c - a)(c + a)$—for instance, $\sqrt{41^2 - 9^2} = \sqrt{32 \cdot 50} = \sqrt{1600} = 40$.
