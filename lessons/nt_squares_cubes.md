# Perfect Squares & Cubes (Completing Factorizations)

## Core Idea
A positive integer is a perfect $k$-th power if and only if **every exponent** in its prime factorization is divisible by $k$. To find the smallest multiplier or divisor that turns $n$ into a square or cube, simply adjust each prime exponent up (or down) to the nearest multiple of $2$ or $3$.

## Key Formulas

### 1. Prime-Exponent Criterion
For $n = p_1^{a_1} p_2^{a_2} \cdots p_m^{a_m}$:
- $n$ is a **perfect square** $\iff$ every $a_i$ is **even** ($a_i \equiv 0 \pmod 2$).
- $n$ is a **perfect cube** $\iff$ every $a_i$ is **divisible by $3$** ($a_i \equiv 0 \pmod 3$).

### 2. Completing a Square or Cube
- **Smallest $k$ so $nk$ is a square:** Multiply by each prime whose exponent in $n$ is **odd**.
- **Smallest $k$ so $nk$ is a cube:** For each prime $p_i^{a_i}$ in $n$, include $p_i^{r_i}$ in $k$, where $r_i \in \{0, 1, 2\}$ makes $a_i + r_i \equiv 0 \pmod 3$.

### 3. Counting Square or Cube Divisors
If $n = p_1^{a_1} \cdots p_m^{a_m}$, a divisor $p_1^{b_1} \cdots p_m^{b_m}$ is a perfect square iff each $b_i \in \{0, 2, 4, \dots, \le a_i\}$, giving $\left(\lfloor a_1/2 \rfloor + 1\right)\cdots\left(\lfloor a_m/2 \rfloor + 1\right)$ square divisors.

---

## Worked Examples

### Example 1: Smallest Multiplier to Make a Perfect Square
> *What is the smallest positive integer $k$ such that $540k$ is a perfect square?*

Factor $540$ into primes:
$$540 = 54 \times 10 = (2 \cdot 3^3) \times (2 \cdot 5) = 2^2 \cdot 3^3 \cdot 5^1$$
To make every exponent even:
- $2^2$ already has an even exponent.
- $3^3$ needs one more $3$ (to reach $3^4$).
- $5^1$ needs one more $5$ (to reach $5^2$).

Thus $k = 3 \times 5 = \mathbf{15}$. *(Check: $540 \times 15 = 8100 = 90^2$.)*

---

### Example 2: Smallest Multiplier to Make a Perfect Cube
> *What is the smallest positive integer $k$ such that $72k$ is a perfect cube?*

Factor $72$ into primes:
$$72 = 8 \times 9 = 2^3 \cdot 3^2$$
To make every exponent a multiple of $3$:
- $2^3$ already has an exponent divisible by $3$.
- $3^2$ needs one more $3$ (to reach $3^3$).

Thus $k = \mathbf{3}$. *(Check: $72 \times 3 = 216 = 6^3$.)*

---

### Example 3: Counting Perfect-Square Divisors
> *How many positive integer divisors of $N = 2^5 \cdot 3^4 \cdot 5^2$ are perfect squares?*

A divisor $2^a \cdot 3^b \cdot 5^c$ of $N$ is a perfect square if and only if $a, b,$ and $c$ are all even:
- $a \in \{0, 2, 4\}$ ($3$ choices)
- $b \in \{0, 2, 4\}$ ($3$ choices)
- $c \in \{0, 2\}$ ($2$ choices)

By the multiplication principle, the number of perfect-square divisors is:
$$3 \times 3 \times 2 = \mathbf{18}$$

---

## Quick Tips & Pitfalls
- **Don't forget exponent $0$:** When counting square or cube divisors, $p^0 = 1$ is always a valid even/multiple-of-$3$ exponent!
- **Multiplier vs. divisor:** To find the smallest $k$ such that $n/k$ is a square, $k$ is still the product of all primes with *odd* exponents in $n$. For cubes, however, dividing out excess exponents uses $a_i \bmod 3$ rather than $3 - (a_i \bmod 3)$.
- **Square-free core:** Every integer $n$ factors uniquely as $n = m \cdot s^2$ where $m$ is square-free (all exponents $1$). That $m$ is the smallest multiplier to make $n$ a square.

---

**Parent Topic:** [Powers & Roots](/math_tree/lesson/nt_powers)
