# Piecewise, Absolute-Value Graphs & Logarithms

## Core Idea
Piecewise, floor/ceiling, and absolute-value functions split the number line into regions where each piece behaves like a simple linear or constant expression, while logarithms turn multiplication and exponents into addition and scaling. Breaking the domain into cases—or transforming to a single common base—makes seemingly messy equations routine.

## Key Formulas

### 1. Piecewise, Floor, and Ceiling Functions
- **Absolute value:** $|u| = u$ if $u \ge 0$, and $|u| = -u$ if $u < 0$. The graph of $y = a|x - h| + k$ is a V-shape with vertex $(h, k)$.
- **Floor and ceiling:** $\lfloor x \rfloor$ is the greatest integer $\le x$, and $\lceil x \rceil$ is the least integer $\ge x$.
- **Fractional part decomposition:** Write $x = n + f$ with $n = \lfloor x \rfloor \in \mathbb{Z}$ and $0 \le f < 1$. Note that $\lceil x \rceil = n$ if $f = 0$, and $\lceil x \rceil = n + 1$ if $0 < f < 1$.

### 2. Graph Transformations
Starting from $y = f(x)$:
- **Shifts:** $y = f(x - h) + k$ shifts the graph right by $h$ and up by $k$.
- **Reflections:** $y = -f(x)$ reflects across the $x$-axis; $y = f(-x)$ reflects across the $y$-axis.
- **Stretches:** $y = a\,f(x)$ scales vertically by $|a|$; $y = f(bx)$ scales horizontally by $1/|b|$.

### 3. Logarithm Properties ($b > 0, b \ne 1$, and $x, y > 0$)
- **Definition:** $\log_b(x) = y \iff b^y = x$.
- **Product, quotient, and power rules:**
  $$\log_b(xy) = \log_b x + \log_b y, \qquad \log_b\!\left(\frac{x}{y}\right) = \log_b x - \log_b y, \qquad \log_b(x^k) = k\log_b x$$
- **Change of base:** $\log_b(x) = \frac{\log_c x}{\log_c b}$, and in particular $\log_{b^m}(x) = \frac{1}{m}\log_b(x)$.

---

## Worked Examples

### Example 1: Area Enclosed by an Absolute-Value Graph
> *What is the area of the region bounded by $y = |x - 3| - 2$ and the $x$-axis?*

The graph of $y = |x - 3| - 2$ is a V-shape shifted right by $3$ and down by $2$, so its vertex is at $(3, -2)$. Find where it crosses the $x$-axis ($y = 0$):
$$|x - 3| - 2 = 0 \implies |x - 3| = 2 \implies x = 1 \text{ or } x = 5$$
The bounded region is a triangle with base from $x = 1$ to $x = 5$ (length $5 - 1 = 4$) and height $2$:
$$\text{Area} = \frac{1}{2} \times 4 \times 2 = \mathbf{4}$$

---

### Example 2: Solving a Floor & Ceiling Equation
> *Find all real numbers $x$ such that $\lfloor 2x \rfloor + \lceil x \rceil = 7$.*

Write $x = n + f$, where $n = \lfloor x \rfloor$ is an integer and $0 \le f < 1$. Split into three cases based on $f$:
- **Case 1 ($f = 0$):** Then $\lfloor 2x \rfloor = 2n$ and $\lceil x \rceil = n$, so $3n = 7$, which has no integer solution.
- **Case 2 ($0 < f < \frac{1}{2}$):** Then $0 < 2f < 1$, so $\lfloor 2x \rfloor = 2n$ and $\lceil x \rceil = n + 1$. Thus $3n + 1 = 7 \implies n = 2$, giving $x \in (2, 2.5)$.
- **Case 3 ($\frac{1}{2} \le f < 1$):** Then $1 \le 2f < 2$, so $\lfloor 2x \rfloor = 2n + 1$ and $\lceil x \rceil = n + 1$. Thus $3n + 2 = 7 \implies 3n = 5$, which has no integer solution.

Therefore, the solution set is $\mathbf{(2, 2.5)}$.

---

### Example 3: Combining Logarithms with Different Bases
> *If $\log_2(x) + \log_4(x) + \log_8(x) = 11$, what is $x$?*

Convert every logarithm to base $2$ using $\log_{2^m}(x) = \frac{1}{m}\log_2(x)$:
$$\log_2(x) + \frac{1}{2}\log_2(x) + \frac{1}{3}\log_2(x) = 11$$
Combine the coefficients:
$$\left(1 + \frac{1}{2} + \frac{1}{3}\right)\log_2(x) = \frac{11}{6}\log_2(x) = 11 \implies \log_2(x) = 6$$
Convert back to exponential form:
$$x = 2^6 = \mathbf{64}$$

---

## Quick Tips & Pitfalls
- **Check domain restrictions for logs:** Every argument of $\log_b(\text{expr})$ must be strictly positive; always plug candidate solutions back into the original equation to reject extraneous roots.
- **Horizontal shifts go "backward":** $f(x - 3)$ shifts *right* by $3$, whereas $f(x + 3)$ shifts *left* by $3$.
- **Split floor/ceiling at half-integers:** For expressions like $\lfloor 2x \rfloor$, splitting the fractional part $f$ at $\frac{1}{2}$ keeps every piece constant on each interval.

---

**Parent Topic:** [Functions, Lines & Logs](/math_tree/lesson/alg_functions_logs)
