# Single-Stage & Equally Likely Outcomes

## Core Idea
When every outcome in a sample space is **equally likely**, probability turns directly into a counting problem: find the number of **favorable** outcomes and divide by the **total** number of possible outcomes.

## Key Formulas

### 1. Classical Probability Formula
If a sample space $S$ has finitely many equally likely outcomes and $E \subseteq S$ is an event:
$$P(E) = \frac{\text{Number of favorable outcomes}}{\text{Total number of outcomes}} = \frac{|E|}{|S|}$$
Always verify that $0 \le P(E) \le 1$, and reduce fractions to lowest terms.

### 2. Counting-Based Probability with Combinations
When choosing $k$ items simultaneously (order doesn't matter) from a group of $n$ items:
$$P(E) = \frac{\text{Ways to choose the favorable items}}{\binom{n}{k}}$$
*(Make sure both the numerator and denominator treat order the same way—either both ordered or both unordered!)*

### 3. Integer Range Counting
For uniformly chosen integers from $a$ to $b$ inclusive:
- Total integers: $b - a + 1$.
- Multiples of $d$ in a range: $\frac{\text{largest multiple} - \text{smallest multiple}}{d} + 1$.

---

## Worked Examples

### Example 1: Two-Dice Sum
> *Two standard fair $6$-sided dice are rolled. What is the probability that the sum of the two numbers rolled is $9$?*

Treat the two dice as ordered pairs $(d_1, d_2)$, giving $6 \times 6 = 36$ equally likely outcomes. List the pairs that sum to $9$:
$$(3, 6),\quad (4, 5),\quad (5, 4),\quad (6, 3)$$
There are $4$ favorable outcomes, so:
$$P(\text{sum} = 9) = \frac{4}{36} = \mathbf{\frac{1}{9}}$$

---

### Example 2: Drawing a Subset Using Combinations
> *A bag contains $5$ red marbles and $4$ blue marbles. If $3$ marbles are drawn at random at the same time, what is the probability that $2$ are red and $1$ is blue?*

Count unordered groups of $3$ marbles:
- **Total ways** to choose $3$ marbles out of $9$:
  $$\binom{9}{3} = \frac{9 \times 8 \times 7}{3 \times 2 \times 1} = 84$$
- **Favorable ways** ($2$ red from $5$, and $1$ blue from $4$):
  $$\binom{5}{2} \binom{4}{1} = 10 \times 4 = 40$$

Divide and simplify:
$$P(2\text{ red}, 1\text{ blue}) = \frac{40}{84} = \mathbf{\frac{10}{21}}$$

---

### Example 3: Random Integer Divisibility
> *A $2$-digit positive integer is chosen at random. What is the probability that it is divisible by $5$?*

Count the total $2$-digit positive integers ($10$ through $99$) and the multiples of $5$ ($10$ through $95$):
- **Total:** $99 - 10 + 1 = 90$.
- **Multiples of $5$:** $\frac{95 - 10}{5} + 1 = 17 + 1 = 18$.

Divide:
$$P(\text{divisible by } 5) = \frac{18}{90} = \mathbf{\frac{1}{5}}$$

---

## Quick Tips & Pitfalls
- **Make outcomes equally likely:** For two dice, $(3, 6)$ and $(6, 3)$ are **two distinct** outcomes, while $(4, 4)$ is only **one**. Never treat unordered sums like $\{3,6\}$ and $\{4,4\}$ as equally likely!
- **Match numerator and denominator:** If you use $\binom{n}{k}$ (unordered) in the denominator, you must also use unordered combinations in the numerator.
- **Inclusive counting:** From $10$ to $99$ there are $99 - 10 + 1 = 90$ numbers, not $99 - 10 = 89$.

---

**Parent Topic:** [Discrete Probability](/math_tree/lesson/prob_discrete)
