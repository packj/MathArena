# Constant Speed & Distance-Rate-Time

## Core Idea
Every constant-speed trip obeys $d = rt$. When a journey has multiple legs at different speeds, you can never average the speeds directly—always compute **total distance divided by total time**.

## Key Formulas

### 1. The Distance-Rate-Time Relationship
$$d = r \cdot t, \qquad r = \frac{d}{t}, \qquad t = \frac{d}{r}$$
Always make sure the units of $r$ and $t$ match (for example, $\text{mph}$ with $\text{hours}$, or $\text{m/s}$ with $\text{seconds}$).

### 2. Average Speed Over Multiple Legs
$$r_{\text{avg}} = \frac{\text{Total Distance}}{\text{Total Time}} = \frac{d_1 + d_2 + \dots}{t_1 + t_2 + \dots}$$

### 3. Equal-Distance Shortcut (Harmonic Mean)
For two legs of **equal distance** (such as a round trip) at speeds $r_1$ and $r_2$:
$$r_{\text{avg}} = \frac{2 r_1 r_2}{r_1 + r_2}$$

---

## Worked Examples

### Example 1: Matching Time Units
> *A train travels at a constant speed of $90\text{ km/hr}$. How far does it travel in $40\text{ minutes}$?*

Convert $40\text{ minutes}$ to hours so the units match $\text{km/hr}$:
$$t = \frac{40}{60} = \frac{2}{3}\text{ hr}$$
Multiply rate by time:
$$d = 90 \times \frac{2}{3} = \mathbf{60\text{ km}}$$

---

### Example 2: Round-Trip Average Speed
> *Maya drives to a town $60\text{ miles}$ away at $30\text{ mph}$ and returns along the same route at $60\text{ mph}$. What is her average speed for the entire round trip?*

Find the time for each leg:
$$t_{\text{go}} = \frac{60}{30} = 2\text{ hr}, \qquad t_{\text{back}} = \frac{60}{60} = 1\text{ hr}$$
Divide total distance by total time:
$$r_{\text{avg}} = \frac{60 + 60}{2 + 1} = \frac{120}{3} = \mathbf{40\text{ mph}}$$

---

### Example 3: Unit-Rate Word Problem
> *A printer prints $45$ pages in $3$ minutes. At this constant rate, how many minutes will it take to print $120$ pages?*

Find the unit rate first:
$$r = \frac{45\text{ pages}}{3\text{ min}} = 15\text{ pages/min}$$
Divide the target work by the rate:
$$t = \frac{120\text{ pages}}{15\text{ pages/min}} = \mathbf{8\text{ minutes}}$$

---

## Quick Tips & Pitfalls
- **Never take the arithmetic mean of speeds for equal distances:** In Example 2, the average of $30$ and $60$ is $45$, which is *wrong* because Maya spends twice as much time driving at $30\text{ mph}$.
- **Pick a convenient distance if none is given:** For round-trip problems without a stated distance, set the one-way distance to $\text{lcm}(r_1, r_2)$ to avoid fractions.
- **Check units at the end:** If speed is in $\text{km/hr}$ and time is in minutes, divide minutes by $60$ before multiplying.

---

**Parent Topic:** [Rates, Distance & Work](/math_tree/lesson/arith_rates_work)
