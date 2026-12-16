# Advanced Counting

## Big Picture

Real competition problems rarely fit into a single $n!$ or $\binom{n}{k}$ formula. Often, conditions overlap, a direct count explodes into dozens of messy branches, or you are distributing identical candies instead of distinct people. **Advanced Counting** is your toolkit for outsmarting those obstacles. Instead of brute force, you learn how to reorganize, flip, or reframe a problem until the count becomes effortless.

## Core Ideas & Toolkit

- **Systematic Casework:** When one choice changes the rules for later choices, split the problem into **mutually exclusive, exhaustive cases**—every valid outcome lands in exactly one case—and add the results.
- **Complementary Counting:** Sometimes the outcomes you *don't* want are much easier to count than the ones you do:
  $$\text{Wanted} = \text{Total} - \text{Unwanted}$$
- **Principle of Inclusion-Exclusion (PIE):** When two or three sets overlap, add their sizes, subtract the pairwise overlaps, and add back the triple overlap:
  $$|A \cup B| = |A| + |B| - |A \cap B|$$
- **Stars-and-Bars & Grid Paths:** Distributing $n$ identical objects into $k$ distinct bins is the same as placing $k - 1$ dividers among $n$ stars, giving $\binom{n+k-1}{k-1}$ ways. Walking a grid uses the exact same binomial coefficients! And when you only need to prove something *exists*, the **Pigeonhole Principle** guarantees a repeat whenever items outnumber boxes.

## How It Connects

Suppose you want to count 4-letter codes from $\{A, B, C, D\}$ that contain at least one $A$ and at least one $B$. Direct **casework** works, but **complementary counting** plus **PIE** is cleaner: start with all $4^4$ codes, subtract codes missing $A$ ($3^4$) and codes missing $B$ ($3^4$), and add back codes missing both ($2^4$). Learning which reframing tool fits best is what separates fast contest solvers from everyone else.

---

## Outline & Navigation

- [Systematic Casework](/math_tree/lesson/prob_casework) — Organize complex counting problems into non-overlapping cases that cover every possibility cleanly.
- [Complementary Counting & Inclusion-Exclusion (PIE)](/math_tree/lesson/prob_comp_pie) — Flip hard counts into easy subtractions and fix double-counting across overlapping sets.
- [Stars-and-Bars, Lattice Paths & Binomial/Pigeonhole](/math_tree/lesson/prob_stars_paths_php) — Count identical-item distributions, shortest grid routes, Pascal's triangle patterns, and guaranteed collisions.

**Parent Topic:** [Probability / Counting](/math_tree/lesson/probability_counting)
