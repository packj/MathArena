# Complementary Counting & Inclusion-Exclusion (PIE)

## Core Idea
When counting outcomes with "at least one" or messy restrictions, counting directly often splits into many cases. **Complementary counting** flips the problem around by subtracting the *unwanted* outcomes from the total. When conditions overlap, the **Principle of Inclusion-Exclusion (PIE)** prevents double-counting by alternately adding and subtracting intersections.

## Key Formulas

### 1. Complementary Counting
If $U$ is the set of all possible outcomes and $A$ is the set of desired outcomes:
$$|A| = |U| - |A^c|$$
Use this whenever the complement $A^c$ ("none", "at least one fails", "all different" $\leftrightarrow$ "at least one match") is much simpler to count than $A$.

### 2. Inclusion-Exclusion for Two Sets
$$|A \cup B| = |A| + |B| - |A \cap B|$$

### 3. Inclusion-Exclusion for Three Sets
$$|A \cup B \cup C| = |A| + |B| + |C| - |A \cap B| - |A \cap C| - |B \cap C| + |A \cap B \cap C|$$
Notice the alternating signs: $+1$ for single sets, $-1$ for pairs, $+1$ for triples.

---

## Worked Examples

### Example 1: Complementary Counting ("At Least One")
> *How many $4$-digit positive integers contain at least one digit equal to $5$?*

Count the total number of $4$-digit integers ($1000$ to $9999$):
- Leading digit: $9$ choices ($1\text{–}9$); remaining three digits: $10$ choices each ($0\text{–}9$).
- Total $= 9 \times 10 \times 10 \times 10 = 9000$.

Now count the complement—$4$-digit integers with **no** $5$'s:
- Leading digit: $8$ choices ($1\text{–}9$ excluding $5$).
- Other three digits: $9$ choices each ($0\text{–}9$ excluding $5$).
- No-$5$ count $= 8 \times 9^3 = 8 \times 729 = 5832$.

Subtract from the total:
$$9000 - 5832 = \mathbf{3168}$$

---

### Example 2: Two-Set PIE
> *How many integers from $1$ to $100$ inclusive are divisible by $2$ or $3$?*

Let $A$ be multiples of $2$ and $B$ be multiples of $3$ in $\{1, 2, \dots, 100\}$:
- $|A| = \lfloor 100 / 2 \rfloor = 50$
- $|B| = \lfloor 100 / 3 \rfloor = 33$
- $|A \cap B|$ (multiples of $\text{lcm}(2, 3) = 6$) $= \lfloor 100 / 6 \rfloor = 16$

By Inclusion-Exclusion:
$$|A \cup B| = 50 + 33 - 16 = \mathbf{67}$$

---

### Example 3: Three-Set PIE with Complementary Counting
> *How many integers from $1$ to $120$ inclusive are relatively prime to $30$?*

An integer is relatively prime to $30 = 2 \cdot 3 \cdot 5$ if and only if it is divisible by **none** of $2, 3, 5$. Let $A, B, C$ be the multiples of $2, 3, 5$ in $\{1, \dots, 120\}$:
- Singles: $|A| = 60$, $|B| = 40$, $|C| = 24$ (sum $= 124$)
- Pairs: $|A \cap B| = \lfloor 120/6 \rfloor = 20$, $|A \cap C| = \lfloor 120/10 \rfloor = 12$, $|B \cap C| = \lfloor 120/15 \rfloor = 8$ (sum $= 40$)
- Triple: $|A \cap B \cap C| = \lfloor 120/30 \rfloor = 4$

Count divisible by at least one of $2, 3, 5$:
$$|A \cup B \cup C| = 124 - 40 + 4 = 88$$
Subtract from $120$ to get those divisible by **none** of $2, 3, 5$:
$$120 - 88 = \mathbf{32}$$

---

## Quick Tips & Pitfalls
- **Spot the "at least one" signal:** Phrases like *at least one*, *not all*, or *no two adjacent* are strong clues that complementary counting will save several cases.
- **Check the complement carefully:** The opposite of "all digits are even" is "**at least one** digit is odd," *not* "all digits are odd."
- **Use LCM for intersections:** When applying PIE to divisibility, the intersection of "multiples of $a$" and "multiples of $b$" is multiples of $\text{lcm}(a, b)$, not always $a \cdot b$!

---

**Parent Topic:** [Advanced Counting](/math_tree/lesson/prob_advanced_counting)
