# Charts, Graphs & Tables Interpretation

## Core Idea
Visual data displays—pie charts, stem-and-leaf plots, bar charts, line graphs, and histograms—summarize large data sets compactly. The key skill is **reading the scale, key, or interval boundaries accurately** before computing percentages, medians, or averages.

## Key Formulas

### 1. Pie Charts (Circle Graphs)
A full circle has $360^\circ$ and represents $100\%$ of the total count $N$:
$$\frac{\text{Sector Angle}}{360^\circ} = \frac{\text{Category Count}}{N} = \text{Category Percent}$$

### 2. Stem-and-Leaf Plots
Each row splits a number into a **stem** (leading digit(s)) and **leaves** (final digit), already sorted in increasing order. Always check the **key** (e.g., `4 | 2` means $42$, or sometimes $4.2$).

### 3. Histograms & Bar Charts
- **Bar charts** show counts for *discrete categories*.
- **Histograms** group *numerical data into intervals* (bins). A bar of height $h$ over an interval $[a, b]$ means $h$ data values fall in that interval (not that all $h$ values equal $a$ or $b$).

---

## Worked Examples

### Example 1: Pie Chart Sector Angles
> *A survey of $240$ students on their favorite sport is displayed in a pie chart. Soccer has a central angle of $150^\circ$, Basketball has $90^\circ$, Track has $75^\circ$, and Swimming makes up the rest. How many students chose Swimming?*

Find the central angle for Swimming by subtracting from $360^\circ$:
$$360^\circ - (150^\circ + 90^\circ + 75^\circ) = 360^\circ - 315^\circ = 45^\circ$$
Multiply that fraction of the circle by the $240$ students:
$$\text{Swimming} = \frac{45^\circ}{360^\circ} \times 240 = \frac{1}{8} \times 240 = \mathbf{30}$$

---

### Example 2: Median from a Stem-and-Leaf Plot
> *The stem-and-leaf plot below shows $10$ quiz scores (where `4 | 2` represents $42$):*
> - *Stem `4`: `2, 5, 9`*
> - *Stem `5`: `0, 3, 3, 7`*
> - *Stem `6`: `1, 4, 8`*
>
> *What is the median quiz score?*

Read off the $10$ scores in sorted order:
$$42,\ 45,\ 49,\ 50,\ 53,\ 53,\ 57,\ 61,\ 64,\ 68$$
Because $n = 10$ is even, average the $5^{\text{th}}$ and $6^{\text{th}}$ values:
$$\text{Median} = \frac{53 + 53}{2} = \mathbf{53}$$

---

### Example 3: Reading a Histogram
> *A histogram summarizes the number of books read by students over the summer:*
> - *$0$–$2$ books: $6$ students*
> - *$3$–$5$ books: $12$ students*
> - *$6$–$8$ books: $8$ students*
> - *$9$–$11$ books: $4$ students*
>
> *What percent of the students read at least $6$ books?*

Find the total number of students and the number in the "$6$ or more" intervals:
- **Total students:** $6 + 12 + 8 + 4 = 30$.
- **At least $6$ books** ($6$–$8$ or $9$–$11$): $8 + 4 = 12$.

Convert to a percentage:
$$\frac{12}{30} = \frac{2}{5} = \mathbf{40\%}$$

---

## Quick Tips & Pitfalls
- **Check the key and axis units:** A stem-and-leaf key could mean $42$ or $4.2$, and a bar chart's $y$-axis might be in *thousands* or *percents* rather than raw counts.
- **Repeated leaves count separately:** In Example 2, `3, 3` on stem `5` means **two** scores of $53$, not one.
- **Line graph slopes:** When a line graph asks for the "greatest rate of increase," look for the **steepest** upward segment, not necessarily the highest point on the graph.

---

**Parent Topic:** [Data, Spread & Sampling](/math_tree/lesson/stat_data_spread)
