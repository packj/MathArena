# Complementary & Conditional Probability

## Core Idea
When an event is messy to count directly (especially phrases like **"at least one"**), compute the probability of its **complement** and subtract from $1$. When you are **given** extra information, restrict your attention to the reduced sample space—or use Bayes' Theorem to reverse the conditioning.

## Key Formulas

### 1. Complementary Probability
For any event $A$ and its complement $A^c$ ("not $A$"):
$$P(A) = 1 - P(A^c)$$
- **Classic trigger:** $P(\text{at least one}) = 1 - P(\text{none})$.

### 2. Conditional Probability
The probability of $A$ **given** that $B$ has occurred (with $P(B) > 0$) is:
$$P(A \mid B) = \frac{P(A \cap B)}{P(B)}$$
When all outcomes are equally likely, simply shrink the sample space to $B$: $P(A \mid B) = \frac{|A \cap B|}{|B|}$.

### 3. Law of Total Probability & Bayes' Rule
If $B_1, B_2$ partition the sample space (for example, choosing Box A or Box B):
$$P(A) = P(B_1)P(A \mid B_1) + P(B_2)P(A \mid B_2)$$
$$P(B_1 \mid A) = \frac{P(B_1)P(A \mid B_1)}{P(A)}$$

---

## Worked Examples

### Example 1: Complementary Probability ("At Least One")
> *A fair $6$-sided die is rolled $3$ times. What is the probability of rolling **at least one** $6$?*

The complement of "at least one $6$" is "no $6$'s in all $3$ rolls":
$$P(\text{no } 6) = \frac{5}{6} \times \frac{5}{6} \times \frac{5}{6} = \frac{125}{216}$$
Subtract from $1$:
$$P(\text{at least one } 6) = 1 - \frac{125}{216} = \mathbf{\frac{91}{216}}$$

---

### Example 2: Conditional Probability via Reduced Sample Space
> *Two fair $6$-sided dice are rolled, and you are told that the sum is $8$. What is the probability that at least one die shows a $3$?*

Restrict the sample space to the pairs whose sum is $8$:
$$(2, 6),\quad (3, 5),\quad (4, 4),\quad (5, 3),\quad (6, 2)$$
There are $5$ equally likely outcomes in this reduced space, and $2$ of them contain a $3$—namely $(3, 5)$ and $(5, 3)$. Thus:
$$P(\text{at least one } 3 \mid \text{sum} = 8) = \mathbf{\frac{2}{5}}$$

---

### Example 3: Bayes-Style Update
> *Box A contains $2$ red and $3$ blue balls. Box B contains $4$ red and $1$ blue ball. A box is chosen at random (each with probability $\frac{1}{2}$), and one ball is drawn. If the ball is red, what is the probability that it came from Box B?*

Find the total probability of drawing a red ball:
$$P(\text{Red}) = \frac{1}{2}\cdot\frac{2}{5} + \frac{1}{2}\cdot\frac{4}{5} = \frac{1}{5} + \frac{2}{5} = \frac{3}{5}$$
Now divide the Box B contribution by $P(\text{Red})$:
$$P(\text{Box B} \mid \text{Red}) = \frac{P(\text{Box B and Red})}{P(\text{Red})} = \frac{2/5}{3/5} = \mathbf{\frac{2}{3}}$$

---

## Quick Tips & Pitfalls
- **Spot "at least one":** Whenever you see "at least one," immediately test whether $1 - P(\text{none})$ is faster than adding multiple cases.
- **$P(A \mid B) \ne P(B \mid A)$:** Knowing the ball is red makes Box B more likely ($2/3$), whereas knowing it came from Box B gives red with probability $4/5$. Keep the "given" condition in the denominator!
- **Equally likely shortcuts:** For finite equally likely spaces (like dice or cards), listing the reduced sample space $B$ is often faster and less error-prone than computing $P(A \cap B)$ and $P(B)$ separately.

---

**Parent Topic:** [Discrete Probability](/math_tree/lesson/prob_discrete)
