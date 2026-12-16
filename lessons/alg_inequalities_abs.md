# Inequalities & Absolute Value

## Big Picture
Competition math often doesn't pin a number down to one exact value. Instead, it gives you a **range** of possibilities: "at least $5$," "less than $100$," or "within $3$ units of $7$." Inequalities and absolute values are the language of ranges and bounds. In contests, they frequently team up with integer constraints ("how many whole numbers satisfy...") to turn an algebraic inequality into a crisp counting puzzle.

## Core Ideas & Toolkit
- **The Sign-Flip Rule:** Adding or subtracting anything keeps an inequality pointing the same way, and multiplying or dividing by a *positive* number does too. Multiply or divide by a **negative** number, however, and the inequality sign flips:
$$-2x < 10 \implies x > -5.$$
- **Counting Integers in an Interval:** Be careful with endpoints! Between $a \le n \le b$ (inclusive), there are $b - a + 1$ integers. For strict inequalities like $a < n < b$, shrink to integers first before counting.
- **Distance Meaning of Absolute Value:** Think of $|x - c|$ as the **distance** from $x$ to $c$ on the number line. Then:
  - $|x - c| < d$ means $x$ is *within* $d$ units of $c$: $c - d < x < c + d$.
  - $|x - c| > d$ means $x$ is *farther* than $d$ units from $c$: $x < c - d$ or $x > c + d$.
- **Casework for $|A|$:** When distance isn't enough, split into cases based on where the expression inside $|\cdot|$ changes sign: $|A| = A$ if $A \ge 0$, and $|A| = -A$ if $A < 0$.

## How It Connects
Suppose a problem asks how many integers $x$ satisfy $|2x - 5| \le 9$. Using the distance/interval interpretation of absolute value, you rewrite it as a compound inequality $-9 \le 2x - 5 \le 9$, then solve the linear bounds to get $-2 \le x \le 7$, and finally count $7 - (-2) + 1 = 10$ integers. Together, inequalities and absolute value turn geometry on the number line into fast, exact algebra.

---

## Outline & Navigation
- [Linear & Compound Inequalities (with Integer Bounds)](/math_tree/lesson/alg_linear_ineq) — Solve one-variable and compound inequalities, optimize bounds, and count integer solutions accurately.
- [Absolute Value Equations & Inequalities](/math_tree/lesson/alg_abs_value) — Interpret $|x - c|$ as distance, split into sign cases, and solve absolute value equations and inequalities.

**Parent Topic:** [Algebra](/math_tree/lesson/algebra)
