# Digits, Codes & Passwords with Restrictions

## Core Idea
Counting valid numbers, license plates, or passwords is an application of the Fundamental Counting Principle where **positional constraints**—such as "no leading zero," "even," or "no repeated digits"—dictate the order in which you fill the slots.

## Key Formulas

### 1. Filling Slots from Most Restricted to Least Restricted
Always assign choices to the **most constrained positions first** (usually the first digit, the last digit, or both).
- **Leading digit of an $n$-digit number:** Cannot be $0$, so it has at most $9$ choices ($1$–$9$).
- **Divisibility by $2$ or $5$:** Controlled entirely by the **units digit** (even $\to \{0,2,4,6,8\}$; multiple of $5 \to \{0,5\}$).

### 2. Handling Overlapping Constraints ($0$ in Both First and Last Digit)
When a number cannot start with $0$ **and** has a restriction on its last digit (like being even) **without repeated digits**, split into two cases:
- **Case 1:** The units digit **is** $0$ (leaves all non-zero digits available for the first digit).
- **Case 2:** The units digit **is not** $0$ (reduces the choices for the first digit by $1$ more).

### 3. Repetition Allowed vs. No Repetition
- **With repetition:** Each position keeps the full pool of valid characters.
- **Without repetition:** Each filled slot removes $1$ option from the remaining pool.

---

## Worked Examples

### Example 1: Distinct-Digit Numbers
> *How many $4$-digit positive integers have all four digits distinct?*

Fill the slots from left to right:
- **Thousands digit:** $9$ choices ($1$–$9$, since $0$ is not allowed).
- **Hundreds digit:** $9$ choices ($0$–$9$, excluding the thousands digit).
- **Tens digit:** $8$ choices (excluding the first two digits).
- **Units digit:** $7$ choices (excluding the first three digits).

Multiply the choices:
$$9 \times 9 \times 8 \times 7 = 81 \times 56 = \mathbf{4536}$$

---

### Example 2: Even Numbers Without Repetition (Splitting on $0$)
> *How many $3$-digit even integers can be formed using the digits $\{0, 1, 2, 3, 4, 5\}$ if no digit may be repeated?*

Because $0$ affects both the hundreds digit and the units digit, split into two cases based on the units digit:
- **Case 1: Units digit is $0$** ($1$ choice).
  - Hundreds digit: $5$ choices ($1, 2, 3, 4, 5$).
  - Tens digit: $4$ remaining choices.
  - Count: $5 \times 4 \times 1 = 20$.
- **Case 2: Units digit is $2$ or $4$** ($2$ choices).
  - Hundreds digit: $4$ choices (cannot be $0$ and cannot be the units digit).
  - Tens digit: $4$ choices ($0$ is now allowed, leaving $6 - 2 = 4$ digits).
  - Count: $4 \times 4 \times 2 = 32$.

Add the two cases:
$$20 + 32 = \mathbf{52}$$

---

### Example 3: Passwords with Letters and Digits
> *A $4$-character password consists of $2$ distinct uppercase letters (A–Z) followed by $2$ distinct digits ($0$–$9$), where the final digit must be odd. How many such passwords exist?*

Count the letter positions and digit positions separately:
- **Letters:** $26$ choices for the first letter, $25$ for the second $\implies 26 \times 25 = 650$.
- **Digits (fill the restricted last digit first):** $5$ choices for the last digit ($1, 3, 5, 7, 9$), then $9$ remaining choices for the first digit ($0$–$9$ except the last digit) $\implies 9 \times 5 = 45$.

Multiply together:
$$650 \times 45 = \mathbf{29250}$$

---

## Quick Tips & Pitfalls
- **Don't forget $0$ in the middle:** A $4$-digit number can't *start* with $0$, but $0$ is completely valid in the hundreds, tens, and units places.
- **Always split when $0$ is shared:** If digits can't repeat and the units digit might be $0$, you must separate "units digit $= 0$" from "units digit $\ne 0$"—otherwise the number of choices for the leading digit isn't constant.
- **Check "at most" vs. "exactly":** "3-digit integer" means $100$ to $999$, whereas "3-digit code" usually allows a leading $0$ (like `042`). Read the wording carefully!

---

**Parent Topic:** [Counting Principles](/math_tree/lesson/prob_counting_principles)
