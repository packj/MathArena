# Weighted Averages & Combining Groups

## Core Idea
You **cannot** average two group averages directly unless the groups have the **exact same size**. Instead, always convert averages back into **totals** ($\text{Sum} = \text{Count} \times \text{Average}$), add the totals, and divide by the combined count.

## Key Formulas

### 1. Combining Groups of Different Sizes
If Group 1 has $n_1$ items with mean $\bar{x}_1$ and Group 2 has $n_2$ items with mean $\bar{x}_2$:
$$\bar{x}_{\text{combined}} = \frac{n_1 \bar{x}_1 + n_2 \bar{x}_2}{n_1 + n_2}$$

### 2. Weighted Average (Percents or Weights)
When scores $x_1, x_2, \dots, x_k$ have weights $w_1, w_2, \dots, w_k$:
$$\text{Weighted Average} = \frac{w_1 x_1 + w_2 x_2 + \dots + w_k x_k}{w_1 + w_2 + \dots + w_k}$$
*(When weights are percentages summing to $100\% = 1$, the denominator is $1$.)*

### 3. Adding or Removing an Item
If $n$ numbers have mean $m$, their sum is $nm$. Adding a new value $v$ gives a new mean of:
$$m_{\text{new}} = \frac{nm + v}{n + 1}$$

---

## Worked Examples

### Example 1: Combining Two Classes
> *In a math class, the $12$ boys scored an average of $85$ on a test, and the $18$ girls scored an average of $90$. What is the average score of the entire class?*

Compute the total points for each group, then divide by the total number of students:
$$\text{Total points} = 12(85) + 18(90) = 1020 + 1620 = 2640$$
$$\text{Total students} = 12 + 18 = 30$$
$$\text{Class average} = \frac{2640}{30} = \mathbf{88}$$

---

### Example 2: Weighted Course Grades
> *A course grade is weighted as $30\%$ homework, $30\%$ midterm, and $40\%$ final exam. Maya has $90$ in homework and $80$ on the midterm. What minimum score does she need on the final exam to earn an overall grade of $85$?*

Let $x$ be Maya's final exam score. Set up the weighted sum equation:
$$0.30(90) + 0.30(80) + 0.40x = 85$$
$$27 + 24 + 0.40x = 85$$
$$51 + 0.40x = 85 \implies 0.40x = 34 \implies x = \frac{34}{0.4} = \mathbf{85}$$

---

### Example 3: Finding the Original Group Size
> *A list of numbers has a mean of $20$. When the number $38$ is appended to the list, the new mean becomes $22$. How many numbers were in the original list?*

Let $n$ be the number of values in the original list. Then the original sum is $20n$. After adding $38$, there are $n + 1$ numbers with sum $22(n + 1)$:
$$20n + 38 = 22(n + 1)$$
$$20n + 38 = 22n + 22 \implies 16 = 2n \implies n = \mathbf{8}$$

---

## Quick Tips & Pitfalls
- **Never average averages blindly:** In Example 1, $\frac{85 + 90}{2} = 87.5$ is wrong because there are more girls ($18$) than boys ($12$); the true average ($88$) is pulled closer to $90$.
- **Always use "Sum = Count $\times$ Mean":** Turning every mean into a sum immediately turns word problems into simple linear equations.
- **Sanity-check with bounds:** A weighted average must always lie strictly between the smallest and largest group means (unless all groups have the same mean).

---

**Parent Topic:** [Averages & Central Tendency](/math_tree/lesson/stat_averages)
