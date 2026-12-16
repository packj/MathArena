# Patterns, Sequences & Calendar/Clock

## Big Picture
Mathematicians love shortcuts. When a contest problem asks for the $2026\text{th}$ term of a list, the day of the week $500$ days from now, or the sum of $100$ numbers, brute force is a losing game. Spotting the hidden rule—whether it is a steady jump, a multiplying factor, or a repeating cycle—lets you leap straight to the answer in seconds.

## Core Ideas & Toolkit
- **Arithmetic & Geometric Sequences**: Adding a constant difference $d$ gives $a_n = a_1 + (n-1)d$, while multiplying by a constant ratio $r$ gives $a_n = a_1 r^{n-1}$.
- **Smart Sums**: Pair terms from the outside in (Gauss's trick) to sum an arithmetic series using $\frac{n(a_1 + a_n)}{2}$, or watch neighboring terms cancel in telescoping sums.
- **Cycle & Remainder Arithmetic**: Divide by the cycle length and look at the remainder. Days of the week repeat every $7$ days, and powers of integers have short repeating units-digit cycles.
- **Clock Rates**: On an analog clock, the minute hand moves $6^\circ$ per minute while the hour hand moves $0.5^\circ$ per minute, so the angle between them changes by $5.5^\circ$ each minute.

## How It Connects
Suppose a pattern repeats every $6$ numbers ($2, 5, 1, 4, 3, 0, \dots$), and you want the $100\text{th}$ term—and also want to know what day of the week is $100$ days after Tuesday. Dividing $100$ by $6$ leaves remainder $4$, pointing straight to the $4\text{th}$ term ($4$). Dividing $100$ by $7$ leaves remainder $2$, so $100$ days after Tuesday is Thursday. One cycle idea solves both!

---

## Outline & Navigation
- [Arithmetic & Geometric Sequences & Series](/math_tree/lesson/arith_seq_series) — Find $n\text{th}$ terms and sums for arithmetic, geometric, and telescoping series.
- [Numerical Patterns, Tables & Recursive Lists](/math_tree/lesson/arith_num_patterns) — Recognize patterns in grids, digit/remainder cycles, and recursive sequences.
- [Calendar, Clock & Cycle Arithmetic](/math_tree/lesson/arith_calendar_clock) — Solve days-of-the-week, leap-year, clock-angle, and repeating-cycle problems.

**Parent Topic:** [Arithmetic / Logic](/math_tree/lesson/arithmetic)
