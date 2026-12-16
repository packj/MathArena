# Average Speed & Multi-Leg Trips

## Core Idea
Average speed is **never** just the simple average of two speeds unless you spent the exact same amount of **time** at each speed. Instead, average speed is always **total distance divided by total time**. For round trips or equal-distance legs, this produces the **harmonic mean** of the speeds.

## Key Formulas

### 1. Fundamental Definition
For any trip made up of multiple legs:
$$\text{Average Speed} = \frac{\text{Total Distance}}{\text{Total Time}} = \frac{d_1 + d_2 + \dots + d_k}{t_1 + t_2 + \dots + t_k}$$
where $t_i = \frac{d_i}{r_i}$ for each leg.

### 2. Equal-Distance Legs (Harmonic Mean)
If you travel the **same distance** $d$ at speed $r_1$ and then at speed $r_2$ (for example, a round trip):
$$\text{Average Speed} = \frac{2d}{\frac{d}{r_1} + \frac{d}{r_2}} = \frac{2r_1 r_2}{r_1 + r_2}$$
Notice that $d$ cancels out completely! When the distance isn't given, you can **pick a convenient distance** (like $\text{lcm}(r_1, r_2)$) to make the arithmetic effortless.

### 3. Equal-Time Legs (Arithmetic Mean)
If you travel for the **same amount of time** $t$ at speed $r_1$ and then at speed $r_2$:
$$\text{Average Speed} = \frac{r_1 t + r_2 t}{2t} = \frac{r_1 + r_2}{2}$$

---

## Worked Examples

### Example 1: Round Trip (Equal Distances)
> *A cyclist rides uphill from town $A$ to town $B$ at $12\text{ mph}$ and returns downhill along the same route at $20\text{ mph}$. What is the cyclist's average speed for the entire round trip?*

Using the two-speed harmonic mean formula:
$$\text{Average Speed} = \frac{2 \cdot 12 \cdot 20}{12 + 20} = \frac{480}{32} = \mathbf{15\text{ mph}}$$

*(Check by picking a convenient distance, say $60\text{ miles}$ each way: uphill takes $60/12 = 5\text{ hr}$, downhill takes $60/20 = 3\text{ hr}$, so total distance is $120\text{ miles}$ in $8\text{ hr}$, giving $120/8 = 15\text{ mph}$.)*

---

### Example 2: Multi-Leg Trip with Different Distances
> *A car travels $90\text{ miles}$ at $45\text{ mph}$, then $120\text{ miles}$ at $60\text{ mph}$, and finally $30\text{ miles}$ at $30\text{ mph}$. What is the car's average speed for the whole trip?*

Compute the time for each leg:
- Leg 1: $t_1 = \frac{90}{45} = 2\text{ hr}$
- Leg 2: $t_2 = \frac{120}{60} = 2\text{ hr}$
- Leg 3: $t_3 = \frac{30}{30} = 1\text{ hr}$

Divide total distance by total time:
$$\text{Average Speed} = \frac{90 + 120 + 30}{2 + 2 + 1} = \frac{240}{5} = \mathbf{48\text{ mph}}$$

---

### Example 3: Finding the Required Return Speed
> *Maya drives $60\text{ miles}$ to a meeting at $40\text{ mph}$. How fast must she drive back along the same road so that her average speed for the round trip is $48\text{ mph}$?*

Total round-trip distance is $60 + 60 = 120\text{ miles}$. To average $48\text{ mph}$, the entire round trip can take at most:
$$T_{\text{total}} = \frac{120}{48} = 2.5\text{ hours}$$
The first leg already took:
$$t_1 = \frac{60}{40} = 1.5\text{ hours}$$
So the return leg must take $2.5 - 1.5 = 1\text{ hour}$, which requires a speed of:
$$r_2 = \frac{60}{1} = \mathbf{60\text{ mph}}$$

---

## Quick Tips & Pitfalls
- **Never average speeds blindly:** For a round trip at $r_1 \ne r_2$, the average speed is always **strictly less** than $\frac{r_1 + r_2}{2}$ because you spend more time going at the slower speed.
- **Pick a smart distance:** If a problem gives fractions of a trip (e.g., "first third at $30\text{ mph}$, rest at $60\text{ mph}$") without a total distance, set the total distance to a multiple of all speeds and denominators.
- **Check units:** Make sure minutes are converted to hours (divide by $60$) before combining with speeds in $\text{mph}$ or $\text{km/h}$.

---

**Parent Topic:** [Rates, Distance & Work](/math_tree/lesson/arith_rates_work)
