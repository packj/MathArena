# Discrete Probability

## Big Picture

Most contest probability problems live in a **finite sample space**—a clear list of possible outcomes from rolling dice, flipping coins, spinning spinners, or picking marbles from a bag. **Discrete Probability** teaches you how to turn counting into probability without falling into common traps like treating unequal outcomes as equal or forgetting that drawing without replacement changes the next step.

## Core Ideas & Toolkit

- **The golden rule (and its catch):** For equally likely outcomes, $P(E) = \frac{\text{favorable}}{\text{total}}$. Always double-check that your outcomes really *are* equally likely—rolling a sum of $7$ on two dice is much more likely than rolling a sum of $2$!
- **Independent vs. dependent stages:** For **independent** events (like two coin flips), $P(A \text{ and } B) = P(A) \cdot P(B)$. For **dependent** events (like drawing two cards without replacement), multiply by the updated probability after the first step:
  $$P(A \text{ and } B) = P(A) \cdot P(B \mid A)$$
- **Complementary & conditional shortcuts:** Just like in counting, "at least one" is almost always easier via the complement:
  $$P(\text{at least one}) = 1 - P(\text{none})$$
  And when a problem says *"Given that $B$ happened..."*, shrink your universe to just $B$ and compute $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$.

## How It Connects

Suppose you draw two cards from a standard deck without replacement and want the probability that at least one is an Ace. Using **Single-Stage** thinking, there are $4$ Aces in $52$ cards. Using **Complementary Probability**, flip "at least one Ace" to "zero Aces." Finally, using **Dependent Events**, multiply the chance that both draws miss an Ace: $1 - \frac{48}{52} \cdot \frac{47}{51}$. Three simple ideas combine into one clean answer.

---

## Outline & Navigation

- [Single-Stage & Equally Likely Outcomes](/math_tree/lesson/prob_single_stage) — Set up fair sample spaces and apply counting formulas to compute basic probabilities.
- [Independent/Dependent Events (Coins, Dice, Cards)](/math_tree/lesson/prob_compound_events) — Multiply probabilities across multiple stages, both with and without replacement.
- [Complementary & Conditional Probability](/math_tree/lesson/prob_comp_cond) — Use $1 - P(\text{complement})$ for "at least one" problems and update probabilities with given information.

**Parent Topic:** [Probability](/math_tree/lesson/prob_probability)
