# Calendar, Clock & Cycle Arithmetic

## Core Idea
Calendar, clock, and cycle problems all revolve around **modular arithmetic** (remainders): days of the week repeat every $7$ days, clock hours repeat every $12$ hours, and any periodic pattern resets after its cycle length $L$. Instead of counting step-by-step, divide by the cycle length and track only the **remainder**.

## Key Formulas

### 1. Days of the Week & Leap Years
- **Ordinary year:** $365 = 52 \times 7 + 1 \equiv 1 \pmod{7}$, so a date shifts forward by **$1$ day of the week** each ordinary year.
- **Leap year:** $366 = 52 \times 7 + 2 \equiv 2 \pmod{7}$, so crossing **February $29$** shifts the day of the week forward by **$2$ days** instead of $1$.
- **Leap year rule:** A year is a leap year if it is divisible by $4$, **except** century years (divisible by $100$) must also be divisible by $400$ (e.g., $2000$ is a leap year, $1900$ is not).

### 2. Analog Clock Angles
On a standard $12$-hour clock ($360^\circ$ full circle):
- **Minute hand speed:** $360^\circ / 60\text{ min} = 6^\circ\text{ per minute}$.
- **Hour hand speed:** $30^\circ / 60\text{ min} = 0.5^\circ\text{ per minute}$ ($30^\circ$ per hour).
- At $H:M$ (with $H \in \{0, 1, \dots, 11\}$), the angle between the hands is:
  $$\theta = |30H - 5.5M|^\circ \quad \text{(take } 360^\circ - \theta \text{ if } \theta > 180^\circ\text{)}$$

### 3. General Repeating Cycles
If a sequence or process repeats every $L$ steps:
- To find the state after $N$ steps, compute the remainder $r = N \bmod L$.
- When items are labeled $1, 2, \dots, L$ (instead of $0, 1, \dots, L-1$), a remainder of $0$ corresponds to label **$L$**.

---

## Worked Examples

### Example 1: Shifting Days Across a Leap Year
> *March 1, 2023 was a Wednesday. What day of the week was March 1, 2025?*

Count the day-of-week shifts year by year:
- From March 1, 2023 to March 1, 2024: the interval includes February 29, 2024 (since $2024$ is a leap year), so there are $366$ days, which is a shift of $+2$ days.
- From March 1, 2024 to March 1, 2025: there are $365$ days, which is a shift of $+1$ day.

Total shift from Wednesday: $2 + 1 = 3$ days forward:
$$\text{Wednesday} \xrightarrow{+3} \mathbf{\text{Saturday}}$$

---

### Example 2: Angle Between Clock Hands
> *What is the smaller angle, in degrees, between the hour hand and the minute hand of a standard analog clock at $4:20$?*

Find the position of each hand measured clockwise from $12$:
- **Hour hand:** $4 \times 30^\circ + 20 \times 0.5^\circ = 120^\circ + 10^\circ = 130^\circ$.
- **Minute hand:** $20 \times 6^\circ = 120^\circ$.

Take the difference:
$$|130^\circ - 120^\circ| = \mathbf{10^\circ}$$

---

### Example 3: Jumps Around a Circle
> *A circular track has $12$ evenly spaced markers labeled $1$ through $12$ in clockwise order. A frog starts at marker $5$ and makes $100$ jumps, each time jumping $7$ markers clockwise. At which marker does the frog land?*

After $100$ jumps of $7$ markers, the frog moves $100 \times 7 = 700$ markers clockwise from $5$, reaching total position $5 + 700 = 705$.

Divide $705$ by the cycle length $12$:
$$705 = 12 \times 58 + 9$$
Since the remainder is $9$, the frog lands on marker $\mathbf{9}$.

---

## Quick Tips & Pitfalls
- **Check whether Feb 29 is crossed:** A leap year only adds an extra day if your date range actually passes through February 29.
- **Don't freeze the hour hand:** At $4:20$, the hour hand is *not* pointing straight at $4$; it has moved $20 \times 0.5^\circ = 10^\circ$ past $4$.
- **Zero remainder on $1$-indexed cycles:** In $1$-to-$12$ or $1$-to-$7$ cycles, remainder $0$ means position $12$ or $7$, not $0$.

---

**Parent Topic:** [Patterns, Sequences & Calendar/Clock](/math_tree/lesson/arith_patterns_calendar)
