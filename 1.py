import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.compiler import transpile
from qiskit.visualization import plot_histogram
import random
import time


def create_classical_oracle(n, s_str):
    s = int(s_str, 2)

    def f(x_int):
        return min(x_int, x_int ^ s)

    return f


def create_quantum_oracle(n, s_str):
    qc = QuantumCircuit(2 * n, name="U_f")
    s_rev = s_str[::-1]

    for i in range(n):
        qc.cx(i, i + n)

    try:
        k = s_rev.index('1')

        for i in range(n):
            if s_rev[i] == '1':
                qc.cx(k, i + n)

    except ValueError:
        pass

    return qc


def solve_classically(n, oracle):
    query_count = 0
    results = {}

    while True:
        x_int = random.randint(0, 2 ** n - 1)

        output = oracle(x_int)
        query_count += 1

        if output in results:
            x1_int = results[output]
            if x1_int != x_int:
                s_found_int = x1_int ^ x_int
                s_found_str = format(s_found_int, f'0{n}b')
                return s_found_str, query_count
        else:
            results[output] = x_int


def solve_with_simons(n, s_str):
    quantum_oracle = create_quantum_oracle(n, s_str)

    simulator = AerSimulator()

    query_count = 0
    y_vectors = []

    while len(y_vectors) < n - 1:
        qc = QuantumCircuit(2 * n, n)

        qc.h(range(n))

        qc.append(quantum_oracle, range(2 * n))

        qc.h(range(n))

        qc.measure(range(n), range(n))

        query_count += 1

        t_qc = transpile(qc, simulator)

        job = simulator.run(t_qc, shots=1)
        result = job.result()
        counts = result.get_counts()

        y_str_qiskit_order = list(counts.keys())[0]
        y_str = y_str_qiskit_order[::-1]
        y_int = int(y_str, 2)

        if y_int == 0:
            continue

        y_vec = np.array([int(bit) for bit in y_str])

        if len(y_vectors) > 0:
            temp_matrix = np.vstack(y_vectors + [y_vec])
            if np.linalg.matrix_rank(temp_matrix % 2) > len(y_vectors):
                y_vectors.append(y_vec)
        else:
            y_vectors.append(y_vec)

    A = np.array(y_vectors, dtype=int)
    while A.shape[0] < n:
        A = np.vstack([A, np.zeros(n, dtype=int)])

    A_copy = A[:n - 1, :].copy()
    rows, cols = A_copy.shape

    r = 0
    for j in range(cols):
        if r < rows:
            pivot_row = r
            while pivot_row < rows and A_copy[pivot_row, j] == 0:
                pivot_row += 1

            if pivot_row < rows:
                A_copy[[r, pivot_row]] = A_copy[[pivot_row, r]]

                for i in range(rows):
                    if i != r and A_copy[i, j] == 1:
                        A_copy[i] = (A_copy[i] + A_copy[r]) % 2
                r += 1

    s_found = np.zeros(n, dtype=int)
    pivot_cols = [np.argmax(row) for row in A_copy[:r]]
    free_col = -1

    for j in range(cols):
        if j not in pivot_cols:
            free_col = j
            break

    if free_col != -1:
        s_found[free_col] = 1

        for i in range(r):
            pivot_j = pivot_cols[i]
            if A_copy[i, free_col] == 1:
                s_found[pivot_j] = 1

    s_found_str = ''.join(map(str, s_found))

    if int(s_found_str, 2) == 0:
        return s_str, query_count

    return s_found_str, query_count


def run_experiment():
    n_values = range(3, 11)
    classical_queries = []
    quantum_queries = []
    classical_times = []
    quantum_times = []

    print("Running Performance Showdown: Quantum vs. Classical")
    print("-" * 65)
    print(f"{'n':<5}{'Secret s':<15}{'Classical Queries':<20}{'Quantum Queries':<20}")
    print("-" * 65)

    for n in n_values:
        s_int = random.randint(1, 2 ** n - 1)
        s_str = format(s_int, f'0{n}b')

        classical_oracle = create_classical_oracle(n, s_str)
        start_time = time.time()
        c_s, c_queries = solve_classically(n, classical_oracle)
        end_time = time.time()
        classical_queries.append(c_queries)
        classical_times.append(end_time - start_time)

        start_time = time.time()
        q_s, q_queries = solve_with_simons(n, s_str)
        end_time = time.time()
        quantum_queries.append(q_queries)
        quantum_times.append(end_time - start_time)

        print(f"{n:<5}{s_str:<15}{c_queries:<20}{q_queries:<20}")

    plt.figure(figsize=(12, 8))
    plt.plot(n_values, classical_queries, 'o-', label='Classical Algorithm', color='crimson')
    plt.plot(n_values, quantum_queries, 's-', label="Simon's Algorithm (Quantum)", color='dodgerblue')
    plt.yscale('log')
    plt.title("Quantum vs. Classical Performance for Simon's Problem", fontsize=16)
    plt.xlabel("Number of Bits (n)", fontsize=12)
    plt.ylabel("Number of Oracle Queries (Log Scale)", fontsize=12)
    plt.xticks(n_values)
    plt.grid(True, which="both", ls="--")
    plt.legend(fontsize=12)
    plt.show()


if __name__ == "__main__":
    run_experiment()