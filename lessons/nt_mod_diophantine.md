# Modular Arithmetic & Diophantine Equations

## Big Picture
Modular arithmetic is "clock arithmetic"—you only care about the **remainder** after dividing by a modulus $m$. It turns giant powers like $3^{2024} \bmod 7$ into quick cycle problems. Diophantine equations go hand in hand with mods: they ask for **integer** solutions to equations like $5x + 7y = 100$ or $xy + 2x + 3y = 20$, where remainders, parity, and clever factoring narrow down all possibilities.

## Core Ideas & Toolkit
- **Congruences & Power Cycles:** We write $a \equiv b \pmod m$ when $a$ and $b$ leave the same remainder mod $m$. Congruences can be added, subtracted, and multiplied just like equations! Powers modulo $m$ always repeat in cycles (and **Fermat's Little Theorem** guarantees $a^{p-1} \equiv 1 \pmod p$ when $p \nmid a$).
- **Chinese Remainder Theorem (CRT):** If you know a number's remainders modulo coprime numbers (like $\bmod 3$ and $\bmod 5$), there is a **unique** remainder modulo their product ($\bmod 15$).
- **Solving Integer Equations:**
  - **Linear Diophantine ($ax + by = c$):** Has integer solutions iff $\gcd(a, b) \mid c$.
  - **Simon's Favorite Factoring Trick (SFFT):** Add a constant to both sides to factor expressions like $xy + ax + by$:
    $$(x + b)(y + a) = xy + ax + by + ab$$

## How It Connects
Suppose you want all positive integers $(x, y)$ with $xy - 3x - 2y = 6$. Adding $6$ to both sides via **SFFT** gives $(x - 2)(y - 3) = 12$, reducing the equation to listing factor pairs of $12$. Or if a problem asks for the smallest number leaving remainder $2 \bmod 5$ and $3 \bmod 7$, **CRT** lets you test $7k + 3 \equiv 2 \pmod 5$ to pin down $17$ in seconds!

---

## Outline & Navigation
- [Remainders, Units Digits & Power Cycles](/math_tree/lesson/nt_remainders_units) — Finding remainders, last digits of huge powers, and repeating mod cycles.
- [Congruences & Chinese Remainder Theorem](/math_tree/lesson/nt_congruences_crt) — Solving systems of congruences, modular inverses, and Fermat's Little Theorem.
- [Linear Diophantine, SFFT & Parity Arguments](/math_tree/lesson/nt_diophantine_sfft) — Finding integer solutions to $ax + by = c$, factoring with SFFT, and parity arguments.

**Parent Topic:** [Number Theory](/math_tree/lesson/number_theory)
