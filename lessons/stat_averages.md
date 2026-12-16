# Averages & Central Tendency

## Big Picture
When someone asks for the "typical" value in a list of numbers, there isn't just one answer. Depending on the question, "typical" can mean the **mean** (the fair-share balance point), the **median** (the middle value in sorted order), or the **mode** (the most frequent value). Contest problems love mixing these three ideas together—or giving you only partial information and asking you to reconstruct a missing number.

## Core Ideas & Toolkit
1. **Convert Mean to Sum:** Almost every mean problem becomes easy the moment you multiply:
   $$\text{Sum} = \text{Mean} \times \text{Count}$$
   Adding, removing, or replacing a number just shifts the sum.
2. **Sort for Median, Count for Mode:** Order the data from least to greatest to find the **median** (the middle number, or the average of the two middle numbers when the count is even). The **mode** is the value that appears most often.
3. **Weight by Group Size:** When combining two groups of sizes $n_1$ and $n_2$ with means $M_1$ and $M_2$, the combined mean is *not* $\frac{M_1 + M_2}{2}$ unless $n_1 = n_2$. Instead, add the group sums:
   $$M_{\text{total}} = \frac{n_1 M_1 + n_2 M_2}{n_1 + n_2}$$

## How It Connects
Imagine a list of five positive integers where the median is $8$, the unique mode is $5$, and the mean is $9$. From the mean, the total sum must be $5 \times 9 = 45$. Since $5$ is the unique mode and $8$ sits in the middle, the sorted list starts $5, 5, 8, \dots$—leaving $45 - 18 = 27$ for the last two numbers! Combining sum, order, and frequency locks down unknown values fast.

---

## Outline & Navigation
- [Arithmetic Mean & Missing-Value Problems](/math_tree/lesson/stat_mean_missing) — Computing averages and finding added, removed, or missing values from mean changes.
- [Median, Mode, Range & Spread](/math_tree/lesson/stat_median_mode) — Constraining unknown values using median, mode, range, quartiles, and basic sampling.
- [Weighted Averages & Combining Groups](/math_tree/lesson/stat_weighted_avg) — Combining group means of different sizes and solving weighted-score problems.

**Parent Topic:** [Statistics](/math_tree/lesson/statistics)
