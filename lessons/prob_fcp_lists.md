# Fundamental Counting Principle & Organized Lists

## Core Idea
When a counting problem asks "how many ways," you either **multiply** the number of choices across independent stages (the Fundamental Counting Principle) or **list** outcomes systematically in a fixed order so nothing is missed or double-counted.

## Key Formulas

### 1. Fundamental Counting Principle (Multiplication Rule)
If a task consists of $k$ sequential stages, where stage $1$ has $n_1$ choices, stage $2$ has $n_2$ choices, $\dots$, and stage $k$ has $n_k$ choices, then the total number of outcomes is:
$$n_1 \times n_2 \times \dots \times n_k$$
- **Rule of thumb:** Choose the **most restricted stage first** so the remaining counts stay predictable.

### 2. Tree Diagrams & Branching
When later choices depend on earlier ones (for example, stopping early once a game is won), draw a **tree diagram** or branch by outcome and sum the leaves.

### 3. Organized Lists (Systematic Enumeration)
When there is no simple product formula (such as integer partitions or coin combinations), fix a strict **ordering** (e.g., largest to smallest, or $a \le b \le c$) and vary one variable at a time.

---

## Worked Examples

### Example 1: Multiplication Principle with Round-Trip Paths
> *There are $3$ roads from Town A to Town B, and $4$ roads from Town B to Town C. How many round-trip routes go from A to B to C and back to A through B without using any road twice?*

Count the choices at each leg of the trip:
- $A \to B$: $3$ choices.
- $B \to C$: $4$ choices.
- $C \to B$: $3$ choices (cannot reuse the $B \to C$ road).
- $B \to A$: $2$ choices (cannot reuse the $A \to B$ road).

Multiply the stages together:
$$3 \times 4 \times 3 \times 2 = \mathbf{72}$$

---

### Example 2: Systematic Enumeration (Ordered Triples)
> *How many ways can $10$ be written as the sum of three positive integers $a + b + c$ with $a \le b \le c$?*

List all triples $(a, b, c)$ in increasing order of $a$, then $b$:
- **$a = 1$** ($b + c = 9$, $1 \le b \le c$): $(1,1,8),\ (1,2,7),\ (1,3,6),\ (1,4,5)$ — $4$ ways.
- **$a = 2$** ($b + c = 8$, $2 \le b \le c$): $(2,2,6),\ (2,3,5),\ (2,4,4)$ — $3$ ways.
- **$a = 3$** ($b + c = 7$, $3 \le b \le c$): $(3,3,4)$ — $1$ way.
- **$a \ge 4$**: $a + b + c \ge 4 + 4 + 4 = 12 > 10$, so none.

Total number of ways:
$$4 + 3 + 1 = \mathbf{8}$$

---

### Example 3: Tree-Style Branching (Best-of-3 Match)
> *Two players, Maya and Leo, play a best-of-$3$ chess match (the first player to win $2$ games wins the match, and no games end in a tie). How many different sequences of game winners are possible?*

Branch by who wins Game 1, stopping as soon as someone reaches $2$ wins:
- **Maya wins Game 1:**
  - Maya wins Game 2 $\implies MM$ (match ends).
  - Leo wins Game 2, then either wins Game 3 $\implies MLM,\ MLL$.
- **Leo wins Game 1:**
  - Leo wins Game 2 $\implies LL$ (match ends).
  - Maya wins Game 2, then either wins Game 3 $\implies LMM,\ LML$.

Counting all $6$ branches gives $\mathbf{6}$ possible sequences.

---

## Quick Tips & Pitfalls
- **"And" vs. "Or":** Multiply choices for sequential steps ("choose A **and** then B"), and add counts for mutually exclusive cases ("either case 1 **or** case 2").
- **Force a canonical order:** In organized lists, always enforce $a \le b \le c$ (or list largest coin first) so you never count the same combination twice.
- **Check stopping conditions:** In tournament or path problems, don't keep branching after the goal has already been reached.

---

**Parent Topic:** [Counting Principles](/math_tree/lesson/prob_counting_principles)
