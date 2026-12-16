# Combined Work & Pipe/Rate Problems

## Core Idea
In work and pipe problems, you **cannot** add times together—two people working together take *less* time, not more! Instead, convert every person's or pipe's time into a **work rate** (fraction of the job completed per hour or minute), and **add the rates**.

## Key Formulas

### 1. Work Rate Formula
$$\text{Work} = \text{Rate} \times \text{Time}$$
If a worker (or pipe) completes $1$ full job in $T$ hours, their rate is:
$$r = \frac{1}{T} \text{ jobs per hour}$$

### 2. Working Together (Adding Rates)
If Worker A takes $a$ hours alone and Worker B takes $b$ hours alone, their combined rate is:
$$r_{\text{total}} = \frac{1}{a} + \frac{1}{b}$$
So the time $T$ to finish $1$ job together satisfies:
$$\frac{1}{T} = \frac{1}{a} + \frac{1}{b} \implies T = \frac{ab}{a + b}$$
*(If a drain pipe **empties** a tank in $c$ hours, subtract its rate: $r_{\text{total}} = \frac{1}{a} + \frac{1}{b} - \frac{1}{c}$.)*

### 3. LCM / "Units of Work" Shortcut
When avoiding fractions is easier, set the total job equal to $\text{lcm}(a, b, \dots)$ "units of work." Each worker's rate becomes a clean integer number of units per hour!

---

## Worked Examples

### Example 1: Two Workers Together
> *Alice can paint a room in $6$ hours, and Bob can paint the same room in $3$ hours. How many hours will it take them working together?*

Add their rates:
$$\frac{1}{6} + \frac{1}{3} = \frac{1}{6} + \frac{2}{6} = \frac{3}{6} = \frac{1}{2} \text{ room per hour}$$
Taking the reciprocal, they finish in $\mathbf{2\text{ hours}}$.

---

### Example 2: Filling and Draining Pipes
> *Pipe A can fill a pool in $4$ hours, Pipe B can fill it in $6$ hours, and Drain C can empty it in $12$ hours. If all three are open at once, how long does it take to fill the pool?*

Use the LCM of $4, 6, 12$, which is $12$ units of water for the full pool:
- Pipe A fills $12 / 4 = 3$ units/hr.
- Pipe B fills $12 / 6 = 2$ units/hr.
- Drain C removes $12 / 12 = 1$ unit/hr.

Net rate $= 3 + 2 - 1 = 4$ units/hr. Time to fill $12$ units:
$$T = \frac{12}{4} = \mathbf{3\text{ hours}}$$

---

### Example 3: Working in Shifts
> *Machine X can complete a batch in $10$ hours, and Machine Y can complete it in $15$ hours. Machine X runs alone for $4$ hours, and then Machine Y joins it until the batch is finished. How many more hours does it take?*

In $4$ hours, Machine X completes $\frac{4}{10} = \frac{2}{5}$ of the job, leaving $1 - \frac{2}{5} = \frac{3}{5}$ of the job remaining.

Their combined rate is:
$$\frac{1}{10} + \frac{1}{15} = \frac{3 + 2}{30} = \frac{5}{30} = \frac{1}{6} \text{ job/hr}$$
Time to finish the remaining $\frac{3}{5}$ of the job:
$$t = \frac{3/5}{1/6} = \frac{3}{5} \times 6 = \frac{18}{5} = \mathbf{3.6\text{ hours}}$$

---

## Quick Tips & Pitfalls
- **Sanity-check your answer:** Working together must take **less time** than the *fastest* individual worker alone.
- **Identical workers:** If $n$ identical machines each take $T$ hours alone, together their rate is $n \cdot \frac{1}{T}$, so they take $\frac{T}{n}$ hours.
- **Watch for "how many *more* hours" vs. "total hours":** In shift problems, re-read the question carefully to see whether it asks for the remaining time or the total elapsed time from the start.

---

**Parent Topic:** [Rates, Distance & Work](/math_tree/lesson/arith_rates_work)
