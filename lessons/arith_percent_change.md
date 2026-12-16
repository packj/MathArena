# Percent Increase, Decrease & Successive Changes

## Core Idea
Percent changes are **multiplicative**, not additive. Increasing a quantity by $p\%$ multiplies it by $(1 + \frac{p}{100})$, and decreasing it by $p\%$ multiplies it by $(1 - \frac{p}{100})$. Because you multiply rather than add, a $+20\%$ change followed by a $-20\%$ change does **not** return you to the original value!

## Key Formulas

### 1. Multiplier Method
- **Increase by $p\%$:** $\text{New} = \text{Original} \times \left(1 + \frac{p}{100}\right)$
- **Decrease by $p\%$:** $\text{New} = \text{Original} \times \left(1 - \frac{p}{100}\right)$
- **Percent change from $A$ to $B$:**
  $$\text{Percent Change} = \frac{B - A}{A} \times 100\%$$

### 2. Successive Percent Changes
If a quantity changes by $a\%$ and then by $b\%$, multiply the two factors:
$$\text{Final} = \text{Original} \times \left(1 + \frac{a}{100}\right)\left(1 + \frac{b}{100}\right)$$
(Use negative values for decreases.)

### 3. Reverse Percent Problems
To find the **original** value before a $+p\%$ increase or $-p\%$ decrease, **divide** by the multiplier instead of subtracting/adding $p\%$ of the new value:
$$\text{Original} = \frac{\text{New}}{1 \pm \frac{p}{100}}$$

---

## Worked Examples

### Example 1: Successive Increase and Decrease
> *A jacket originally costs $\$100$. Its price is increased by $20\%$, and then the new price is decreased by $20\%$. What is the final price?*

Apply the two multipliers in sequence:
$$\text{Final Price} = 100 \times (1 + 0.20) \times (1 - 0.20) = 100 \times 1.2 \times 0.8 = \mathbf{\$96}$$

*(Notice it dropped by $4\%$, not $0\%$, because the $20\%$ decrease applied to the larger $\$120$ price!)*

---

### Example 2: Reverse Percent (Finding the Original Price)
> *After a $25\%$ discount, a bicycle sells for $\$180$. What was its original price?*

A $25\%$ discount means you pay $1 - 0.25 = 0.75$ of the original price $P$:
$$0.75 P = 180 \implies P = \frac{180}{0.75} = \frac{180}{3/4} = \mathbf{\$240}$$

---

### Example 3: Combining Percent Changes on Length and Width
> *The length of a rectangle is increased by $30\%$ and its width is decreased by $10\%$. By what percent does its area change?*

Since $\text{Area} = L \times W$, multiply the two scale factors:
$$\text{New Area} = (1.30 L) \times (0.90 W) = 1.17 \, LW$$
The factor $1.17$ corresponds to a **$\mathbf{17\%}$ increase**.

---

## Quick Tips & Pitfalls
- **Pick $100$ when no starting value is given:** Setting the initial amount to $100$ turns multipliers directly into percents.
- **Keep the base straight:** "A is $25\%$ more than B" means $A = 1.25B$, so $B = \frac{4}{5}A = 0.80A$—meaning B is **$20\%$ less** than A, not $25\%$ less!
- **Order doesn't matter for successive changes:** Since multiplication is commutative, $+30\%$ then $-10\%$ gives the exact same result as $-10\%$ then $+30\%$.

---

**Parent Topic:** [Percents & Financial Math](/math_tree/lesson/arith_percents)
