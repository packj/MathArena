# Order of Operations, Estimation & Scientific Notation

## Core Idea
When expressions mix operations, huge or tiny powers of $10$, or messy decimals, strict order of operations prevents ambiguity, scientific notation keeps powers of $10$ organized, and smart rounding gives tight upper and lower bounds in seconds.

## Key Formulas

### 1. Order of Operations (PEMDAS / GEMS)
Evaluate expressions in this exact hierarchy:
1. **Grouping** symbols: parentheses $(\ )$, brackets $[\ ]$, fraction bars, and radicals.
2. **Exponents** and roots.
3. **Multiplication & Division** strictly **left to right**.
4. **Addition & Subtraction** strictly **left to right**.

### 2. Scientific Notation
A number is in **scientific notation** when written as:
$$a \times 10^n \quad \text{where } 1 \le |a| < 10 \text{ and } n \in \mathbb{Z}$$
To multiply or divide, combine the coefficients and add or subtract the exponents:
$$(a \times 10^m)(b \times 10^n) = (ab) \times 10^{m+n}, \qquad \frac{a \times 10^m}{b \times 10^n} = \frac{a}{b} \times 10^{m-n}$$

### 3. Estimation & Bounds
- To get a **lower bound** on a positive sum or product, round terms **down**; for an **upper bound**, round terms **up**.
- For a quotient $\frac{A}{B}$ ($A, B > 0$), increasing $A$ or decreasing $B$ makes the quotient **larger**; decreasing $A$ or increasing $B$ makes it **smaller**.

---

## Worked Examples

### Example 1: Order of Operations
> *Evaluate $24 \div 2 \cdot 3 + (5 - 2)^2 - 4^2$.*

Evaluate grouping and exponents first:
$$24 \div 2 \cdot 3 + 3^2 - 16 = 24 \div 2 \cdot 3 + 9 - 16$$
Multiply and divide from **left to right**:
$$12 \cdot 3 + 9 - 16 = 36 + 9 - 16$$
Add and subtract from **left to right**:
$$45 - 16 = \mathbf{29}$$

---

### Example 2: Scientific Notation Arithmetic
> *Compute $\dfrac{(4.5 \times 10^7)(8 \times 10^{-3})}{1.2 \times 10^2}$ and write the answer in scientific notation.*

Group the decimal coefficients and the powers of $10$ separately:
$$\frac{4.5 \times 8}{1.2} \times \frac{10^7 \cdot 10^{-3}}{10^2} = \frac{36}{1.2} \times 10^{7 - 3 - 2} = 30 \times 10^2$$
Adjust $30$ so the leading factor is between $1$ and $10$:
$$30 \times 10^2 = (3 \times 10^1) \times 10^2 = \mathbf{3 \times 10^3}$$

---

### Example 3: Fast Estimation
> *Which integer is closest to $\dfrac{19.8 \times 30.2}{4.97}$?*

Replace each number with the nearest friendly value ($19.8 \approx 20$, $30.2 \approx 30$, $4.97 \approx 5$):
$$\frac{19.8 \times 30.2}{4.97} \approx \frac{20 \times 30}{5} = \frac{600}{5} = 120$$
Since $19.8 \times 30.2$ is slightly under $600$ (specifically $597.96$) and $4.97$ is slightly under $5$, the two small errors nearly cancel, so the closest integer is $\mathbf{120}$.

---

## Quick Tips & Pitfalls
- **Division does NOT come after multiplication:** In $24 \div 2 \cdot 3$, do $24 \div 2 = 12$ first, then $12 \cdot 3 = 36$ (never $24 \div 6 = 4$).
- **Negative signs and exponents:** $-4^2 = -(4^2) = -16$, whereas $(-4)^2 = +16$.
- **Re-normalize scientific notation:** After multiplying, if your coefficient is $\ge 10$ or $< 1$ (like $30 \times 10^2$ or $0.4 \times 10^5$), shift the decimal point and adjust the exponent of $10$.

---

**Parent Topic:** [Fractions, Decimals & Number Sense](/math_tree/lesson/arith_fractions_decimals)
