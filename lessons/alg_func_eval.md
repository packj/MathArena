# Function Evaluation, Composition & Inverses

## Core Idea
A function $f(x)$ is a rule that turns an input $x$ into a single output $f(x)$. Whether you are evaluating nested compositions like $f(g(x))$, reversing a function to find $f^{-1}(x)$, or decoding a custom symbol like $a \diamond b$, the key is **strictly substituting the entire input expression** into the rule from the inside out.

## Key Formulas

### 1. Function Composition
- $(f \circ g)(x) = f(g(x))$: **evaluate the inner function $g(x)$ first**, then feed that output into $f$.
- In general, order matters: $f(g(x)) \ne g(f(x))$.

### 2. Inverse Functions ($f^{-1}$)
- An inverse function undoes $f$: $f^{-1}(f(x)) = x$ and $f(f^{-1}(x)) = x$.
- **Key equivalence:** $f(a) = b \iff f^{-1}(b) = a$.
- **Finding $f^{-1}(x)$ algebraically:**
  1. Write $y = f(x)$.
  2. Swap $x$ and $y$.
  3. Solve for $y$ to get $y = f^{-1}(x)$.

### 3. Custom Operations
A symbol like $a \diamond b$ or $a \star b$ is just a two-input function: replace $a$ and $b$ in the defining formula, respecting parentheses if the operation is nested.

---

## Worked Examples

### Example 1: Nested Function Composition
> *Let $f(x) = 2x - 3$ and $g(x) = x^2 + 1$. Find $f(g(3)) - g(f(3))$.*

Evaluate each composition from the inside out:
- **For $f(g(3))$:** First $g(3) = 3^2 + 1 = 10$, then $f(10) = 2(10) - 3 = 17$.
- **For $g(f(3))$:** First $f(3) = 2(3) - 3 = 3$, then $g(3) = 3^2 + 1 = 10$.

Subtract the two results:
$$17 - 10 = \mathbf{7}$$

---

### Example 2: Evaluating an Inverse Function
> *If $f(x) = \dfrac{3x - 5}{2}$, find $f^{-1}(7)$.*

Find the inverse function $f^{-1}(x)$ by setting $y = \frac{3x - 5}{2}$, swapping $x$ and $y$, and solving for $y$:
$$x = \frac{3y - 5}{2} \implies 2x = 3y - 5 \implies y = \frac{2x + 5}{3}$$
Thus $f^{-1}(x) = \dfrac{2x + 5}{3}$. Plug in $x = 7$:
$$f^{-1}(7) = \frac{2(7) + 5}{3} = \mathbf{\frac{19}{3}}$$
*(Shortcut: You can also just solve $f(a) = 7$ directly: $\frac{3a - 5}{2} = 7 \implies a = \frac{19}{3}$.)*

---

### Example 3: Custom Binary Operation
> *Define the operation $a \diamond b = a^2 - ab + b$. What is $(3 \diamond 2) \diamond 4$?*

Evaluate the parentheses first:
$$3 \diamond 2 = 3^2 - 3(2) + 2 = 9 - 6 + 2 = 5$$
Now substitute $5$ into the outer operation:
$$5 \diamond 4 = 5^2 - 5(4) + 4 = 25 - 20 + 4 = \mathbf{9}$$

---

## Quick Tips & Pitfalls
- **$f^{-1}(x)$ is not $\frac{1}{f(x)}$:** The $-1$ superscript denotes the *inverse function*, never the reciprocal.
- **Evaluate inside-out:** Always compute the innermost parentheses first in $f(g(3))$ or $(3 \diamond 2) \diamond 4$.
- **Use $f(a) = b$ for single-value inverse questions:** If you only need $f^{-1}(7)$, solving $f(a) = 7$ is faster and less error-prone than finding the full formula for $f^{-1}(x)$.

---

**Parent Topic:** [Functions, Lines & Logs](/math_tree/lesson/alg_functions_logs)
