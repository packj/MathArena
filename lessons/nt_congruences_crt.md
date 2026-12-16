# Congruences & Chinese Remainder Theorem

## Core Idea
Modular arithmetic reduces infinite integer problems to finite remainders. When an integer satisfies multiple remainder conditions simultaneously, the **Chinese Remainder Theorem (CRT)** guarantees a unique solution modulo the product of coprime moduli, while **Fermat's Little Theorem** collapses huge exponents into small ones.

## Key Formulas

### 1. Linear Congruences & Modular Inverses
- $a \equiv b \pmod m$ means $m \mid (a - b)$.
- A **modular inverse** $a^{-1} \pmod m$ (an integer $x$ with $ax \equiv 1 \pmod m$) exists if and only if $\gcd(a, m) = 1$.

### 2. Chinese Remainder Theorem (CRT)
If $m_1, m_2, \dots, m_k$ are pairwise coprime ($\gcd(m_i, m_j) = 1$ for $i \ne j$), then the system:
$$n \equiv r_1 \pmod{m_1}, \quad n \equiv r_2 \pmod{m_2}, \quad \dots, \quad n \equiv r_k \pmod{m_k}$$
has a **unique solution modulo $M = m_1 m_2 \cdots m_k$**.
- **Shortcut when two moduli share the same remainder $r$:** $n \equiv r \pmod{m_1}$ and $n \equiv r \pmod{m_2}$ combine immediately into $n \equiv r \pmod{\operatorname{lcm}(m_1, m_2)}$.

### 3. Fermat's Little Theorem (FLT)
If $p$ is prime and $p \nmid a$:
$$a^{p - 1} \equiv 1 \pmod p$$
(More generally, $a^p \equiv a \pmod p$ for *all* integers $a$.)

---

## Worked Examples

### Example 1: Solving a System of Congruences (CRT)
> *What is the smallest positive integer $n$ that leaves a remainder of $2$ when divided by $3$, a remainder of $3$ when divided by $5$, and a remainder of $2$ when divided by $7$?*

Write the three congruences:
$$n \equiv 2 \pmod 3, \qquad n \equiv 3 \pmod 5, \qquad n \equiv 2 \pmod 7$$
Since $n \equiv 2$ for both $\bmod\ 3$ and $\bmod\ 7$ (and $\gcd(3, 7) = 1$), combine them right away:
$$n \equiv 2 \pmod{21}$$
Test $n = 21k + 2$ for $k = 0, 1, 2, \dots$ until $n \equiv 3 \pmod 5$:
- $k = 0 \implies n = 2 \equiv 2 \pmod 5$ (no)
- $k = 1 \implies n = 23 \equiv 3 \pmod 5$ (yes!)

Thus the smallest positive integer is $\mathbf{23}$.

---

### Example 2: Finding a Modular Inverse
> *Find the smallest positive integer $x$ such that $7x \equiv 1 \pmod{26}$.*

We want a multiple of $7$ that is $1$ more than a multiple of $26$, i.e., $7x = 26k + 1$. Since $26 \equiv 5 \pmod 7$:
$$5k + 1 \equiv 0 \pmod 7 \implies 5k \equiv 6 \equiv 20 \pmod 7 \implies k \equiv 4 \pmod 7$$
Taking the smallest non-negative $k = 4$:
$$7x = 26(4) + 1 = 105 \implies x = \frac{105}{7} = \mathbf{15}$$
*(Check: $7 \times 15 = 105 = 4 \times 26 + 1 \equiv 1 \pmod{26}$.)*

---

### Example 3: Large Exponents via Fermat's Little Theorem
> *What is the remainder when $3^{100}$ is divided by $13$?*

Since $13$ is prime and $13 \nmid 3$, Fermat's Little Theorem gives:
$$3^{12} \equiv 1 \pmod{13}$$
Divide the exponent $100$ by $12$: $100 = 12 \times 8 + 4$. Therefore:
$$3^{100} = (3^{12})^8 \cdot 3^4 \equiv 1^8 \cdot 81 \pmod{13}$$
Finally, $81 = 6 \times 13 + 3$, so:
$$3^{100} \equiv \mathbf{3} \pmod{13}$$

---

## Quick Tips & Pitfalls
- **Reduce the exponent mod $p - 1$, NOT mod $p$:** When using Fermat's Little Theorem $\bmod\ p$, exponents reduce modulo $p - 1$ (provided $\gcd(a, p) = 1$).
- **Don't divide congruences blindly:** You can only cancel $c$ from $ca \equiv cb \pmod m$ if $\gcd(c, m) = 1$; otherwise you must divide the modulus $m$ by $\gcd(c, m)$.
- **Pairwise coprime check for CRT:** If moduli share a factor (e.g., $\bmod\ 4$ and $\bmod\ 6$), check that the congruences are consistent modulo $\gcd(4, 6) = 2$, and the combined modulus is $\operatorname{lcm}(4, 6) = 12$.

---

**Parent Topic:** [Modular Arithmetic & Diophantine Equations](/math_tree/lesson/nt_mod_diophantine)
