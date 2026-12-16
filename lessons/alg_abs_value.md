# Absolute Value Equations & Inequalities

## Core Idea
The absolute value $|u|$ measures the **distance from $u$ to $0$** on the number line, and $|x - a|$ measures the **distance between $x$ and $a$**. Viewing absolute values both algebraically (splitting into two linear cases) and geometrically (as distances on a number line) makes equations, inequalities, and minimum-value problems effortless.

## Key Formulas

### 1. Absolute Value Equations ($c \ge 0$)
- $|u| = c \iff u = c \quad \text{or} \quad u = -c$.
- If $c < 0$, then $|u| = c$ has **no solution** (since $|u| \ge 0$ always).

### 2. Absolute Value Inequalities ($c > 0$)
- **"Less than" (between):** $|u| < c \iff -c < u < c$ *(and similarly for $\le$)*.
- **"Greater than" (outside):** $|u| > c \iff u > c \quad \text{or} \quad u < -c$ *(and similarly for $\ge$)*.

### 3. Distance Interpretation & Sum of Distances
- $|x - a|$ is the distance between $x$ and $a$.
- For $a < b$, the sum $|x - a| + |x - b|$ is minimized for any $x$ in $[a, b]$, where its minimum value equals the distance between the endpoints:
  $$\min_{x \in \mathbb{R}} \bigl(|x - a| + |x - b|\bigr) = b - a$$

---

## Worked Examples

### Example 1: Absolute Value Equation
> *Find the sum of all real solutions to $|2x - 5| = 9$.*

Split into two cases:
- **Case 1:** $2x - 5 = 9 \implies 2x = 14 \implies x = 7$.
- **Case 2:** $2x - 5 = -9 \implies 2x = -4 \implies x = -2$.

Add the two solutions:
$$7 + (-2) = \mathbf{5}$$

---

### Example 2: Counting Integer Solutions to an Inequality
> *How many integers $x$ satisfy $|3x + 1| \le 10$?*

Rewrite $|3x + 1| \le 10$ as a compound inequality:
$$-10 \le 3x + 1 \le 10$$
Subtract $1$ from all three parts:
$$-11 \le 3x \le 9$$
Divide by $3$:
$$-\frac{11}{3} \le x \le 3 \quad \Longleftrightarrow \quad -3\frac{2}{3} \le x \le 3$$
The integers in this range are $-3, -2, -1, 0, 1, 2, 3$, giving $3 - (-3) + 1 = \mathbf{7}$ integers.

---

### Example 3: Minimum Sum of Distances
> *What is the minimum possible value of $|x - 2| + |x + 5|$ for any real number $x$?*

Rewrite $|x + 5|$ as $|x - (-5)|$. Now the expression is:
$$|x - 2| + |x - (-5)|$$
This represents the total distance from $x$ to $2$ and from $x$ to $-5$ on the number line. By placing $x$ anywhere between $-5$ and $2$ (i.e., $-5 \le x \le 2$), the two segments meet without overlap, giving the minimum total distance:
$$2 - (-5) = \mathbf{7}$$

---

## Quick Tips & Pitfalls
- **Isolate $|u|$ before splitting:** In $2|x - 3| + 1 = 9$, first subtract $1$ and divide by $2$ to get $|x - 3| = 4$, *then* split into $x - 3 = \pm 4$.
- **Check for negative right-hand sides:** An equation like $|x + 4| = -2$ has **no solution**; don't blindly set $x + 4 = \pm 2$.
- **Watch for extraneous roots** when variables appear outside the absolute value (e.g., $|x - 1| = 2x - 5$): always plug solutions back into the original equation.

---

**Parent Topic:** [Inequalities & Absolute Value](/math_tree/lesson/alg_inequalities_abs)
