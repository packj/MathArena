# Counting Principles

## Big Picture

Before you can solve clever contest counting puzzles, you need rock-solid control over the basics. **Counting Principles** is about turning messy word problems into clean, step-by-step decisions. Whether you are counting outfits, license plates, 3-digit even numbers, or basketball lineups, the secret is knowing how to break a choice into stages—and knowing when the order of your choices matters.

## Core Ideas & Toolkit

- **The Fundamental Counting Principle (FCP):** If a task has $k$ stages with $n_1$ choices for the first, $n_2$ for the second, and so on, the total number of ways is:
  $$\text{Total} = n_1 \times n_2 \times \cdots \times n_k$$
  When numbers are small, an organized list or tree diagram keeps every branch visible.
- **Handle restrictions first:** In problems with digits, codes, or passwords, some spots are pickier than others (like a first digit that cannot be $0$, or a last digit that must be even). Always fill the **most restricted positions first** so later choices stay predictable.
- **Permutations vs. Combinations:** Decide early whether rearranging the same items creates a new outcome.
  - **Arrangements (order matters):** $n!$ ways to line up $n$ distinct items, or $P(n, k) = \frac{n!}{(n-k)!}$ ways to arrange $k$ of them.
  - **Selections (order doesn't matter):** $\binom{n}{k} = \frac{n!}{k!(n-k)!}$ ways to choose a group of $k$ items.

## How It Connects

Imagine counting how many 4-digit even numbers have all distinct digits. You start with the FCP, filling the units digit first ($0, 2, 4, 6, 8$) and the thousands digit next (non-zero!). Because choosing $0$ as the units digit changes how many choices remain for the thousands digit, you split into two clean stages—using **restricted digit counting** alongside **permutations** of the remaining digits. Mastering these building blocks makes every advanced counting technique feel natural.

---

## Outline & Navigation

- [Fundamental Counting Principle & Organized Lists](/math_tree/lesson/prob_fcp_lists) — Multiply choices across independent stages and use tree diagrams or lists to avoid missing outcomes.
- [Digits, Codes & Passwords with Restrictions](/math_tree/lesson/prob_digits_codes) — Count integers and strings with leading-digit, divisibility, or no-repeat constraints by tackling restrictions first.
- [Arrangements & Selections](/math_tree/lesson/prob_arrangements_sel) — Distinguish permutations from combinations and handle repeated items, circles, and adjacency rules.

**Parent Topic:** [Probability / Counting](/math_tree/lesson/probability_counting)
