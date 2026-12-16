# Remainders, Units Digits & Power Cycles

## Core Idea
When a problem asks for the **units digit** of a huge power like $7^{2026}$, or the **remainder** when a massive expression is divided by $m$, you never compute the full number. Instead, **work with remainders (modulo $m$) at every step**—and for powers, look for a short **repeating cycle**.

## Key Formulas

### 1. Remainder Arithmetic (Modulo $m$)
If $a$ leaves remainder $r_a$ and $b$ leaves remainder $r_b$ when divided by $m$, then:
- $a + b$ leaves the same remainder as $r_a + r_b$
- $a - b$ leaves the same remainder as $r_a - r_b$
- $a \cdot b$ leaves the same remainder as $r_a \cdot r_b$
- $a^k$ leaves the same remainder as $r_a^k$

### 2. Units Digits (Modulo $10$)
The units digit of an integer is its remainder mod $10$. For powers $d^n$, the units digits repeat in cycles of length at most $4$:
- **Length $1$:** $0, 1, 5, 6$ (always end in themselves!)
- **Length $2$:** $4 \to (4, 6)$, $9 \to (9, 1)$
- **Length $4$:**
  - $2 \to (2, 4, 8, 6)$
  - $3 \to (3, 9, 7, 1)$
  - $7 \to (7, 9, 3, 1)$
  - $8 \to (8, 4, 2, 6)$

### 3. Using the Cycle Length $L$
To find the $n$-th term in a cycle of length $L$:
- Compute $r = n \bmod L$.
- If $r \ne 0$, take the $r$-th term; if $r = 0$, take the **$L$-th** (last) term of the cycle!

---

## Worked Examples

### Example 1: Units Digit of a Huge Power
> *What is the units digit of $2027^{2026}$?*

Only the units digit of the base matters, so look at $7^{2026}$. List the first few powers of $7 \pmod{10}$:
$$7^1 \equiv 7,\quad 7^2 \equiv 9,\quad 7^3 \equiv 3,\quad 7^4 \equiv 1,\quad 7^5 \equiv 7$$
The cycle $(7, 9, 3, 1)$ has length $4$. Divide the exponent by $4$:
$$2026 = 4 \times 506 + 2$$
Since the remainder is $2$, the units digit is the $2^{\text{nd}}$ entry in the cycle, which is $\mathbf{9}$.

---

### Example 2: Remainder of a Sum of Powers
> *What is the remainder when $3^{100} + 4^{100}$ is divided by $5$?*

Find the cycle of each base modulo $5$:
- Powers of $3 \pmod 5$: $3^1 \equiv 3$, $3^2 \equiv 4$, $3^3 \equiv 2$, $3^4 \equiv 1$ (cycle length $4$).
  Since $100$ is a multiple of $4$, $3^{100} \equiv 3^4 \equiv 1 \pmod 5$.
- Powers of $4 \pmod 5$: notice $4 \equiv -1 \pmod 5$, so $4^{100} \equiv (-1)^{100} \equiv 1 \pmod 5$.

Add the remainders:
$$3^{100} + 4^{100} \equiv 1 + 1 = \mathbf{2} \pmod 5$$

---

### Example 3: Negative Remainders Shortcut
> *What is the remainder when $99 \times 102 \times 103$ is divided by $100$?*

Replace each factor with its signed remainder mod $100$:
- $99 \equiv -1 \pmod{100}$
- $102 \equiv 2 \pmod{100}$
- $103 \equiv 3 \pmod{100}$

Multiply:
$$(-1) \times 2 \times 3 = -6 \equiv 100 - 6 = \mathbf{94} \pmod{100}$$

---

## Quick Tips & Pitfalls
- **Remainder $0$ means the *last* term in the cycle:** For $7^{20}$, $20 \div 4$ has remainder $0$, so the units digit is the $4^{\text{th}}$ term ($1$), not the $0^{\text{th}}$ term.
- **Use $-1$ whenever a number is $1$ below the modulus:** Turning $9 \bmod 10$ into $-1$ or $4 \bmod 5$ into $-1$ makes even/odd exponents instant!
- **Negative remainders must be converted back:** A final remainder when dividing by $m$ must be in $\{0, 1, \dots, m - 1\}$—if you get $-6 \pmod{100}$, add $100$ to get $94$.

---

**Parent Topic:** [Modular Arithmetic & Diophantine Equations](/math_tree/lesson/nt_mod_diophantine)
