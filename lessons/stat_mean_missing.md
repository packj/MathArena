# Arithmetic Mean & Missing-Value Problems

## Core Idea
The **arithmetic mean** (average) of a list of numbers is their sum divided by how many numbers there are. In almost every competition problem, the winning move is to **convert the mean into the total sum** immediately: $\text{Sum} = \text{Mean} \times \text{Count}$.

## Key Formulas

### 1. Mean-Sum Triangle
$$\text{Mean} = \frac{\text{Sum of values}}{\text{Number of values}} \quad \Longleftrightarrow \quad \text{Sum} = \text{Mean} \times \text{Count}$$

### 2. Adding or Removing a Value
- If a list of $n$ numbers has mean $M$, its sum is $nM$.
- If a new value $x$ is **added**, the new sum is $nM + x$ and the new count is $n + 1$:
  $$M_{\text{new}} = \frac{nM + x}{n + 1}$$
- If a value $x$ is **removed**, the new sum is $nM - x$ and the new count is $n - 1$.

### 3. Balancing Deviations Shortcut
Because the mean is the balance point of the data, the sum of $(x_i - M)$ across all values is always $0$. When a new value is $d$ units above the old mean, that extra $+d$ gets **shared equally** among all $n + 1$ values!

---

## Worked Examples

### Example 1: Finding a Missing Test Score
> *Maya has an average score of $84$ on her first $4$ tests. What score does she need on her $5^{\text{th}}$ test to raise her average to $86$?*

Convert both averages to sums:
- Sum of first $4$ tests $= 4 \times 84 = 336$.
- Target sum of $5$ tests $= 5 \times 86 = 430$.

Required $5^{\text{th}}$ test score:
$$430 - 336 = \mathbf{94}$$

*(Deviation check: to raise $4$ old scores by $2$ points each and still sit at $86$, the $5^{\text{th}}$ test needs $86 + 4(2) = 94$.)*

---

### Example 2: Removing a Number
> *The mean of $7$ numbers is $15$. When one number is removed, the mean of the remaining $6$ numbers becomes $13$. What number was removed?*

Compute the before-and-after sums:
- Original sum of $7$ numbers $= 7 \times 15 = 105$.
- Remaining sum of $6$ numbers $= 6 \times 13 = 78$.

Removed number:
$$105 - 78 = \mathbf{27}$$

---

### Example 3: Maximizing One Value Given a Mean
> *Five distinct positive integers have a mean of $10$. What is the largest possible value of the greatest integer?*

The sum of the five integers is $5 \times 10 = 50$. To make the largest integer as big as possible, make the other four **distinct positive integers** as small as possible: $1, 2, 3, 4$.

Their sum is $1 + 2 + 3 + 4 = 10$, so the largest possible value is:
$$50 - 10 = \mathbf{40}$$

---

## Quick Tips & Pitfalls
- **Always multiply first:** As soon as you read "the average of $n$ numbers is $M$," write down $\text{Sum} = nM$.
- **Watch for "distinct" and "positive":** In max/min mean problems, check whether values can be $0$, negative, or repeated!
- **Don't average two averages without group sizes:** If two groups have different sizes, you cannot just take $\frac{M_1 + M_2}{2}$—you must add their total sums and divide by the total count.

---

**Parent Topic:** [Averages & Central Tendency](/math_tree/lesson/stat_averages)
