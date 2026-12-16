# Base-b Representations & Arithmetic

## Core Idea
Base $b$ works identically to base $10$, except each place value is a power of $b$ instead of a power of $10$, and every digit must satisfy $0 \le d < b$. Expanding a number as a polynomial in $b$ lets you convert between bases, do column arithmetic with carries of $b$, and solve for an unknown base $b$.

## Key Formulas

### 1. Base-$b$ Place Value
For digits $0 \le d_i < b$ with $d_k \ne 0$:
$$(d_k d_{k-1} \dots d_1 d_0)_b = d_k b^k + d_{k-1} b^{k-1} + \dots + d_1 b + d_0$$

### 2. Converting from Base $10$ to Base $b$
Repeatedly divide the number by $b$ and record the remainders. Reading the remainders from **last to first** gives the base-$b$ representation.

### 3. Base-$b$ Arithmetic & Divisibility
- **Addition/Subtraction:** Carry or borrow in groups of **$b$** (not $10$).
- **Divisibility by $b - 1$:** Just like mod $9$ in base $10$, $(d_k \dots d_0)_b \equiv d_k + \dots + d_0 \pmod{b - 1}$.

---

## Worked Examples

### Example 1: Converting Between Two Non-Ten Bases
> *Convert $352_7$ to base $5$.*

First convert $352_7$ to base $10$:
$$352_7 = 3(7^2) + 5(7) + 2 = 3(49) + 35 + 2 = 147 + 35 + 2 = 184_{10}$$
Now repeatedly divide $184$ by $5$:
- $184 \div 5 = 36$ remainder $4$
- $36 \div 5 = 7$ remainder $1$
- $7 \div 5 = 1$ remainder $2$
- $1 \div 5 = 0$ remainder $1$

Reading the remainders from bottom to top gives $\mathbf{1214_5}$.

---

### Example 2: Addition in Base $6$
> *Compute $45_6 + 34_6$ in base $6$.*

Add column by column from right to left, carrying every group of $6$:
- **Units column:** $5 + 4 = 9 = 1 \cdot 6 + 3$, so write $3$ and carry $1$.
- **Sixes column:** $1 + 4 + 3 = 8 = 1 \cdot 6 + 2$, so write $2$ and carry $1$ to the $6^2$ place.

Thus $45_6 + 34_6 = \mathbf{123_6}$.

---

### Example 3: Finding an Unknown Base
> *If $24_b + 35_b = 61_b$, what is the base $b$?*

Expand both sides in powers of $b$:
$$(2b + 4) + (3b + 5) = 6b + 1$$
Simplify and solve for $b$:
$$5b + 9 = 6b + 1 \implies b = 8$$
Check that every digit in the equation ($1, 2, 3, 4, 5, 6$) is strictly less than $8$—they all are! So $b = \mathbf{8}$.

---

## Quick Tips & Pitfalls
- **Digit bound check:** In base $b$, every digit must be $< b$. If an equation gives $b = 5$ but a digit $6$ appears, that solution is invalid.
- **Read remainders bottom-to-top:** When converting from base $10$ to base $b$, the *first* remainder is the units digit (rightmost) and the *last* remainder is the leading digit (leftmost).
- **Use base $10$ as a bridge** when converting between two unfamiliar bases (e.g., base $7 \to$ base $10 \to$ base $5$), unless one base is a power of the other (like base $2$ and base $8$).

---

**Parent Topic:** [Digits, Place Value & Bases](/math_tree/lesson/nt_digits_bases)
