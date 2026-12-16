# Exponent Rules & Exponential Equations

## Core Idea
Exponent laws let you collapse giant products, fractions, and nested powers into clean expressions. When solving exponential equations, the key move is **rewriting every term with the same prime base** so you can equate the exponents directly.

## Key Formulas

### 1. Core Laws of Exponents (for $a, b \ne 0$)
- **Product rule:** $a^m \cdot a^n = a^{m+n}$
- **Quotient rule:** $\frac{a^m}{a^n} = a^{m-n}$
- **Power of a power:** $(a^m)^n = a^{mn}$
- **Power of a product/quotient:** $(ab)^n = a^n b^n$ and $\left(\frac{a}{b}\right)^n = \frac{a^n}{b^n}$
- **Zero & negative exponents:** $a^0 = 1$ and $a^{-n} = \frac{1}{a^n}$
- **Fractional exponents:** $a^{m/n} = \sqrt[n]{a^m} = (\sqrt[n]{a})^m$

### 2. Solving Exponential Equations
If $b > 0$ and $b \ne 1$:
$$b^x = b^y \implies x = y$$
Convert composite bases ($4 = 2^2$, $8 = 2^3$, $9 = 3^2$, $27 = 3^3$, etc.) to a common prime base first.

---

## Worked Examples

### Example 1: Matching Bases
> *Solve for $x$: $8^{x+1} = 4^{2x-1}$.*

Rewrite both $8$ and $4$ as powers of $2$:
$$(2^3)^{x+1} = (2^2)^{2x-1} \implies 2^{3x+3} = 2^{4x-2}$$
Equate the exponents:
$$3x + 3 = 4x - 2 \implies x = \mathbf{5}$$

---

### Example 2: Factoring Out the Smallest Power
> *Simplify $\dfrac{2^{20} + 2^{18}}{2^{19} - 2^{17}}$.*

Factor out the smallest power in the numerator ($2^{18}$) and denominator ($2^{17}$):
$$\frac{2^{18}(2^2 + 1)}{2^{17}(2^2 - 1)} = 2^{18 - 17} \cdot \frac{4 + 1}{4 - 1} = 2 \cdot \frac{5}{3} = \mathbf{\frac{10}{3}}$$

---

### Example 3: Negative and Fractional Exponents
> *Evaluate $\left(\dfrac{27}{8}\right)^{-2/3}$.*

A negative exponent flips the fraction, and the $\frac{2}{3}$ power takes the cube root then squares:
$$\left(\frac{27}{8}\right)^{-2/3} = \left(\frac{8}{27}\right)^{2/3} = \left(\sqrt[3]{\frac{8}{27}}\right)^2 = \left(\frac{2}{3}\right)^2 = \mathbf{\frac{4}{9}}$$

---

### Example 4: Comparing Large Powers
> *Which is larger: $2^{300}$ or $3^{200}$?*

Rewrite both with the same outer exponent ($\gcd(300, 200) = 100$):
$$2^{300} = (2^3)^{100} = 8^{100}, \qquad 3^{200} = (3^2)^{100} = 9^{100}$$
Since $9 > 8$, $\mathbf{3^{200}}$ is larger.

---

## Quick Tips & Pitfalls
- **Don't add bases or multiply exponents when multiplying same bases:** $2^3 \cdot 2^4 = 2^7$, **not** $4^7$ and **not** $2^{12}$.
- **Watch parentheses with negatives:** $(-3)^2 = 9$, whereas $-3^2 = -(3^2) = -9$.
- **Adding powers? Factor, don't combine:** $2^{10} + 2^{10} = 2 \cdot 2^{10} = 2^{11}$, not $2^{20}$!

---

**Parent Topic:** [Polynomials, Exponents & Radicals](/math_tree/lesson/alg_poly_exp_rad)
