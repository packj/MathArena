# Permutations & Arrangements with Repetition

## Core Idea
A **permutation** counts ordered arrangements. When all items are distinct, you multiply decreasing choices; when some items are identical (like repeated letters in a word or identical steps on a grid), divide by the factorials of the repeated counts to remove overcounting.

## Key Formulas

### 1. Permutations of Distinct Objects
- **All $n$ objects:** $n! = n(n-1)(n-2)\cdots 1$, with $0! = 1$.
- **$r$ objects chosen from $n$ ($nPr$):**
  $$P(n, r) = \frac{n!}{(n - r)!} = n(n-1)\cdots(n - r + 1)$$

### 2. Permutations with Repetition (Indistinguishable Objects)
If you have $n$ total objects made up of groups of identical items of sizes $k_1, k_2, \dots, k_m$ (where $k_1 + k_2 + \dots + k_m = n$), the number of distinct arrangements is:
$$\frac{n!}{k_1!\,k_2!\cdots k_m!}$$
*(Think of `MISSISSIPPI`: $11$ letters with $4$ I's, $4$ S's, $2$ P's, $1$ M $\implies \frac{11!}{4!\,4!\,2!\,1!}$.)*

### 3. Grid Paths as Word Permutations
Walking from $(0, 0)$ to $(a, b)$ using only Right ($R$) and Up ($U$) steps is the same as arranging $a$ $R$'s and $b$ $U$'s:
$$\frac{(a + b)!}{a!\,b!} = \binom{a + b}{a}$$

---

## Worked Examples

### Example 1: Ordered Selection ($nPr$)
> *Eight sprinters compete in a $100\text{-meter}$ final. How many different gold-silver-bronze medal podiums are possible?*

Order matters (gold $\ne$ silver $\ne$ bronze), and no sprinter can win two medals:
$$P(8, 3) = 8 \times 7 \times 6 = \mathbf{336}$$

---

### Example 2: Word Arrangements with Repeated Letters
> *How many distinct $6$-letter arrangements can be formed using all the letters of the word `BANANA`?*

Count the total letters and each repeated letter:
- Total letters: $6$.
- Counts: $1$ `B`, $3$ `A`'s, $2$ `N`'s.

Divide $6!$ by the factorials of the repeated counts:
$$\frac{6!}{1!\,3!\,2!} = \frac{720}{1 \times 6 \times 2} = \frac{720}{12} = \mathbf{60}$$

---

### Example 3: Shortest Grid Paths
> *A robot starts at $(0, 0)$ on a coordinate grid and moves to $(5, 3)$ by taking steps of $1$ unit Right or $1$ unit Up. How many distinct paths can it take?*

Every shortest path consists of $5$ Right ($R$) steps and $3$ Up ($U$) steps in some order, for $5 + 3 = 8$ total steps. The number of distinct sequences of five $R$'s and three $U$'s is:
$$\frac{8!}{5!\,3!} = \frac{8 \times 7 \times 6}{3 \times 2 \times 1} = \mathbf{56}$$

---

## Quick Tips & Pitfalls
- **Cancel before multiplying:** When computing $\frac{8!}{5!\,3!}$, cancel $5!$ first to get $\frac{8 \times 7 \times 6}{6} = 56$ instead of computing $40320 / (120 \times 6)$.
- **Permutations vs. combinations:** Use $P(n, r)$ when roles or positions are **different** (gold/silver/bronze, president/VP); use $\binom{n}{r}$ when roles are **identical** (a 3-person committee).
- **Check the sum of counts:** In $\frac{n!}{k_1!\,k_2!\cdots k_m!}$, make sure $k_1 + k_2 + \dots + k_m = n$ so no letter or item is left out.

---

**Parent Topic:** [Arrangements & Selections](/math_tree/lesson/prob_arrangements_sel)
