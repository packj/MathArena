# Discounts, Taxes, Profit & Interest

## Core Idea
Financial word problems apply percent multipliers to money: markups, taxes, and interest multiply upward, while discounts multiply downward. Keeping track of *which* price each percent applies to—cost, tag price, or principal—prevents stacking errors.

## Key Formulas

### 1. Markup, Discount & Sales Tax
- **Markup** of $m\%$ on cost $C$: $\text{Tag Price} = C\left(1 + \frac{m}{100}\right)$
- **Discount** of $d\%$ on tag price $P$: $\text{Sale Price} = P\left(1 - \frac{d}{100}\right)$
- **Sales tax** of $t\%$ on sale price $S$: $\text{Final Total} = S\left(1 + \frac{t}{100}\right)$

### 2. Profit & Profit Margin
$$\text{Profit} = \text{Revenue} - \text{Cost}, \qquad \text{Percent Profit (on cost)} = \frac{\text{Profit}}{\text{Cost}} \times 100\%$$

### 3. Simple vs. Compound Interest
For principal $P$, annual interest rate $r$ (as a decimal), and $t$ years:
- **Simple interest:** $I = Prt$, total amount $A = P(1 + rt)$.
- **Compound interest** ($n$ times per year): $A = P\left(1 + \frac{r}{n}\right)^{nt}$ (for annual compounding, $n = 1$, so $A = P(1 + r)^t$).

---

## Worked Examples

### Example 1: Discount Followed by Sales Tax
> *An $\$80$ coat is on sale for $25\%$ off, and a $10\%$ sales tax is added to the discounted price. What is the final total?*

Apply the $25\%$ discount first:
$$\text{Sale Price} = 80 \times (1 - 0.25) = 80 \times 0.75 = \$60$$
Now add the $10\%$ sales tax to the sale price:
$$\text{Final Total} = 60 \times 1.10 = \mathbf{\$66}$$

---

### Example 2: Markup, Discount & Profit
> *A store buys a lamp for $\$40$, marks up the price by $50\%$ to set the tag price, and then offers a $20\%$ discount off the tag price. What is the store's percent profit on cost?*

Find the tag price and final sale price:
$$\text{Tag Price} = 40 \times 1.50 = \$60, \qquad \text{Sale Price} = 60 \times 0.80 = \$48$$
The dollar profit is $48 - 40 = \$8$, so the percent profit on cost is:
$$\frac{8}{40} \times 100\% = \mathbf{20\%}$$

---

### Example 3: Simple vs. Compound Interest
> *$\$1000$ is invested at $10\%$ annual interest for $2$ years. How much more does it earn with annual compounding than with simple interest?*

Compute each total after $2$ years:
- **Simple interest:** $I_{\text{simple}} = 1000 \times 0.10 \times 2 = \$200$.
- **Compound interest:** $A_{\text{comp}} = 1000(1 + 0.10)^2 = 1000 \times 1.21 = \$1210$, so $I_{\text{comp}} = 1210 - 1000 = \$210$.

The compound-interest account earns $210 - 200 = \mathbf{\$10}$ more.

---

## Quick Tips & Pitfalls
- **Discount and tax commute:** $P \times 0.75 \times 1.10 = P \times 1.10 \times 0.75$, so applying tax before or after a percentage discount gives the same total.
- **Never subtract discount % from markup %:** A $50\%$ markup followed by a $20\%$ discount is $1.50 \times 0.80 = 1.20$ ($20\%$ profit), *not* $50\% - 20\% = 30\%$.
- **Check the rate format:** Convert $6\%$ to $0.06$ (not $0.6$) in $I = Prt$ and $A = P(1+r)^t$.

---

**Parent Topic:** [Percents & Financial Math](/math_tree/lesson/arith_percents)
