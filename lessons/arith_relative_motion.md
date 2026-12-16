# Relative Motion (Catch-Up & Opposite Directions)

## Core Idea
Instead of tracking two moving objects separately, track how fast the **gap** between them changes. Moving in opposite directions adds their speeds, chasing in the same direction subtracts their speeds, and moving with or against a current adds or subtracts the current's speed.

## Key Formulas

### 1. Opposite Directions (Toward or Away)
When two objects move toward each other or away from each other at speeds $r_1$ and $r_2$:
$$r_{\text{rel}} = r_1 + r_2, \qquad \text{Time to meet (or separate by } d\text{)} = \frac{d}{r_1 + r_2}$$

### 2. Same Direction (Catch-Up, $r_1 > r_2$)
When the faster object chases the slower one with an initial gap $d$:
$$r_{\text{rel}} = r_1 - r_2, \qquad \text{Time to catch up} = \frac{d}{r_1 - r_2}$$

### 3. Currents & Wind
For a craft with still-water/air speed $b$ in a current/wind of speed $c$:
$$r_{\text{with}} = b + c, \qquad r_{\text{against}} = b - c$$
Recovering $b$ and $c$ from the two speeds:
$$b = \frac{r_{\text{with}} + r_{\text{against}}}{2}, \qquad c = \frac{r_{\text{with}} - r_{\text{against}}}{2}$$

---

## Worked Examples

### Example 1: Moving Toward Each Other
> *Two cyclists start $105\text{ km}$ apart and ride toward each other at $15\text{ km/hr}$ and $20\text{ km/hr}$. After how many hours do they meet?*

Add their speeds to get the closing rate:
$$r_{\text{rel}} = 15 + 20 = 35\text{ km/hr}$$
Divide the initial distance by the closing rate:
$$t = \frac{105}{35} = \mathbf{3\text{ hours}}$$

---

### Example 2: Catch-Up with a Head Start
> *A bus leaves a station at $50\text{ mph}$. Two hours later, a car leaves the same station in the same direction at $70\text{ mph}$. How many hours after the car leaves will it catch the bus?*

First find the bus's head-start distance after $2$ hours:
$$d_{\text{gap}} = 50 \times 2 = 100\text{ miles}$$
The car closes this gap at $r_{\text{rel}} = 70 - 50 = 20\text{ mph}$:
$$t = \frac{100}{20} = \mathbf{5\text{ hours}}$$

---

### Example 3: Boat in a River Current
> *A boat travels $36\text{ km}$ downstream in $3\text{ hours}$ and returns the same $36\text{ km}$ upstream in $6\text{ hours}$. Find the speed of the boat in still water and the speed of the current.*

Compute the downstream and upstream speeds:
$$r_{\text{down}} = \frac{36}{3} = 12\text{ km/hr}, \qquad r_{\text{up}} = \frac{36}{6} = 6\text{ km/hr}$$
Average them for the boat's speed, and take half the difference for the current:
$$b = \frac{12 + 6}{2} = \mathbf{9\text{ km/hr}}, \qquad c = \frac{12 - 6}{2} = \mathbf{3\text{ km/hr}}$$

---

## Quick Tips & Pitfalls
- **Read carefully who starts when:** In catch-up problems, check whether the question asks for the time since the *second* traveler left or since the *first* traveler left.
- **Compute the head start first:** If one object leaves earlier, advance it to the moment the second object starts, then use $t = \frac{\text{gap}}{r_1 - r_2}$.
- **Current cancels on the average of speeds, NOT times:** The still-water speed is the average of the upstream and downstream *speeds*, not the total distance divided by total time.

---

**Parent Topic:** [Rates, Distance & Work](/math_tree/lesson/arith_rates_work)
