# Geometric Probability & Expected Value

## Core Idea
When outcomes are continuous (like random points on a line or in a square), **geometric probability** replaces counting with ratios of lengths or areas. When a random process has numerical payoffs, **expected value** gives the long-run average outcome—and **recursive states** let you solve repeating games without infinite series.

## Key Formulas

### 1. Geometric Probability
If a point is chosen uniformly at random from a region $S$:
$$P(\text{point lands in } A) = \frac{\text{Length (or Area) of } A}{\text{Length (or Area) of } S}$$

### 2. Expected Value & Linearity
For outcomes $x_1, x_2, \dots, x_n$ with probabilities $p_1, p_2, \dots, p_n$:
$$E[X] = x_1 p_1 + x_2 p_2 + \dots + x_n p_n$$
- **Fair game:** A game is *fair* if $E[\text{net profit}] = 0$.
- **Linearity of expectation:** $E[X + Y] = E[X] + E[Y]$ always holds, **even if $X$ and $Y$ are dependent**!

### 3. State / Recursive Probability
When a game repeats until someone wins, let $p$ be the probability of winning from the current state. Write an equation relating $p$ to the outcomes of the next step and solve for $p$.

---

## Worked Examples

### Example 1: Area Probability in the Unit Square
> *Two numbers $x$ and $y$ are chosen independently and uniformly at random from the interval $[0, 1]$. What is the probability that $x + y \le \frac{1}{2}$?*

The sample space is the unit square $[0, 1] \times [0, 1]$, which has area $1 \times 1 = 1$.

The inequality $x + y \le \frac{1}{2}$ (with $x \ge 0$ and $y \ge 0$) describes a right triangle with vertices $(0, 0)$, $\left(\frac{1}{2}, 0\right)$, and $\left(0, \frac{1}{2}\right)$. Its area is:
$$\text{Area} = \frac{1}{2} \times \frac{1}{2} \times \frac{1}{2} = \frac{1}{8}$$
Therefore:
$$P\left(x + y \le \frac{1}{2}\right) = \frac{1/8}{1} = \mathbf{\frac{1}{8}}$$

---

### Example 2: Expected Value & Fair Games
> *A carnival game costs $\$3$ to play. You roll a fair $6$-sided die: if you roll a $6$, you receive $\$12$; if you roll a $4$ or $5$, you receive $\$3$; otherwise you receive nothing. What is your expected net profit per game?*

Compute the expected payout first:
$$E[\text{payout}] = 12 \cdot \frac{1}{6} + 3 \cdot \frac{2}{6} + 0 \cdot \frac{3}{6} = 2 + 1 + 0 = \$3$$
Subtract the $\$3$ entry cost to get the expected net profit:
$$E[\text{net profit}] = \$3 - \$3 = \mathbf{\$0}$$
*(Since the expected net profit is $\$0$, this is a fair game.)*

---

### Example 3: Recursive State Probability
> *Alice and Bob take turns flipping a fair coin, with Alice going first. The first player to flip Heads wins. What is the probability that Alice wins?*

Let $p$ be the probability that Alice wins from the start of the game:
- With probability $\frac{1}{2}$, Alice flips Heads on her first turn and wins immediately ($1$).
- With probability $\frac{1}{2}$, Alice flips Tails. Now it is Bob's turn in an identical game, so Bob wins with probability $p$, meaning Alice wins with probability $1 - p$.

Set up the state equation and solve for $p$:
$$p = \frac{1}{2}(1) + \frac{1}{2}(1 - p) = 1 - \frac{1}{2}p$$
$$\frac{3}{2}p = 1 \implies p = \mathbf{\frac{2}{3}}$$

---

## Quick Tips & Pitfalls
- **Draw the region:** For two continuous variables on $[0, a]$ and $[0, b]$, always sketch the rectangle and shade the boundary line (like $x + y = \frac{1}{2}$) before computing the area.
- **Gross payout vs. net profit:** Always check whether a problem asks for expected *winnings* (payout) or expected *net profit* (payout minus cost to play).
- **Use states instead of infinite series:** In Example 3, setting up $p = \frac{1}{2} + \frac{1}{2}(1 - p)$ avoids summing $\frac{1}{2} + \frac{1}{8} + \frac{1}{32} + \dots$ and generalizes easily to biased coins or dice.

---

**Parent Topic:** [Probability](/math_tree/lesson/prob_probability)
