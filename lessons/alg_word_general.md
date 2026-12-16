# General Linear Modeling

## Core Idea
Most competition word problems don't come labeled as "age" or "coin" problems—instead, they describe mixtures, sequential fractions, or round-trip motion. The universal strategy is to **define one variable $x$**, **track units carefully**, and **write an equation equating two ways of expressing the same total** (total acid, total distance, total time, or total cost).

## Key Formulas

### 1. Sequential Fractions ("Fraction of the Remainder")
If a quantity $L$ loses a fraction $f_1$ in step 1 and then a fraction $f_2$ **of what remains** in step 2, the amount left is:
$$\text{Remaining} = L(1 - f_1)(1 - f_2)$$
*(Do **not** add $f_1 + f_2$ unless both fractions are of the original whole!)*

### 2. Mixture Problems
When mixing two solutions of concentrations $c_1$ and $c_2$ with amounts $V_1$ and $V_2$, track the **pure substance**:
$$c_1 V_1 + c_2 V_2 = c_{\text{mix}}(V_1 + V_2)$$

### 3. Uniform Motion ($d = r \cdot t$)
- **Distance:** $d = r \cdot t$, **Time:** $t = \frac{d}{r}$, **Rate:** $r = \frac{d}{t}$.
- For round-trip problems where the distance $d$ is the same each way, set up the **total time** equation:
  $$\frac{d}{r_1} + \frac{d}{r_2} = T_{\text{total}}$$

---

## Worked Examples

### Example 1: Fraction of the Remainder
> *A hiker walks $\frac{1}{3}$ of a trail on Day 1, $\frac{2}{5}$ of the remaining trail on Day 2, and the final $12$ miles on Day 3. How many miles long is the entire trail?*

Let $L$ be the total length of the trail in miles:
- After Day 1, the fraction remaining is $1 - \frac{1}{3} = \frac{2}{3}$, so $\frac{2}{3}L$ remains.
- On Day 2, she walks $\frac{2}{5}$ of what remains, leaving $1 - \frac{2}{5} = \frac{3}{5}$ of $\frac{2}{3}L$:
  $$\frac{3}{5} \left(\frac{2}{3}L\right) = \frac{2}{5}L$$

This remaining amount is the $12$ miles walked on Day 3:
$$\frac{2}{5}L = 12 \implies L = 12 \cdot \frac{5}{2} = \mathbf{30}$$

---

### Example 2: Acid Mixture
> *How many liters of a $20\%$ acid solution must be mixed with $12$ liters of a $50\%$ acid solution to obtain a $30\%$ acid solution?*

Let $x$ be the number of liters of the $20\%$ solution. Equate the total liters of pure acid before and after mixing:
$$0.20x + 0.50(12) = 0.30(x + 12)$$
Multiply by $10$ to clear decimals:
$$2x + 60 = 3(x + 12)$$
$$2x + 60 = 3x + 36 \implies x = \mathbf{24}$$
*(Check: $24$ L at $20\%$ gives $4.8$ L acid, $12$ L at $50\%$ gives $6$ L acid; total $10.8$ L acid in $36$ L $= 30\%$.)*

---

### Example 3: Round-Trip Motion
> *A cyclist rides from town $A$ to town $B$ at $15\text{ mph}$ and immediately returns along the same route at $10\text{ mph}$. If the entire round trip takes $5$ hours, what is the distance between town $A$ and town $B$?*

Let $d$ be the one-way distance in miles. Using $t = d / r$:
$$\frac{d}{15} + \frac{d}{10} = 5$$
Multiply through by $\text{lcm}(15, 10) = 30$:
$$2d + 3d = 150 \implies 5d = 150 \implies d = \mathbf{30}$$
The distance between the towns is $\mathbf{30}$ miles.

---

## Quick Tips & Pitfalls
- **Watch for "of the remainder":** $\frac{1}{3}$ of the whole followed by $\frac{2}{5}$ of the *remainder* is not $\frac{1}{3} + \frac{2}{5}$; always multiply the remaining fractions.
- **Average speed is not $\frac{r_1 + r_2}{2}$:** In Example 3, the round-trip distance is $60$ miles in $5$ hours, giving an average speed of $12\text{ mph}$ (not $12.5\text{ mph}$), because more time is spent at the slower speed.
- **Keep units consistent:** Convert minutes to hours (when speed is in $\text{mph}$) and percents to decimals (or multiply all terms by $100$) before solving.

---

**Parent Topic:** [Linear Word Problems](/math_tree/lesson/alg_linear_word)
