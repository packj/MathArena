# Circular, Adjacent & Restricted Arrangements

## Core Idea
When arrangements have geometry or spacing rules—like sitting in a circle, keeping friends together, keeping rivals apart, or ensuring nobody matches their own item—you transform the problem using **rotational symmetry**, the **block method**, the **gap method**, or **derangements**.

## Key Formulas

### 1. Circular Permutations
Arranging $n$ distinct objects around a circle (where rotations count as the same arrangement) fixes $1$ object as a reference point and arranges the remaining $n - 1$:
$$(n - 1)!$$
*(If reflections/flips also count as the same—like beads on a necklace—divide by $2$ for $n \ge 3$.)*

### 2. Block Method (Must Be Adjacent) & Gap Method (Cannot Be Adjacent)
- **Block Method (together):** Glue the items that must stay together into $1$ super-block, arrange the blocks, and multiply by the internal arrangements inside each block.
- **Gap Method (separated):** Arrange the *unrestricted* items first to create gaps (for $m$ items in a line, there are $m + 1$ gaps), then place the restricted items into distinct gaps.

### 3. Derangements ($D_n$)
A **derangement** is a permutation of $n$ items where **no item ends up in its original position**:
$$D_n = n!\left(1 - \frac{1}{1!} + \frac{1}{2!} - \frac{1}{3!} + \dots + \frac{(-1)^n}{n!}\right)$$
Small values worth memorizing: $D_1 = 0,\ D_2 = 1,\ D_3 = 2,\ D_4 = 9,\ D_5 = 44$.

---

## Worked Examples

### Example 1: Circular Seating with an Adjacent Pair
> *In how many ways can $6$ friends sit around a circular table if Alice and Bob insist on sitting next to each other?*

Use the **block method** together with circular permutations:
1. Tie Alice and Bob into a single block $\{A, B\}$. Together with the other $4$ friends, there are $5$ objects around the circle, which can be arranged in $(5 - 1)! = 4! = 24$ ways.
2. Within the block, Alice and Bob can sit in $2! = 2$ orders ($AB$ or $BA$).

Multiply:
$$24 \times 2 = \mathbf{48}$$

---

### Example 2: Gap Method (No Two Adjacent)
> *In how many ways can $4$ boys and $3$ girls stand in a line so that no two girls stand next to each other?*

Use the **gap method**:
1. Arrange the $4$ boys first in $4! = 24$ ways.
2. This creates $5$ gaps where a girl can stand (including the ends):
   $$\_\ B\ \_\ B\ \_\ B\ \_\ B\ \_$$
3. Choose $3$ different gaps for the $3$ girls and arrange them in $P(5, 3) = 5 \times 4 \times 3 = 60$ ways.

Multiply:
$$24 \times 60 = \mathbf{1440}$$

---

### Example 3: Derangements (No Fixed Points)
> *Four guests check their $4$ different coats at a restaurant. When leaving, each guest is handed one coat at random. In how many ways can **no** guest receive their own coat?*

We want the number of derangements of $4$ objects, $D_4$:
$$D_4 = 4!\left(1 - 1 + \frac{1}{2!} - \frac{1}{3!} + \frac{1}{4!}\right) = 24\left(\frac{1}{2} - \frac{1}{6} + \frac{1}{24}\right) = 12 - 4 + 1 = \mathbf{9}$$

---

## Quick Tips & Pitfalls
- **Circular + Block:** When $k$ items form a block around a circle of $n$ items, there are $n - k + 1$ blocks total, so $(n - k)!$ circular arrangements of the blocks, times $k!$ internal orders.
- **Line vs. Circle gaps:** $m$ items in a **line** create $m + 1$ gaps; $m$ items in a **circle** create only $m$ gaps.
- **Do NOT use "total minus all-together" for 3+ items:** Subtracting the cases where all $3$ girls are together still leaves cases where *two* girls are together. Use the **gap method** whenever **no two** of $k \ge 3$ items may be adjacent.

---

**Parent Topic:** [Arrangements & Selections](/math_tree/lesson/prob_arrangements_sel)
