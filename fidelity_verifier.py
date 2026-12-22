"""Ideal-simulator tests across representative and random input states."""
import csv
import numpy as np
from qiskit import transpile
from qiskit_aer import AerSimulator
from teleport_circuit import build_teleportation_circuit, decode_counts

SHOTS = 2048

def test_states():
    return [
        ("|0>", 0.0, 0.0),
        ("|1>", np.pi, 0.0),
        ("|+>", np.pi / 2, 0.0),
        ("|+i>", np.pi / 2, np.pi / 2),
    ]

def run_ideal_tests(random_count=20, seed=42):
    rng = np.random.default_rng(seed)
    cases = test_states()
    # Uniform points on the Bloch sphere: cos(theta) uniform in [-1,1].
    for i in range(random_count):
        theta = float(np.arccos(rng.uniform(-1.0, 1.0)))
        phi = float(rng.uniform(0.0, 2.0 * np.pi))
        cases.append((f"random_{i+1}", theta, phi))

    simulator = AerSimulator()
    rows = []
    for name, theta, phi in cases:
        qc = build_teleportation_circuit(theta, phi, 0.0, verify=True)
        compiled = transpile(qc, simulator, optimization_level=0)
        raw_counts = simulator.run(compiled, shots=SHOTS).result().get_counts()
        alice, fidelity = decode_counts(raw_counts)
        rows.append({
            "state": name, "theta": theta, "phi": phi,
            "alice_00": alice["00"], "alice_01": alice["01"],
            "alice_10": alice["10"], "alice_11": alice["11"],
            "bob_verification_success": fidelity,
            "shots": SHOTS
        })
        print(f"{name:10s} | Bob verification success = {fidelity:.4f} | Alice = {alice}")

    with open("ideal_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("\nSaved ideal_results.csv")
    return rows

if __name__ == "__main__":
    run_ideal_tests()
