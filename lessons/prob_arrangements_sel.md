# Arrangements & Selections

## Big Picture

Once you know the multiplication rule, the next big leap in counting is asking: *Does the order of my choices matter?* Picking 3 captains for a team is very different from assigning Gold, Silver, and Bronze medals to 3 runners. **Arrangements & Selections** gives you the exact formulas—and clever visual tricks—for lining items up, forming committees, handling identical objects, and seating people around a circle.

## Core Ideas & Toolkit

- **Permutations (order matters):** The number of ways to arrange $k$ items out of $n$ distinct items is $P(n, k) = \frac{n!}{(n-k)!}$. If some items are identical—like the letters in `MISSISSIPPI`—divide out the repeats so you don't overcount:
  $$\frac{n!}{a!\,b!\,c!\cdots}$$
- **Combinations (order doesn't matter):** To choose $k$ items from $n$ without caring about order, divide out the $k!$ ways those chosen items could be rearranged:
  $$\binom{n}{k} = \frac{n!}{k!(n-k)!}$$
- **Special arrangement tricks:**
  - **Circular seating:** Rotating everyone around a circle doesn't create a new seating, so fix one person in place: $(n - 1)!$ ways.
  - **Block & gap methods:** Glue items that must sit together into one "super-item" (block), or place unconstrained items first and drop separated items into the gaps between them.

## How It Connects

Suppose 5 students—including Alice and Bob—sit in a row, and Alice and Bob refuse to sit next to each other. You can seat the other 3 students first using **permutations** ($3! = 6$ ways). That creates $4$ gaps (including the ends) where Alice and Bob can sit. Choosing $2$ of those $4$ gaps uses **combinations** ($\binom{4}{2} = 6$), and ordering Alice and Bob in them adds another $2!$ factor—a **restricted arrangement** solved in seconds!

---

## Outline & Navigation

- [Permutations & Arrangements with Repetition](/math_tree/lesson/prob_permutations) — Use factorials and $P(n, k)$ to order distinct items, and divide out identical repeats in word-rearrangement problems.
- [Combinations & Committee Selection](/math_tree/lesson/prob_combinations) — Count unordered subsets, teams, and geometric shapes like triangles or diagonals using $\binom{n}{k}$.
- [Circular, Adjacent & Restricted Arrangements](/math_tree/lesson/prob_restricted_arr) — Master circular tables, block and gap methods for togetherness/separation, and derangements.

**Parent Topic:** [Counting Principles](/math_tree/lesson/prob_counting_principles)
