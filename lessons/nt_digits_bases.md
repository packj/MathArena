# Digits, Place Value & Bases

## Big Picture
Numbers are more than quantities—they are strings of digits written in a chosen base! In base $10$, the position of each digit multiplies it by a power of $10$, which is why reversing digits, swapping digits, or solving letter-for-digit puzzles ("cryptarithms") obeys crisp algebraic rules. Even better, switching to another base like binary (base $2$) or base $8$ reveals how place value really works.

## Core Ideas & Toolkit
- **Expanded Place Value:** A $3$-digit base-$10$ number $\overline{abc}$ is not $a \cdot b \cdot c$; it is:
  $$\overline{abc}_{10} = 100a + 10b + c$$
  Notice how subtracting a $2$-digit number from its reversal always gives a multiple of $9$: $(10b + a) - (10a + b) = 9(b - a)$.
- **Palindromes & Cryptarithms:** Palindromes read the same forward and backward (like $\overline{abba} = 1001a + 110b$, always divisible by $11$). Cryptarithms replace digits with letters—look at **carries** and **last digits** first to pin down letters fast.
- **Base-$b$ Representations:** In base $b$ (where digits run from $0$ to $b - 1$), place values are powers of $b$:
  $$\overline{d_k \dots d_1 d_0}_b = d_k b^k + \dots + d_1 b + d_0$$
  Converting from base $10$ to base $b$ works by repeated division with remainders.

## How It Connects
Suppose the palindrome $\overline{121}_b$ in an unknown base $b$ equals $64$ in base $10$. Writing out **place value** in base $b$ gives $1 \cdot b^2 + 2 \cdot b + 1 = (b + 1)^2 = 64$, so $b + 1 = 8$ and $b = 7$! That's the magic of bases and place value: expanded form turns digit and base puzzles into familiar algebra.

---

## Outline & Navigation
- [Place Value & Digit Manipulation](/math_tree/lesson/nt_place_value_digits) — Turning digit sums, products, and reversed-digit puzzles into algebra.
- [Palindromes & Cryptarithms](/math_tree/lesson/nt_palindromes_crypt) — Solving symmetric number patterns and letter-to-digit arithmetic puzzles.
- [Base-b Representations & Arithmetic](/math_tree/lesson/nt_bases) — Converting between bases, doing base-$b$ arithmetic, and solving for unknown bases.

**Parent Topic:** [Number Theory](/math_tree/lesson/number_theory)
