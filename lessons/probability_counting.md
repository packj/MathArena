# Probability / Counting

## Big Picture

How many ways can you build a 4-digit passcode, seat 6 friends around a table, or deal a winning hand of cards? **Counting** (combinatorics) teaches you how to count huge sets of possibilities accurately without listing every single one. **Probability** uses that counting power—along with geometry and averages—to measure how likely an event is to happen. On math contests like MATHCOUNTS and the AMC 8/10, these two ideas appear together constantly because most probability problems boil down to two counting problems: how many outcomes you want, and how many outcomes are possible.

## Core Ideas & Toolkit

- **Multiplication over addition:** When a process happens in independent steps, multiply the number of choices at each step. When you split a problem into separate, non-overlapping cases, add the counts.
- **Order matters vs. order doesn't:** Arrangements (permutations) care about order, while selections (combinations) do not:
  $$P(n, k) = \frac{n!}{(n-k)!}, \qquad \binom{n}{k} = \frac{n!}{k!(n-k)!}$$
- **Count smart, not hard:** Direct counting isn't always easiest. **Complementary counting** flips the problem around by subtracting unwanted outcomes from the total, while **Inclusion-Exclusion** prevents double-counting when categories overlap.
- **The probability bridge:** For equally likely outcomes, probability is simply a ratio of counts:
  $$P(\text{event}) = \frac{\text{favorable outcomes}}{\text{total outcomes}}$$
  When outcomes are continuous (like lengths or areas) or involve long-run averages, geometric probability and expected value take over.

## How It Connects

Suppose you roll two standard dice and want the probability that their sum is at least $4$. First, **Counting Principles** tells you there are $6 \times 6 = 36$ equally likely outcomes. Next, **Advanced Counting** suggests a shortcut: instead of counting sums from $4$ to $12$, use complementary counting on the tiny set of sums $\le 3$ (just $(1,1), (1,2), (2,1)$). Finally, **Probability** turns that count into $1 - \frac{3}{36} = \frac{11}{12}$. Every subtopic works as part of one unified toolkit.

---

## Outline & Navigation

- [Counting Principles](/math_tree/lesson/prob_counting_principles) — Build your foundation with the multiplication rule, restricted codes, permutations, and combinations.
- [Advanced Counting](/math_tree/lesson/prob_advanced_counting) — Tackle tricky constraints using casework, complementary counting, Inclusion-Exclusion, stars-and-bars, and grid paths.
- [Probability](/math_tree/lesson/prob_probability) — Measure likelihood and long-run averages across discrete outcomes, compound events, conditional setups, and geometry.

**Parent:** [Math Tree](/math_tree)
