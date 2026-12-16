# Independent/Dependent Events (Coins, Dice, Cards)

## Core Idea
Multi-stage probability problems combine outcomes across sequential flips, rolls, or draws. The key distinction is whether stages are **independent** (like coin flips or draws *with* replacement, where probabilities stay constant) or **dependent** (like draws *without* replacement, where each draw changes the remaining pool).

## Key Formulas

### 1. Independent Events
Two events $A$ and $B$ are independent if the outcome of $A$ does not affect $B$:
$$P(A \text{ and } B) = P(A) \cdot P(B)$$
For $n$ independent trials with success probability $p$ each, the probability of **exact** $k$ successes is:
$$P(X = k) = \binom{n}{k} p^k (1 - p)^{n-k}$$

### 2. Dependent Events (Without Replacement)
When drawing without replacement, multiply the probability of the first event by the **updated** probability of the second event given the first:
$$P(A \text{ and } B) = P(A) \cdot P(B \mid A)$$

### 3. Multiple Orders for Different Outcomes
If you want two *different* results in $2$ draws (for example, one red and one blue), remember to account for **both orders** ($RB$ and $BR$) and add their probabilities.

---

## Worked Examples

### Example 1: Exact Counts in Coin Flips
> *A fair coin is flipped $5$ times. What is the probability of getting **exactly** $3$ heads?*

Each of the $2^5 = 32$ sequences of H and T is equally likely. The number of sequences with $3$ heads and $2$ tails is $\binom{5}{3} = 10$, so:
$$P(\text{exactly } 3\text{ heads}) = \frac{\binom{5}{3}}{2^5} = \frac{10}{32} = \mathbf{\frac{5}{16}}$$

---

### Example 2: Card Draws Without Replacement
> *Two cards are drawn one after another **without replacement** from a standard $52$-card deck. What is the probability that both cards are aces?*

Use dependent multiplication:
- First card is an ace: $\frac{4}{52} = \frac{1}{13}$.
- Given the first card was an ace, $3$ aces remain among $51$ cards: $\frac{3}{51} = \frac{1}{17}$.

Multiply:
$$P(\text{both aces}) = \frac{1}{13} \times \frac{1}{17} = \mathbf{\frac{1}{221}}$$

---

### Example 3: Different Colors Without Replacement
> *A jar contains $3$ green balls and $5$ yellow balls. Two balls are drawn one at a time **without replacement**. What is the probability that the two balls are different colors?*

There are two mutually exclusive orders: Green then Yellow, or Yellow then Green.
- $P(G \text{ then } Y) = \frac{3}{8} \times \frac{5}{7} = \frac{15}{56}$.
- $P(Y \text{ then } G) = \frac{5}{8} \times \frac{3}{7} = \frac{15}{56}$.

Add both orders:
$$P(\text{different colors}) = \frac{15}{56} + \frac{15}{56} = \frac{30}{56} = \mathbf{\frac{15}{28}}$$

---

## Quick Tips & Pitfalls
- **With vs. without replacement:** Always check whether the drawn item goes back into the bag/deck. "Without replacement" shrinks the denominator by $1$ on each draw.
- **Don't forget the $\binom{n}{k}$ factor:** The probability of `HHHTT` in that exact order is $(1/2)^5 = 1/32$, but there are $\binom{5}{3} = 10$ orders that give $3$ heads.
- **Order matters when multiplying sequentially:** In Example 3, multiplying $\frac{3}{8} \times \frac{5}{7}$ only counts Green-first; you must double it (or add Yellow-first) to include both orders.

---

**Parent Topic:** [Discrete Probability](/math_tree/lesson/prob_discrete)
