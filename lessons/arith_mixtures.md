# Mixtures & Solutions

## Core Idea
Every mixture problem relies on conserving the pure ingredient (salt, acid, or total dollar value): the amount of pure substance in the final blend equals the sum of the pure amounts contributed by each component.

## Key Formulas

### 1. Mixture / Weighted Average Equation
Mixing $m_1$ units at concentration (or price) $c_1$ with $m_2$ units at $c_2$ produces $m_1 + m_2$ units at $c_{\text{mix}}$:
$$m_1 c_1 + m_2 c_2 = (m_1 + m_2) c_{\text{mix}}$$

### 2. Pure Solvent vs. Pure Solute
- Adding **pure water** (or a $0\%$ filler) contributes **$0$** pure solute ($c = 0$).
- Adding **pure solute** (e.g., pure salt or $100\%$ alcohol) contributes **$100\%$** of its mass/volume ($c = 1$).

### 3. Alligation (Balance-Point Ratio)
The component amounts are inversely proportional to their distances from the target concentration $c_{\text{mix}}$:
$$\frac{m_1}{m_2} = \frac{|c_{\text{mix}} - c_2|}{|c_1 - c_{\text{mix}}|}$$

---

## Worked Examples

### Example 1: Combining Two Solutions
> *How many liters of a $20\%$ acid solution must be mixed with $12$ liters of a $50\%$ acid solution to obtain a $30\%$ acid solution?*

Let $x$ be the liters of $20\%$ solution. Equate the total liters of pure acid:
$$0.20x + 0.50(12) = 0.30(x + 12)$$
$$0.2x + 6 = 0.3x + 3.6 \implies 2.4 = 0.1x \implies x = \mathbf{24\text{ liters}}$$

---

### Example 2: Dilution with Pure Water
> *A $200\text{-gram}$ solution is $15\%$ salt by mass. How many grams of pure water must be added to make it a $10\%$ salt solution?*

Compute the amount of pure salt, which stays constant when pure water is added:
$$\text{Pure salt} = 0.15 \times 200 = 30\text{ g}$$
Let $w$ be the grams of water added. The new total mass is $200 + w$, and salt is $10\%$ of it:
$$\frac{30}{200 + w} = 0.10 \implies 200 + w = 300 \implies w = \mathbf{100\text{ grams}}$$

---

### Example 3: Price Blend
> *A grocer mixes coffee beans costing $\$8/\text{kg}$ with beans costing $\$14/\text{kg}$ to make $30\text{ kg}$ of a blend worth $\$10/\text{kg}$. How many kilograms of the $\$8/\text{kg}$ beans are used?*

Let $x$ be the mass of the $\$8/\text{kg}$ beans, so $30 - x$ is the mass of the $\$14/\text{kg}$ beans. Equate total cost:
$$8x + 14(30 - x) = 10(30)$$
$$8x + 420 - 14x = 300 \implies -6x = -120 \implies x = \mathbf{20\text{ kg}}$$

---

## Quick Tips & Pitfalls
- **Track the invariant:** When evaporating or adding pure water, the mass of *salt/sugar* never changes; when adding pure acid, the amount of *water* never changes.
- **Check the bounds:** The final concentration $c_{\text{mix}}$ must always lie strictly between $c_1$ and $c_2$.
- **Alligation shortcut:** In Example 1, $30\%$ is $10\%$ away from $20\%$ and $20\%$ away from $50\%$, so the amounts are in a $20 : 10 = 2 : 1$ ratio—meaning $2 \times 12 = 24$ liters immediately.

---

**Parent Topic:** [Ratios, Proportions & Mixtures](/math_tree/lesson/arith_ratios_proportions)
