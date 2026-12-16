# Place Value & Digit Manipulation

## Core Idea
In base $10$, a multi-digit number is just a polynomial in $10$ whose coefficients are digits from $0$ to $9$. Writing $\underline{ab} = 10a + b$ or $\underline{abc} = 100a + 10b + c$ turns word problems about reversed digits, digit sums, and digit products into clean algebraic equations bounded by $0 \le d \le 9$.

## Key Formulas

### 1. Place-Value Expansion
- **2-digit number:** $\underline{ab} = 10a + b$ with $1 \le a \le 9$ and $0 \le b \le 9$.
- **3-digit number:** $\underline{abc} = 100a + 10b + c$ with $1 \le a \le 9$ and $0 \le b, c \le 9$.

### 2. Digit Reversal Identities
- **2-digit sum & difference:**
  $$\underline{ab} + \underline{ba} = 11(a + b), \qquad \underline{ab} - \underline{ba} = 9(a - b)$$
- **3-digit difference:**
  $$\underline{abc} - \underline{cba} = 99(a - c)$$

### 3. Modulo $9$ and $11$ Digit Tests
- **Mod $9$:** Every number is congruent to the sum of its digits modulo $9$, so $N - S(N)$ is always divisible by $9$.
- **Mod $11$:** $\underline{d_k \dots d_1 d_0} \equiv d_0 - d_1 + d_2 - \dots \pmod{11}$.

---

## Worked Examples

### Example 1: Reversed Digits
> *A two-digit number is $27$ greater than the number formed by reversing its digits. If the sum of its digits is $11$, what is the original number?*

Let the original number be $10a + b$. Its reversal is $10b + a$, so:
$$(10a + b) - (10b + a) = 27 \implies 9(a - b) = 27 \implies a - b = 3$$
We are also given $a + b = 11$. Adding the two equations gives:
$$2a = 14 \implies a = 7 \implies b = 4$$
The original number is $\mathbf{74}$.

---

### Example 2: Place-Value & Digit-Product Equation
> *A two-digit positive integer equals twice the product of its digits. What is the integer?*

Write the number as $10a + b$ with $1 \le a \le 9$ and $0 \le b \le 9$:
$$10a + b = 2ab \implies b(2a - 1) = 10a$$
Notice that $\gcd(2a - 1, a) = 1$ (since $2a - (2a - 1) = 1$), so $2a - 1$ must divide $10$. Because $2a - 1$ is positive and odd, the only odd divisors of $10$ are $1$ and $5$:
- If $2a - 1 = 1$, then $a = 1$ and $b = 10$, which is not a single digit.
- If $2a - 1 = 5$, then $a = 3$ and $5b = 30 \implies b = 6$.

Checking $36$: $2 \times 3 \times 6 = 36$. So the integer is $\mathbf{36}$.

---

### Example 3: Missing Digits & Divisibility by $9$
> *When the three-digit number $\underline{4A7}$ is added to $326$, the result is the three-digit number $\underline{7B3}$. If $\underline{7B3}$ is divisible by $9$, what is $A + B$?*

First use the divisibility rule for $9$ on $\underline{7B3}$:
$$7 + B + 3 = 10 + B \text{ is divisible by } 9 \implies B = 8$$
Now perform the addition $\underline{4A7} + 326 = 783$:
$$783 - 326 = 457$$
Matching digits with $\underline{4A7}$ gives $A = 5$. Therefore:
$$A + B = 5 + 8 = \mathbf{13}$$

---

## Quick Tips & Pitfalls
- **Leading digits can't be $0$:** For a $k$-digit number, the leftmost digit is always between $1$ and $9$, while other digits can be $0$.
- **Watch for carries in digit addition:** When adding $\underline{4A7} + 326$, the units column $7 + 6 = 13$ sends a carry of $1$ into the tens column.
- **Use divisibility by $9$ or $11$ early:** Whenever digits are permuted or reversed, their difference is automatically a multiple of $9$.

---

**Parent Topic:** [Digits, Place Value & Bases](/math_tree/lesson/nt_digits_bases)
