# Deductive Logic, Truth-Tellers & Scheduling

## Core Idea
Logic and scheduling puzzles give you a set of constraints that seem tangled at first, but only one assignment satisfies all of them. The fastest strategy is to **organize information visually** (tables or ordering chains), **lock in the most restrictive clues first**, and **test cases by contradiction** when statements depend on who is telling the truth.

## Key Formulas

### 1. Truth-Teller / Liar Casework (Knights & Knaves)
- Assume one person is a **truth-teller** (Knight) or a **liar** (Knave), then follow the logical consequences of their statement.
- If a case leads to a **contradiction** (e.g., someone must simultaneously tell the truth and lie), eliminate that case immediately.
- Remember: the negation of *"All of $A, B, C$ are X"* is *"At least one of $A, B, C$ is not X"*—not *"None of them are X."*

### 2. Ordering & Scheduling Chains
- Represent *"A is ahead of B"* with $A \prec B$ and *"A is immediately ahead of B"* as an inseparable block $(A, B)$.
- Place **blocks** and **extreme-position clues** (*"not first"*, *"not last"*) first, as they eliminate the most possibilities.

### 3. Tournament Deduction
In a single round-robin tournament with $n$ teams and no ties:
- **Total games played:** $\binom{n}{2} = \frac{n(n-1)}{2}$, which equals the **sum of all teams' wins**.
- Each team plays $n - 1$ games, so $\text{wins} + \text{losses} = n - 1$.

---

## Worked Examples

### Example 1: Knights and Knaves
> *On an island, Knights always tell the truth and Knaves always lie. You meet three islanders, $A$, $B$, and $C$. $A$ says: "Both $B$ and $C$ are Knaves." $B$ says: "Exactly one of $A$ and $C$ is a Knight." Which islanders are Knights?*

Test whether $A$ is a Knight or a Knave:
- **Case 1: $A$ is a Knight.** Then $A$'s statement is true, so $B$ and $C$ are both Knaves. However, since $A$ is a Knight and $C$ is a Knave, $B$'s statement (*"Exactly one of $A$ and $C$ is a Knight"*) is **true**, contradicting that $B$ is a Knave.
- **Case 2: $A$ is a Knave.** Then $A$'s statement is false, so at least one of $B$ and $C$ is a Knight.
  - If $B$ is a Knave, then $C$ must be a Knight. But then $B$'s statement (*"Exactly one of $A$ and $C$ is a Knight"*) is true, contradiction.
  - If $B$ is a Knight, then $B$'s statement is true: since $A$ is a Knave, $C$ must also be a Knight. Both statements are now consistent!

Therefore, the Knights are $\mathbf{B\text{ and }C}$.

---

### Example 2: Race Ordering
> *Five runners—Amy, Ben, Cara, Dan, and Eli—finish a race with no ties:*
> *1. Amy finishes immediately ahead of Ben.*
> *2. Cara finishes ahead of Dan, and Dan finishes ahead of Eli.*
> *3. Amy is not $1^{\text{st}}$ or $2^{\text{nd}}$, and Ben is not $5^{\text{th}}$.*
> *In what order do they finish from $1^{\text{st}}$ to $5^{\text{th}}$?*

Use clue (1) and clue (3) to place the $(A, B)$ block:
- Since Amy is not $1^{\text{st}}$ or $2^{\text{nd}}$, Amy must be $3^{\text{rd}}$ or $4^{\text{th}}$.
- If Amy were $4^{\text{th}}$, Ben would be $5^{\text{th}}$, violating clue (3).
- Thus **Amy is $3^{\text{rd}}$** and **Ben is $4^{\text{th}}$**.

The remaining positions ($1^{\text{st}}, 2^{\text{nd}}, 5^{\text{th}}$) must go to Cara, Dan, and Eli in the order $\text{Cara} \prec \text{Dan} \prec \text{Eli}$ from clue (2).

The finishing order is $\mathbf{\text{Cara, Dan, Amy, Ben, Eli}}$.

---

### Example 3: Round-Robin Tournament
> *Four teams—Red, Blue, Green, and Yellow—play a single round-robin tournament (every pair plays once, with no ties). Red wins $3$ games and Blue wins $2$ games. If Green beats Yellow, how many games does Green win?*

Each team plays $4 - 1 = 3$ games:
- Since **Red wins $3$ games**, Red beats Blue, Green, and Yellow.
- Since **Blue wins $2$ games** and lost to Red, Blue must beat both Green and Yellow.
- The only remaining game is Green vs. Yellow, and we are given that **Green beats Yellow**.

Thus Green loses to Red and Blue, and beats Yellow, giving Green $\mathbf{1}$ win.

---

## Quick Tips & Pitfalls
- **Negate carefully:** If *"Both $B$ and $C$ are Knaves"* is false, it does *not* mean both are Knights—only that *at least one* is a Knight.
- **Don't forget implicit constraints:** In a round-robin of $n$ teams, no team can have more than $n-1$ wins, and total wins always equal $\binom{n}{2}$.
- **Verify every clue at the end:** Once you find an ordering or assignment, re-read every condition to be $100\%$ sure nothing was violated.

---

**Parent Topic:** [Logic & Set Puzzles](/math_tree/lesson/arith_logic_sets)
