# Age, Coin & Number-Relation Problems

## Core Idea
Classic age, coin, and digit problems all translate directly into a single linear equation once you choose **one clear variable** and express every other quantity in terms of it. The key is keeping units consistent (e.g., all in cents, all in years from *now*) and writing two-digit numbers using place value ($10t + u$).

## Key Formulas

### 1. Age Problems
- If a person's age *now* is $x$, then $k$ years from now their age is $x + k$, and $k$ years ago it was $x - k$.
- **Invariant:** The **difference** between two people's ages never changes over time.

### 2. Coin & Value Problems
- If there are $N$ total coins of two types (values $v_1$ and $v_2$), let one count be $x$ and the other be $N - x$.
- **Total value equation** (convert dollars to cents to avoid decimals):
  $$v_1 x + v_2(N - x) = \text{Total Value}$$

### 3. Consecutive Integers & Digit Problems
- **Consecutive integers:** $n,\ n+1,\ n+2,\ \dots$
- **Consecutive even/odd integers:** $n,\ n+2,\ n+4,\ \dots$ *(both step by $2$!)*.
- **Two-digit number** with tens digit $t$ and units digit $u$:
  $$\text{Value} = 10t + u, \qquad \text{Reversed value} = 10u + t$$

---

## Worked Examples

### Example 1: Age Problem
> *Maya is $4$ times as old as her brother Leo. In $6$ years, Maya will be twice as old as Leo. How old is Leo now?*

Let Leo's current age be $x$. Then Maya's current age is $4x$.

In $6$ years, Leo will be $x + 6$ and Maya will be $4x + 6$:
$$4x + 6 = 2(x + 6)$$
$$4x + 6 = 2x + 12 \implies 2x = 6 \implies x = \mathbf{3}$$
*(Check: Now Leo is $3$ and Maya is $12$; in $6$ years, Leo is $9$ and Maya is $18 = 2 \times 9$.)*

---

### Example 2: Coin Value Problem
> *A jar contains $29$ coins, consisting only of nickels ($5\text{¢}$) and dimes ($10\text{¢}$). If the total value of the coins is $\$2.15$, how many dimes are in the jar?*

Let $d$ be the number of dimes. Then there are $29 - d$ nickels. Work in cents ($215\text{¢}$):
$$10d + 5(29 - d) = 215$$
$$10d + 145 - 5d = 215$$
$$5d = 70 \implies d = \mathbf{14}$$
*(Check: $14$ dimes $= \$1.40$ and $15$ nickels $= \$0.75$, totaling $\$2.15$.)*

---

### Example 3: Two-Digit Number Relation
> *In a two-digit number, the tens digit is $3$ more than the units digit. When the digits are reversed, the sum of the original number and the reversed number is $99$. What is the original number?*

Let $u$ be the units digit. Then the tens digit is $u + 3$. Using place value:
- **Original number:** $10(u + 3) + u = 11u + 30$
- **Reversed number:** $10u + (u + 3) = 11u + 3$

Set their sum equal to $99$:
$$(11u + 30) + (11u + 3) = 99$$
$$22u + 33 = 99 \implies 22u = 66 \implies u = 3$$
The tens digit is $3 + 3 = 6$, so the original number is $\mathbf{63}$.

---

## Quick Tips & Pitfalls
- **Define your variable to match the question:** If the problem asks for dimes, let $d$ be the number of dimes so you don't accidentally report nickels.
- **Consecutive odd integers step by $2$:** Never write $n, n+1, n+3$; both consecutive even and consecutive odd integers are $n, n+2, n+4$.
- **Don't write $tu$ for a two-digit number:** In algebra, $tu$ means $t \times u$; always write $10t + u$.

---

**Parent Topic:** [Linear Word Problems](/math_tree/lesson/alg_linear_word)
