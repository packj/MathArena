# Simple Ratios & Scaling

## Core Idea
A ratio compares the relative sizes of two or more quantities. By introducing a single scale factor $k$—representing the size of "one part"—you can convert any part-to-part ratio into exact counts, totals, or chained comparisons.

## Key Formulas

### 1. Part-to-Part vs. Part-to-Whole
If two quantities are in the ratio $a : b$, write them as $ak$ and $bk$ for some multiplier $k > 0$:
- **Total:** $(a + b)k$
- **Fractions of the whole:** $\frac{a}{a + b}$ and $\frac{b}{a + b}$

### 2. Chaining Ratios
To combine $A : B = x : y$ and $B : C = z : w$ into $A : B : C$:
- Find $M = \text{lcm}(y, z)$.
- Scale the first ratio so $B = M$, and scale the second ratio so $B = M$.

### 3. Proportional Sharing
To divide a total $T$ in the ratio $a : b : c$:
$$k = \frac{T}{a + b + c}, \qquad \text{shares are } ak,\ bk,\ ck$$

---

## Worked Examples

### Example 1: Part-to-Part to Difference
> *A bag contains red and blue marbles in the ratio $3 : 5$. If there are $40$ marbles in total, how many more blue marbles than red marbles are there?*

Let red $= 3k$ and blue $= 5k$. The total is $3k + 5k = 8k = 40$, so each part is $k = 5$ marbles.
The difference between blue and red is $5k - 3k = 2k = 2(5) = \mathbf{10}$.

---

### Example 2: Chaining Two Ratios
> *If $A : B = 2 : 3$ and $B : C = 4 : 5$, find $A : B : C$ in simplest integer form.*

The shared quantity $B$ appears as $3$ in the first ratio and $4$ in the second. Their least common multiple is $\text{lcm}(3, 4) = 12$:
- Scale $A : B = 2 : 3$ by $4$: $A : B = 8 : 12$.
- Scale $B : C = 4 : 5$ by $3$: $B : C = 12 : 15$.

Now $B$ matches in both, giving $A : B : C = \mathbf{8 : 12 : 15}$.

---

### Example 3: Changing a Ratio
> *The ratio of boys to girls in a club is $3 : 4$. After $6$ more boys join, the ratio becomes $9 : 10$. How many girls are in the club?*

Let the initial numbers of boys and girls be $3k$ and $4k$. Adding $6$ boys gives:
$$\frac{3k + 6}{4k} = \frac{9}{10}$$
Cross-multiply to solve for $k$:
$$10(3k + 6) = 36k \implies 30k + 60 = 36k \implies 6k = 60 \implies k = 10$$
Thus, there are $4k = 4(10) = \mathbf{40}$ girls in the club.

---

## Quick Tips & Pitfalls
- **Track what stays constant:** When boys join a club, the number of girls does *not* change—use that invariant to set up your equation.
- **Part-to-part is not a fraction of the whole:** A $3 : 5$ ratio means $\frac{3}{8}$ and $\frac{5}{8}$ of the total, *not* $\frac{3}{5}$.
- **Keep units consistent:** Before writing a ratio like $45\text{ minutes} : 2\text{ hours}$, convert both to the same unit ($45 : 120 = 3 : 8$).

---

**Parent Topic:** [Ratios, Proportions & Mixtures](/math_tree/lesson/arith_ratios_proportions)
