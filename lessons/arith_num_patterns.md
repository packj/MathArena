# Numerical Patterns, Tables & Recursive Lists

## Core Idea
When a list or table isn't a simple arithmetic or geometric progression, you can uncover its rule by taking **differences** between consecutive terms, tracking **repeating cycles** (in remainders or units digits), or computing a **recursive list** step by step until a pattern emerges.

## Key Formulas

### 1. Method of Finite Differences
Compute the first differences $\Delta_1 = a_{n+1} - a_n$. If $\Delta_1$ itself changes by a constant amount (constant second difference $\Delta_2$), extend the difference row and add back up to find the next terms.

### 2. Periodic Cycles & Modular Arithmetic
Units digits of powers ($a^n \bmod 10$) and many recursive lists repeat in a cycle of length $L$. To find the $n$-th term:
- Divide $n$ by $L$ to get remainder $r$.
- Use the $r$-th term of the cycle (or the $L$-th term if $r = 0$).

### 3. Recursive Lists
A recursive rule defines $a_n$ from earlier terms (e.g., $a_n = a_{n-1} - a_{n-2}$). Compute terms carefully in order and watch for a pair of consecutive terms to repeat—once a pair repeats, the entire sequence cycles.

---

## Worked Examples

### Example 1: Second-Difference Pattern
> *Find the next two terms in the sequence $2,\ 5,\ 10,\ 17,\ 26,\ \dots$*

Compute the first differences between consecutive terms:
$$5 - 2 = 3, \quad 10 - 5 = 5, \quad 17 - 10 = 7, \quad 26 - 17 = 9$$
The differences increase by $2$ each step ($3, 5, 7, 9, \dots$), so the next two differences are $11$ and $13$:
$$26 + 11 = \mathbf{37}, \qquad 37 + 13 = \mathbf{50}$$

---

### Example 2: Units-Digit Cycle
> *What is the units digit of $7^{2026}$?*

Track the units digits of powers of $7$:
$$7^1 \to 7, \quad 7^2 \to 9, \quad 7^3 \to 3, \quad 7^4 \to 1, \quad 7^5 \to 7, \dots$$
The units digits repeat in a cycle of length $4$: $(7, 9, 3, 1)$. Divide the exponent by $4$:
$$2026 = 4 \times 506 + 2$$
The remainder is $2$, so the units digit matches the $2^{\text{nd}}$ term of the cycle, which is $\mathbf{9}$.

---

### Example 3: Cyclic Recursive List
> *A sequence is defined by $a_1 = 2$, $a_2 = 5$, and $a_n = a_{n-1} - a_{n-2}$ for $n \ge 3$. What is $a_{20}$?*

List the terms in order:
$$a_1 = 2,\quad a_2 = 5,\quad a_3 = 3,\quad a_4 = -2,\quad a_5 = -5,\quad a_6 = -3,\quad a_7 = 2,\quad a_8 = 5$$
Because $(a_7, a_8) = (2, 5) = (a_1, a_2)$, the sequence repeats every $6$ terms. Since $20 = 6 \times 3 + 2$, we have:
$$a_{20} = a_2 = \mathbf{5}$$

---

## Quick Tips & Pitfalls
- **Don't stop at 3 terms:** A pattern like $1, 2, 4$ could continue as $8$ (doubling) or $7$ (differences $+1, +2, +3$)—always check every given term or table entry.
- **Remainder $0$ means the last item in the cycle:** In a cycle of length $4$, $n = 8$ has $8 \bmod 4 = 0$, which corresponds to the $4^{\text{th}}$ entry, *not* the $0^{\text{th}}$.
- **In grids and tables, check both rows and columns:** Look for row sums, column differences, or diagonal rules when a single-row pattern isn't obvious.

---

**Parent Topic:** [Patterns, Sequences & Calendar/Clock](/math_tree/lesson/arith_patterns_calendar)
