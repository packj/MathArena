# Factors & Multiples

## Big Picture
Every integer has a hidden "anatomy" made of its divisors. Understanding how those divisors fit together lets you answer tricky questions in seconds: How quickly can two flashing lights line up again? How many factors does $720$ have? What do all those factors add up to? Mastering factors and multiples turns brute-force listing into clean, reliable formulas.

## Core Ideas & Toolkit
- **$\gcd$ and $\operatorname{lcm}$:** Using prime factorizations, $\gcd(a, b)$ keeps the smaller exponent on each prime and $\operatorname{lcm}(a, b)$ keeps the larger exponent. For any two positive integers $a$ and $b$:
  $$\gcd(a, b) \cdot \operatorname{lcm}(a, b) = a b$$
  When numbers are too big to factor, the **Euclidean Algorithm** finds $\gcd(a, b)$ fast using $\gcd(a, b) = \gcd(b, a \bmod b)$.
- **Number of Divisors ($\tau(n)$):** From $n = p_1^{a_1} p_2^{a_2} \cdots p_k^{a_k}$, each prime $p_i$ can be chosen $0, 1, \dots, a_i$ times, giving:
  $$\tau(n) = (a_1 + 1)(a_2 + 1)\cdots(a_k + 1)$$
- **Sum and Product of Divisors:** The sum of divisors $\sigma(n)$ multiplies geometric series for each prime:
  $$\sigma(n) = (1 + p_1 + \dots + p_1^{a_1})(1 + p_2 + \dots + p_2^{a_2})\cdots$$
  Meanwhile, pairing divisors $d$ with $n/d$ shows the product of all divisors of $n$ is $n^{\tau(n)/2}$.

## How It Connects
Suppose $\gcd(a, b) = 6$, $\operatorname{lcm}(a, b) = 180$, and you want to know how many divisors $a \cdot b$ has. Using the $\gcd$-$\operatorname{lcm}$ identity, $a \cdot b = 6 \times 180 = 1080 = 2^3 \cdot 3^3 \cdot 5^1$. Then $\tau(1080) = (3+1)(3+1)(1+1) = 32$ divisors—no need to even find $a$ and $b$!

---

## Outline & Navigation
- [GCD & LCM](/math_tree/lesson/nt_gcd_lcm) — Greatest common divisor, least common multiple, Euclidean algorithm, and the $\gcd \cdot \operatorname{lcm} = ab$ identity.
- [Number of Divisors](/math_tree/lesson/nt_num_divisors) — Using $\tau(n)$ to count divisors and build the smallest number with a target divisor count.
- [Sum & Product of Divisors](/math_tree/lesson/nt_sum_prod_divisors) — Computing $\sigma(n)$, perfect numbers, and products of all divisors.

**Parent Topic:** [Divisibility, Factors & Multiples](/math_tree/lesson/nt_div_factors)
