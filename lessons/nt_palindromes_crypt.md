# Palindromes & Cryptarithms

## Core Idea
A **palindrome** reads the same forward and backward, which cuts its independent digits in half. A **cryptarithm** replaces digits with letters in an arithmetic equation; tracking **carries**, **leading-digit restrictions** ($\ne 0$), and **units-digit parity/divisibility** narrows the possibilities to a single solution.

## Key Formulas

### 1. Structure of Palindromes
- **2-digit:** $\underline{aa} = 11a$ (always divisible by $11$).
- **3-digit:** $\underline{aba} = 101a + 10b$ ($9 \times 10 = 90$ total).
- **4-digit:** $\underline{abba} = 1001a + 110b = 11(91a + 10b)$ (every even-length base-$10$ palindrome is divisible by $11$).

### 2. Cryptarithm Carry Bounds
- Adding two $k$-digit numbers can produce at most a $(k+1)$-digit number whose leading digit is **$1$** (because $99\dots9 + 99\dots9 < 200\dots0$).
- In any column addition, the carry into the next column is either $0$ or $1$ (for two summands).

### 3. Units-Digit & Divisibility Clues
- Check the **units column** first—it has no incoming carry.
- Use divisibility by $2, 3, 5, 9,$ or $11$ to lock down letters before testing cases.

---

## Worked Examples

### Example 1: Counting Divisible Palindromes
> *How many $4$-digit palindromes are divisible by $15$?*

A $4$-digit palindrome has the form $\underline{abba}$ with $1 \le a \le 9$ and $0 \le b \le 9$. To be divisible by $15$, it must be divisible by both $5$ and $3$:
- **Divisible by $5$:** The units digit $a$ must be $0$ or $5$. Since $a \ne 0$ for a $4$-digit number, $a = 5$.
- **Divisible by $3$:** The digit sum $5 + b + b + 5 = 10 + 2b$ must be a multiple of $3$:
  $$10 + 2b \equiv 1 + 2b \equiv 0 \pmod 3 \implies 2b \equiv 2 \pmod 3 \implies b \equiv 1 \pmod 3$$

The valid digits for $b$ are $1, 4,$ and $7$, giving $5115, 5445,$ and $5775$. So there are $\mathbf{3}$ such palindromes.

---

### Example 2: Addition Cryptarithm
> *In the addition $\underline{AB} + \underline{BA} = \underline{CAC}$, distinct letters represent distinct nonzero digits. What is the three-digit number $\underline{CAC}$?*

Since $\underline{AB} + \underline{BA} \le 98 + 89 = 187 < 200$, the hundreds digit $C$ must be $1$. Also, $\underline{AB} + \underline{BA} = 11(A + B)$ is a multiple of $11$.

For $\underline{1A1}$ to be divisible by $11$, its alternating digit sum must be divisible by $11$:
$$1 - A + 1 = 2 - A \equiv 0 \pmod{11} \implies A = 2$$
Then $\underline{CAC} = \mathbf{121}$. *(Quick check: $11(2 + B) = 121 \implies B = 9$, and $29 + 92 = 121$ with $A=2, B=9, C=1$ all distinct.)*

---

### Example 3: Multiplication Cryptarithm
> *In the multiplication $\underline{AB} \times 6 = \underline{BBB}$, $A$ and $B$ are distinct nonzero digits. What is the two-digit number $\underline{AB}$?*

Write the equation in place-value form, noting $\underline{BBB} = 111B$:
$$6(10A + B) = 111B$$
Divide both sides by $3$:
$$2(10A + B) = 37B \implies 20A + 2B = 37B \implies 20A = 35B \implies 4A = 7B$$
Since $A$ and $B$ are digits from $1$ to $9$ and $\gcd(4, 7) = 1$, $B$ must be a multiple of $4$. If $B = 8$, then $A = 14$ (not a digit). Thus $B = 4$ and $A = 7$.

Checking: $74 \times 6 = 444$. So $\underline{AB} = \mathbf{74}$.

---

## Quick Tips & Pitfalls
- **Every even-length palindrome is a multiple of $11$:** For $\underline{abba}$ or $\underline{abccba}$, the alternating sum of digits cancels to $0$.
- **Distinct letters mean distinct digits:** Always verify at the end that no two different letters were assigned the same digit, and that no leading letter equals $0$.
- **Look for $111 = 3 \times 37$:** Repeated-digit numbers like $\underline{BBB} = 111B$ almost always simplify by factoring out $3$ or $37$.

---

**Parent Topic:** [Digits, Place Value & Bases](/math_tree/lesson/nt_digits_bases)
