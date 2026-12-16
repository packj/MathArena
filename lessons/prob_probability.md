# Probability

## Big Picture

Counting tells you *how many* ways something can happen; **Probability** tells you *how likely* it is. From flipping coins and drawing cards to landing a dart on a target or predicting the average score of a game, probability turns uncertainty into exact math. On contests, probability questions test both your counting accuracy and your ability to think clearly about multi-step events, changing conditions, and averages.

## Core Ideas & Toolkit

- **Equally likely outcomes:** When every outcome in a finite sample space has the same chance, probability is just a fraction:
  $$P(E) = \frac{\text{number of favorable outcomes}}{\text{total number of outcomes}}$$
- **Compound & conditional events:** Multiply probabilities along branches of a multi-stage process, paying close attention to whether events are **independent** (like coin flips) or **dependent** (like drawing cards without replacement). Use $P(A^c) = 1 - P(A)$ when the opposite event is simpler, and update the sample space when given extra information.
- **Geometric probability:** When outcomes are continuous—like choosing a random point on a segment or inside a square—replace counts with lengths or areas:
  $$P(E) = \frac{\text{favorable area (or length)}}{\text{total area (or length)}}$$
- **Expected value:** The long-run average value of a random outcome is the sum of each value times its probability, $E[X] = \sum x_i P(x_i)$, and **linearity of expectation** lets you add averages even when events depend on each other!

## How It Connects

Imagine a game where you roll two dice, win $\$5$ if the sum is $7$, and lose $\$1$ otherwise. You first use **Discrete Probability** to find the chance of rolling a $7$ ($\frac{6}{36} = \frac{1}{6}$), and then use **Expected Value** to compute your average payout per roll: $5\left(\frac{1}{6}\right) + (-1)\left(\frac{5}{6}\right) = \$0$, meaning the game is perfectly fair.

---

## Outline & Navigation

- [Discrete Probability](/math_tree/lesson/prob_discrete) — Compute probabilities on finite sample spaces, multi-stage experiments, complements, and conditional setups.
- [Geometric Probability & Expected Value](/math_tree/lesson/prob_geom_expected) — Use lengths and areas for continuous outcomes, calculate expected value, and apply linearity of expectation or recursion.

**Parent Topic:** [Probability / Counting](/math_tree/lesson/probability_counting)
