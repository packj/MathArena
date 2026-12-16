# Unit Conversions & Dimensional Analysis

## Core Idea
Dimensional analysis treats units like algebraic factors that cancel out. By multiplying a quantity by a chain of conversion factors equal to $1$—and squaring or cubing factors when converting area or volume—you can convert any length, time, currency, or compound rate without guessing whether to multiply or divide.

## Key Formulas

### 1. Conversion Factors (Multiplying by $1$)
Write each equivalence as a fraction with the **old unit in the opposite position** so it cancels:
$$\text{quantity in A} \times \frac{\text{amount in B}}{\text{amount in A}} = \text{quantity in B}$$

### 2. Area & Volume Unit Scaling
If $1\text{ unit}_A = c\text{ unit}_B$, then:
$$1\text{ unit}_A^2 = c^2\text{ unit}_B^2, \qquad 1\text{ unit}_A^3 = c^3\text{ unit}_B^3$$

### 3. Compound Rates
Convert the numerator unit and denominator unit separately in one chain. For speed, a handy shortcut is:
$$1\text{ m/s} = 3.6\text{ km/hr} \qquad \left(\text{since } \frac{3600\text{ s}}{1\text{ hr}} \cdot \frac{1\text{ km}}{1000\text{ m}} = \frac{18}{5}\right)$$

---

## Worked Examples

### Example 1: Compound Rate Conversion
> *Convert $72\text{ km/hr}$ to $\text{m/s}$.*

Set up conversion factors so $\text{km}$ and $\text{hr}$ cancel:
$$72\ \frac{\text{km}}{\text{hr}} \times \frac{1000\text{ m}}{1\text{ km}} \times \frac{1\text{ hr}}{3600\text{ s}} = 72 \times \frac{1000}{3600}\ \frac{\text{m}}{\text{s}} = 72 \times \frac{5}{18} = \mathbf{20\text{ m/s}}$$

---

### Example 2: Area Unit Conversion
> *A rectangular patio has an area of $5\text{ square yards}$. What is its area in square inches? (Use $1\text{ yard} = 3\text{ feet}$ and $1\text{ foot} = 12\text{ inches}$.)*

First find the linear conversion: $1\text{ yd} = 3 \times 12 = 36\text{ in}$.
Square the factor for area:
$$1\text{ yd}^2 = 36^2\text{ in}^2 = 1296\text{ in}^2$$
Multiply by $5$:
$$5\text{ yd}^2 \times \frac{1296\text{ in}^2}{1\text{ yd}^2} = \mathbf{6480\text{ in}^2}$$

---

### Example 3: Chained Currency Conversion
> *If $1\text{ dollar} = 0.80\text{ euros}$ and $1\text{ euro} = 150\text{ yen}$, how many dollars are equivalent to $6000\text{ yen}$?*

Chain the unit factors so $\text{yen}$ and $\text{euros}$ cancel:
$$6000\text{ yen} \times \frac{1\text{ euro}}{150\text{ yen}} \times \frac{1\text{ dollar}}{0.80\text{ euro}} = \frac{6000}{150 \times 0.80}\text{ dollars} = \frac{6000}{120} = \mathbf{50\text{ dollars}}$$

---

## Quick Tips & Pitfalls
- **Always square/cube for area/volume:** $1\text{ m} = 100\text{ cm}$ means $1\text{ m}^2 = 10{,}000\text{ cm}^2$ and $1\text{ m}^3 = 1{,}000{,}000\text{ cm}^3$—never multiply an area by $100$.
- **Let the units guide you:** If your units don't cancel to leave the target unit (e.g., you get $\text{s/m}$ instead of $\text{m/s}$), flip that conversion factor.
- **Sanity-check the size:** Converting to a *smaller* unit (like yards to inches) must give a *larger* number.

---

**Parent Topic:** [Ratios, Proportions & Mixtures](/math_tree/lesson/arith_ratios_proportions)
