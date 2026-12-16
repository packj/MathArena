# Decimals, Repeating Decimals & Conversions

## Core Idea
Every rational number has either a terminating or a repeating decimal expansion. Recognizing when a fraction terminates—and using power-of-$10$ subtraction to turn any repeating decimal back into a fraction—lets you switch effortlessly between exact fractions and decimal approximations.

## Key Formulas

### 1. Terminating vs. Repeating Decimals
A reduced fraction $\frac{p}{q}$ (with $\gcd(p, q) = 1$) has a **terminating** decimal if and only if $q$ has no prime factors other than $2$ and $5$:
$$q = 2^a 5^b \quad (a, b \ge 0)$$
Otherwise, $\frac{p}{q}$ has an eventually **repeating** decimal.

### 2. Converting Repeating Decimals to Fractions
- **Pure repeating ($k$ repeating digits):**
  $$0.\overline{d_1 d_2 \dots d_k} = \frac{d_1 d_2 \dots d_k}{\underbrace{99\dots9}_{k \text{ nines}}}$$
- **Mixed repeating ($m$ non-repeating digits, $k$ repeating digits):** Let $x$ be the decimal. Multiply by $10^{m+k}$ and $10^m$ so the repeating tails align, then subtract:
  $$10^{m+k}x - 10^m x = \text{integer} \implies x = \frac{\text{integer}}{10^{m+k} - 10^m}$$

### 3. Rounding & Place Value
To round a decimal to a target place (tenths, hundredths, etc.), inspect **only the next digit** to the right:
- If that digit is $\ge 5$, round the target digit up by $1$ (carrying if needed).
- If that digit is $< 5$, keep the target digit unchanged and drop all digits to the right.

---

## Worked Examples

### Example 1: Adding Pure Repeating Decimals
> *Express $0.\overline{36} + 0.\overline{4}$ as a fraction in simplest form.*

Convert each repeating decimal using $9$'s in the denominator:
$$0.\overline{36} = \frac{36}{99} = \frac{4}{11}, \qquad 0.\overline{4} = \frac{4}{9}$$
Add the fractions using the common denominator $99$:
$$\frac{4}{11} + \frac{4}{9} = \frac{36 + 44}{99} = \mathbf{\frac{80}{99}}$$

---

### Example 2: Mixed Repeating Decimal to Fraction
> *Convert $0.2\overline{15}$ to a simplified fraction.*

Let $x = 0.2151515\dots$. There is $m = 1$ non-repeating digit and $k = 2$ repeating digits, so compute $1000x - 10x$:
$$1000x = 215.1515\dots$$
$$10x = 2.1515\dots$$
Subtracting cancels the repeating tail:
$$990x = 213 \implies x = \frac{213}{990} = \mathbf{\frac{71}{330}}$$

---

### Example 3: Terminating Test & Rounding
> *Between $\frac{7}{40}$ and $\frac{7}{24}$, which has a terminating decimal, and what is the repeating one rounded to the nearest hundredth?*

Factor the denominators:
- $40 = 2^3 \cdot 5$: only $2$'s and $5$'s, so $\frac{7}{40} = \frac{7 \cdot 25}{1000} = 0.175$ **terminates**.
- $24 = 2^3 \cdot 3$: has a factor of $3$, so $\frac{7}{24} = 0.291\overline{6}$ **repeats**.

To round $0.291\overline{6}$ to the nearest hundredth, check the thousandths digit ($1 < 5$), so it rounds down to $\mathbf{0.29}$.

---

## Quick Tips & Pitfalls
- **Reduce first before testing termination:** For example, $\frac{9}{30}$ has $30 = 2 \cdot 3 \cdot 5$, but reducing gives $\frac{3}{10}$, which terminates ($0.3$).
- **Don't double-round:** To round $0.2449$ to the nearest tenth, look directly at the hundredths digit ($4 < 5$) to get $0.2$; do *not* round to $0.245 \to 0.25 \to 0.3$.
- **Memorize common repeaters:** $\frac{1}{3} = 0.\overline{3}$, $\frac{1}{6} = 0.1\overline{6}$, $\frac{1}{9} = 0.\overline{1}$, $\frac{1}{11} = 0.\overline{09}$, and $\frac{1}{7} = 0.\overline{142857}$.

---

**Parent Topic:** [Fractions, Decimals & Number Sense](/math_tree/lesson/arith_fractions_decimals)
