# Divisibility Rules & Digit Tests

## Core Idea
You can test whether a huge integer is divisible by small numbers without doing long division—just by inspecting its **last digits**, its **digit sum**, or its **alternating digit sum**. These rules come directly from powers of $10$ modulo $2, 3, 4, 5, 8, 9, 11$.

## Key Formulas

### 1. Last-Digit Rules (Powers of $2$ and $5$)
- **Divisible by $2$ (or $5$):** Last digit is divisible by $2$ (or $5$).
- **Divisible by $4$ (or $25$):** Last **$2$** digits form a number divisible by $4$ (or $25$).
- **Divisible by $8$:** Last **$3$** digits form a number divisible by $8$.

### 2. Digit-Sum Rules ($3$ and $9$)
- **Divisible by $3$:** Sum of the digits is divisible by $3$.
- **Divisible by $9$:** Sum of the digits is divisible by $9$.
*(Moreover, a number and its digit sum always leave the **exact same remainder** when divided by $3$ or $9$!)*

### 3. Alternating Digit-Sum Rule ($11$)
- **Divisible by $11$:** Take the alternating sum of the digits (add every other digit, subtract the rest):
  $$d_0 - d_1 + d_2 - d_3 + \dots$$
  The number is divisible by $11$ if and only if this alternating sum is divisible by $11$ (including $0$).

### 4. Composite Divisors (Coprime Factors)
To test divisibility by a composite number like $6, 12, 15, 18, 36, 45, 72$, break it into **relatively prime** factors:
- $6 \iff 2 \text{ and } 3$
- $12 \iff 3 \text{ and } 4$
- $36 \iff 4 \text{ and } 9$
- $72 \iff 8 \text{ and } 9$

---

## Worked Examples

### Example 1: Missing Digit for Divisibility by $9$
> *The $5$-digit number $47A25$ is divisible by $9$. What is the digit $A$?*

Sum the digits:
$$4 + 7 + A + 2 + 5 = 18 + A$$
Since $18 + A$ must be a multiple of $9$ and $A \in \{0, 1, \dots, 9\}$, $A$ can be $\mathbf{0}$ or $\mathbf{9}$. *(If the problem asks for a nonzero digit or the largest such digit, pick $9$.)*

---

### Example 2: Divisibility by $72$
> *Find the digits $A$ and $B$ if the $6$-digit number $A3891B$ is divisible by $72$.*

Since $72 = 8 \times 9$ and $\gcd(8, 9) = 1$, the number must be divisible by both $8$ and $9$:
1. **Test $8$ first** (uses only the last $3$ digits, $91B$):
   Divide $91B$ by $8$: $910 = 8 \times 113 + 6$, so $91B = 8 \times 113 + (60 + B)$? Wait—check $912$: $8 \times 114 = 912$. So $B = \mathbf{2}$ is the only digit making $91B$ divisible by $8$.
2. **Test $9$ next** (sum of all digits with $B = 2$):
   $$A + 3 + 8 + 9 + 1 + 2 = A + 23$$
   The next multiple of $9$ after $23$ is $27$, so $A = 27 - 23 = \mathbf{4}$.

Thus $A = 4$ and $B = 2$.

---

### Example 3: Divisibility by $11$
> *What digit $D$ makes $5D724$ divisible by $11$?*

Compute the alternating sum from right to left (or left to right):
$$5 - D + 7 - 2 + 4 = 14 - D$$
For $14 - D$ to be a multiple of $11$ (with $0 \le D \le 9$), we need $14 - D = 11$, so $D = \mathbf{3}$.

---

## Quick Tips & Pitfalls
- **Only split into *coprime* factors:** Divisibility by $4$ and $6$ does **not** guarantee divisibility by $24$ (for example, $12$ is divisible by $4$ and $6$, not $24$). Use $3$ and $8$ instead!
- **Start with last-digit rules:** When solving for multiple unknown digits (like $36 = 4 \times 9$ or $45 = 5 \times 9$), always apply the last-digit rule ($4, 5, 8$) first to pin down the units digit, then use the digit-sum rule ($3, 9$).
- **Zero is divisible by everything (except $0$):** When checking the alternating sum for $11$, $0$ counts as a multiple of $11$!

---

**Parent Topic:** [Divisibility, Factors & Multiples](/math_tree/lesson/nt_div_factors)
