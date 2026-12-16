# Fraction Operations & Complex Fractions

## Core Idea
Fractions represent division and part-whole relationships. Mastering arithmetic with mixed numbers, reciprocals, and nested (complex) fractions lets you collapse messy multi-layer expressions into clean ratios without losing precision.

## Key Formulas

### 1. Basic Operations & Mixed Numbers
- **Addition/Subtraction:** Find a common denominator: $\frac{a}{b} \pm \frac{c}{d} = \frac{ad \pm bc}{bd}$.
- **Multiplication & Division:** Multiply straight across, and divide by multiplying by the reciprocal:
  $$\frac{a}{b} \cdot \frac{c}{d} = \frac{ac}{bd}, \qquad \frac{a}{b} \div \frac{c}{d} = \frac{a}{b} \cdot \frac{d}{c} \quad (c \ne 0)$$
- **Mixed Numbers:** Convert $w\frac{a}{b}$ to an improper fraction via $w\frac{a}{b} = \frac{wb + a}{b}$ before multiplying or dividing.

### 2. Reciprocals & Parallel-Rate Sums
- The **reciprocal** (multiplicative inverse) of $\frac{a}{b}$ ($a, b \ne 0$) is $\frac{b}{a}$, since $\frac{a}{b} \cdot \frac{b}{a} = 1$.
- **Sum of reciprocals:** $\frac{1}{a} + \frac{1}{b} = \frac{a + b}{ab}$, whose reciprocal is $\frac{ab}{a + b}$.

### 3. Simplifying Complex Fractions
A **complex fraction** has fractions inside its numerator, denominator, or both. Two reliable methods:
- **Bottom-up (for nested fractions):** Simplify the deepest inner fraction first, take its reciprocal, and work outward.
- **Clear denominators:** Multiply both the main numerator and main denominator by the $\text{lcm}$ of all inner denominators.

---

## Worked Examples

### Example 1: Mixed Number Arithmetic
> *Compute $3\frac{1}{4} - 1\frac{5}{6} + 2\frac{2}{3}$.*

Separate the whole-number parts from the fractional parts:
$$(3 - 1 + 2) + \left(\frac{1}{4} - \frac{5}{6} + \frac{2}{3}\right) = 4 + \frac{3 - 10 + 8}{12} = 4 + \frac{1}{12} = \mathbf{4\frac{1}{12}}$$

---

### Example 2: Nested Complex Fraction
> *Simplify $\dfrac{1}{1 + \dfrac{1}{2 + \dfrac{1}{3}}}$.*

Work from the bottom up:
1. $2 + \frac{1}{3} = \frac{7}{3}$, so its reciprocal is $\frac{1}{7/3} = \frac{3}{7}$.
2. $1 + \frac{3}{7} = \frac{10}{7}$.
3. Take the final reciprocal:
$$\frac{1}{10/7} = \mathbf{\frac{7}{10}}$$

---

### Example 3: Clearing Inner Denominators
> *Simplify $\dfrac{\frac{3}{4} - \frac{2}{5}}{\frac{1}{2} + \frac{3}{10}}$.*

The $\text{lcm}$ of the inner denominators $4, 5, 2,$ and $10$ is $20$. Multiply both the numerator and denominator by $20$:
$$\frac{20\left(\frac{3}{4} - \frac{2}{5}\right)}{20\left(\frac{1}{2} + \frac{3}{10}\right)} = \frac{15 - 8}{10 + 6} = \mathbf{\frac{7}{16}}$$

---

## Quick Tips & Pitfalls
- **Never convert mixed numbers only halfway:** Always turn mixed numbers into improper fractions before multiplying or dividing (e.g., $2\frac{1}{2} \times 2\frac{1}{2} = \frac{5}{2} \times \frac{5}{2} = \frac{25}{4}$, not $4\frac{1}{4}$).
- **Cancel before multiplying:** In $\frac{14}{15} \times \frac{25}{21}$, divide $14$ and $21$ by $7$, and $25$ and $15$ by $5$, to get $\frac{2}{3} \times \frac{5}{3} = \frac{10}{9}$ immediately.
- **Fraction bars are grouping symbols:** Treat the numerator and denominator of a complex fraction as if wrapped in parentheses before dividing.

---

**Parent Topic:** [Fractions, Decimals & Number Sense](/math_tree/lesson/arith_fractions_decimals)
