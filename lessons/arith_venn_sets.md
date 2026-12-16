# Venn Diagrams & Set Counting

## Core Idea
When people or objects belong to overlapping groups, simply adding the group sizes counts the overlap multiple times. A **Venn diagram** lets you label each distinct region from the **inside out** (starting with the overlap), or use the two-set / three-set counting formulas to balance totals cleanly.

## Key Formulas

### 1. Two-Set Formula
For any two sets $A$ and $B$:
$$|A \cup B| = |A| + |B| - |A \cap B|$$
If there is a total universe $U$ of elements (some of which may be in **neither** $A$ nor $B$):
$$|U| = |A| + |B| - |A \cap B| + |\text{neither}|$$

### 2. "Only A" vs. "In A"
- **In $A$:** includes both "only $A$" and "$A \cap B$".
- **Only $A$:** $|A| - |A \cap B|$.
- **In exactly one of $A$ or $B$:** $|A| + |B| - 2|A \cap B|$.

### 3. Three-Set Inside-Out Strategy
When given a 3-set Venn diagram:
1. Always fill in the **center** ($A \cap B \cap C$) first.
2. Next fill in the **two-way overlaps only** by subtracting the center.
3. Finally fill in the **single-set only** regions by subtracting all overlaps inside that circle.

---

## Worked Examples

### Example 1: Finding the Overlap
> *In a class of $30$ students, $18$ play soccer, $15$ play basketball, and $4$ play neither sport. How many students play both soccer and basketball?*

First find how many play at least one sport: $30 - 4 = 26$.
Now apply the two-set formula:
$$26 = 18 + 15 - |\text{both}| \implies |\text{both}| = 33 - 26 = \mathbf{7}$$

---

### Example 2: "Exactly One" Sport
> *In a club of $40$ members, $24$ speak Spanish, $19$ speak French, and $9$ speak both languages. How many members speak **exactly one** of these two languages?*

Find each "only" region:
- Spanish only: $24 - 9 = 15$
- French only: $19 - 9 = 10$

Total speaking exactly one language:
$$15 + 10 = \mathbf{25}$$

---

### Example 3: Three-Set Venn Diagram (Inside Out)
> *Among $50$ students surveyed about pets: $25$ have a dog, $22$ have a cat, and $15$ have a bird. Also, $9$ have both a dog and a cat, $6$ have both a dog and a bird, $5$ have both a cat and a bird, and $3$ have all three. How many students have **none** of these three pets?*

Use Inclusion-Exclusion to find how many have at least one pet:
$$|\text{at least one}| = (25 + 22 + 15) - (9 + 6 + 5) + 3 = 62 - 20 + 3 = 45$$
Subtract from the $50$ students:
$$\text{None} = 50 - 45 = \mathbf{5}$$

---

## Quick Tips & Pitfalls
- **"Both" vs. "only both":** In three-set problems, "$9$ have a dog and a cat" almost always includes the $3$ who have all three—so "dog and cat *only*" is $9 - 3 = 6$.
- **Don't forget the "neither" group:** Always check whether every element in the total must belong to at least one circle, or if some elements lie outside all circles.
- **Check your regions sum to the total:** After filling a Venn diagram from the inside out, add all regions (plus "neither") to verify they equal the given total.

---

**Parent Topic:** [Logic & Set Puzzles](/math_tree/lesson/arith_logic_sets)
