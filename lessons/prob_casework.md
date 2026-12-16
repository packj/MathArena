# Systematic Casework

## Core Idea
When a counting problem has conditions that cannot be handled by a single product formula, **systematic casework** splits the problem into **mutually exclusive** (no overlap) and **exhaustive** (nothing left out) cases, solves each simpler case, and adds the results.

## Key Formulas

### 1. The Partition Principle (Addition Rule)
If a set $S$ is partitioned into disjoint subsets $S_1, S_2, \dots, S_k$ (so every valid outcome belongs to **exactly one** $S_i$), then:
$$|S| = |S_1| + |S_2| + \dots + |S_k|$$

### 2. Choosing the Best Casework Variable
Pick the variable or feature with the **fewest possible values** or the **tightest constraints** (such as the largest side of a triangle, the leading digit, or the exact count of a special item).

### 3. Casework vs. Complementary Counting
- Use **casework** when there are only $2$–$4$ clean cases.
- Switch to **complementary counting** ($\text{Total} - \text{Unwanted}$) if the "at least" condition has many cases while its opposite has only $1$ or $2$.

---

## Worked Examples

### Example 1: Digit-Sum Casework
> *How many $3$-digit positive integers have a digit sum equal to $4$?*

Let the $3$-digit integer be $\overline{abc}$ with $a \ge 1$ and $a + b + c = 4$. Split into cases by the leading digit $a \in \{1, 2, 3, 4\}$:
- **$a = 1$** ($b + c = 3$): $(0,3),\ (1,2),\ (2,1),\ (3,0) \implies 4$ numbers.
- **$a = 2$** ($b + c = 2$): $(0,2),\ (1,1),\ (2,0) \implies 3$ numbers.
- **$a = 3$** ($b + c = 1$): $(0,1),\ (1,0) \implies 2$ numbers.
- **$a = 4$** ($b + c = 0$): $(0,0) \implies 1$ number.

Add the disjoint cases:
$$4 + 3 + 2 + 1 = \mathbf{10}$$

---

### Example 2: Counting Triangles by Largest Side
> *How many non-congruent triangles have integer side lengths and perimeter $12$?*

Order the sides $1 \le a \le b \le c$ with $a + b + c = 12$. By the triangle inequality, $a + b > c$, which means $12 - c > c \implies c < 6$, so $c \le 5$. Also, since $c$ is the largest side, $3c \ge a + b + c = 12 \implies c \ge 4$. Thus $c$ can only be $4$ or $5$:
- **$c = 4$:** $a + b = 8$ with $a \le b \le 4 \implies (4, 4, 4)$ — $1$ triangle.
- **$c = 5$:** $a + b = 7$ with $a \le b \le 5 \implies (2, 5, 5)$ and $(3, 4, 5)$ — $2$ triangles. *(Note: $(1, 6, 5)$ is invalid because $b > c$.)*

Total non-congruent triangles:
$$1 + 2 = \mathbf{3}$$

---

### Example 3: Committee Selection with "At Least"
> *A club has $5$ sophomores and $4$ juniors. How many $4$-person committees can be formed that include at least $3$ sophomores?*

Split by the exact number of sophomores ($3$ or $4$):
- **Case 1 ($3$ sophomores, $1$ junior):** $\binom{5}{3}\binom{4}{1} = 10 \times 4 = 40$.
- **Case 2 ($4$ sophomores, $0$ juniors):** $\binom{5}{4}\binom{4}{0} = 5 \times 1 = 5$.

Add the two cases:
$$40 + 5 = \mathbf{45}$$

---

## Quick Tips & Pitfalls
- **Check for overlap:** Before adding your cases, verify that no outcome can appear in two different cases (e.g., "at least 1 boy" and "at least 1 girl" overlap! Use "exactly $k$ boys" instead).
- **Check boundary cases:** Don't forget extreme cases like $0$ of one type (Case 2 in Example 3) or equilateral triangles (Case $c = 4$ in Example 2).
- **Spot patterns in small cases:** In Example 1, the counts $4, 3, 2, 1$ form an arithmetic progression—a great sanity check that you didn't miss a pair.

---

**Parent Topic:** [Advanced Counting](/math_tree/lesson/prob_advanced_counting)
