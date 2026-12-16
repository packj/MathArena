# Median, Mode, Range & Spread

## Core Idea
Statistics problems in math competitions rarely ask you to just compute a mean or median—instead, they give you summary statistics (median, mode, range, mean) and ask you to **pin down unknown data values** or **maximize/minimize** a quantity.

## Key Formulas

### 1. Measures of Center (for a sorted list $x_1 \le x_2 \le \dots \le x_n$)
- **Mean:** $\bar{x} = \frac{x_1 + x_2 + \dots + x_n}{n}$ *(use $\text{Sum} = n \cdot \bar{x}$)*.
- **Median:** The middle value when $n$ is odd ($x_{(n+1)/2}$), or the average of the two middle values when $n$ is even.
- **Mode:** The most frequently occurring value(s). A **unique mode** must appear strictly more times than any other value.

### 2. Measures of Spread
- **Range:** $\text{Range} = x_{\max} - x_{\min}$.
- **Quartiles & IQR:** Split the sorted data into a lower half and upper half (excluding the median itself if $n$ is odd). The medians of those halves are $Q_1$ and $Q_3$, and the **interquartile range** is:
  $$\text{IQR} = Q_3 - Q_1$$

### 3. Capture-Recapture Sampling
If $T$ items are tagged in a population of size $N$, and a random sample of size $s$ contains $t$ tagged items:
$$\frac{t}{s} \approx \frac{T}{N}$$

---

## Worked Examples

### Example 1: Constraining Unknowns with Mode, Median & Mean
> *Five positive integers have a unique mode of $7$, a median of $6$, and a mean of $5$. What is the greatest possible range of the five integers?*

Write the five integers in non-decreasing order: $a \le b \le c \le d \le e$.
1. **Median:** $c = 6$.
2. **Unique mode of $7$:** Since $c = 6$ and $7 > 6$, the value $7$ must appear at least twice, forcing $d = 7$ and $e = 7$.
3. **Mean of $5$:** The sum is $5 \times 5 = 25$, so:
   $$a + b + 6 + 7 + 7 = 25 \implies a + b = 5$$
4. **Unique mode check:** Since $7$ appears twice and is the *unique* mode, $a$ and $b$ cannot be equal. With $a < b$ positive integers summing to $5$, $(a, b)$ can be $(1, 4)$ or $(2, 3)$.

To maximize the range $e - a = 7 - a$, choose $a = 1$:
$$\text{Greatest range} = 7 - 1 = \mathbf{6}$$

---

### Example 2: Finding Quartiles & Interquartile Range
> *Find the interquartile range (IQR) of the data set $\{3, 7, 8, 12, 14, 15, 19, 21, 24\}$.*

The $9$ numbers are already sorted. The median is the $5^{\text{th}}$ value, $14$. Exclude $14$ to form the lower and upper halves:
- **Lower half:** $\{3, 7, 8, 12\} \implies Q_1 = \frac{7 + 8}{2} = 7.5$.
- **Upper half:** $\{15, 19, 21, 24\} \implies Q_3 = \frac{19 + 21}{2} = 20$.

Subtract to find the IQR:
$$\text{IQR} = Q_3 - Q_1 = 20 - 7.5 = \mathbf{12.5}$$

---

### Example 3: Capture-Recapture Sampling
> *A biologist catches $40$ fish in a lake, tags them, and releases them. Later, she catches $50$ fish and finds that $8$ of them are tagged. Estimate the total number of fish in the lake.*

Set the sample proportion equal to the population proportion:
$$\frac{8}{50} = \frac{40}{N}$$
Cross-multiply and solve for $N$:
$$8N = 2000 \implies N = \mathbf{250}$$

---

## Quick Tips & Pitfalls
- **Sort first:** Never compute a median or quartile without sorting the list from least to greatest.
- **"Unique mode" is a strong constraint:** If the unique mode appears twice, *no other number* in the list can repeat! That immediately prevents ties like $(2, 2)$ or $(1, 1)$.
- **Positive vs. non-negative:** Check whether $0$ is allowed in unknown-integer problems ("positive integers" means $\ge 1$; "non-negative integers" includes $0$).

---

**Parent Topic:** [Averages & Central Tendency](/math_tree/lesson/stat_averages)
