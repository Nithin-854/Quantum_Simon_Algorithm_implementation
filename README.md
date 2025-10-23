# Simon's Algorithm: Quantum vs. Classical Showdown

This project provides a complete Python implementation of Simon's algorithm using Qiskit. It directly compares the **exponential speedup** of the quantum approach against the best-known classical (probabilistic) algorithm.

The script runs both algorithms, measures the number of oracle queries required for each, and generates a plot to visualize the massive performance gap.

## The Problem

Simon's problem asks us to find a hidden "secret" bitstring $s$ for a given black-box function $f(x)$. We are promised that this function has a special property:

$f(x) = f(y)$ if and only if $y = x \oplus s$

(Where $\oplus$ is the bitwise XOR operation).

* **Classical Solution:** The best classical strategy is to randomly query the function until you find a "collision" (two different inputs, $x_1$ and $x_2$, that give the same output). Once you find one, you can find the secret: $s = x_1 \oplus x_2$. This takes, on average, $O(2^{n/2})$ queries.
* **Quantum Solution:** Simon's algorithm brilliantly uses quantum superposition and interference to find $s$ in $O(n)$ queries. This is an **exponential speedup** over the classical method.

## Requirements

To run this script, you will need the following Python libraries. You can install them using pip:

```bash
pip install numpy
pip install matplotlib
pip install qiskit
pip install qiskit-aer
```


## How to Run

Save the code as a Python file (for example, `simon_showdown.py`).

Run the script from your terminal:

```bash
python simon_showdown.py
```

## Expected Output

Running Performance Showdown: Quantum vs. Classical
| n  | Secret s   | Classical Queries | Quantum Queries |
|----|-------------|------------------:|----------------:|
| 3  | 011         | 4                 | 4               |
| 4  | 1011        | 6                 | 6               |
| 5  | 01101       | 8                 | 10              |
| 6  | 110100      | 12                | 13              |
| 7  | 0110101     | 20                | 16              |
| 8  | 10110110    | 27                | 24              |
| 9  | 110010110   | 42                | 19              |
| 10 | 0110110101  | 60                | 28              |


##  Code Breakdown

### `create_classical_oracle(n, s_str)`
Creates the **classical "black box" function** \( f(x) \) that satisfies Simon's promise.

---

### `create_quantum_oracle(n, s_str)`
Builds the **equivalent quantum gate** \( U_f \) for the quantum circuit.

---

### `solve_classically(n, oracle)`
Implements the **classical collision-finding algorithm** and counts the number of queries.

---

### `solve_with_simons(n, s_str)`
Implements the full **quantum algorithm**.  
This function:

- Builds the core quantum circuit:  
  **H(n) → U_f → H(n) → Measure**
- Runs the circuit \( O(n) \) times to collect \( n - 1 \) linearly independent vectors \( y \).
- Performs **classical post-processing** (Gaussian elimination over \( F_2 \))  
  to solve the system of linear equations \( y \cdot s = 0 \) and find the secret \( s \).

---

### `run_experiment()`
The **main function** that:

- Loops from \( n = 3 \) to \( 10 \)
- Orchestrates the **comparison**
- Records the **results**
- Calls the **plotting function**


