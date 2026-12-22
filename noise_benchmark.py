"""Noisy AerSimulator benchmark using depolarizing and readout errors."""
import csv
import numpy as np
import matplotlib.pyplot as plt
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
from teleport_circuit import build_teleportation_circuit, decode_counts

SHOTS = 4096
CLASSICAL_LIMIT = 2.0 / 3.0

def make_noise_model(gate_error, readout_error):
    model = NoiseModel()
    if gate_error > 0:
        model.add_all_qubit_quantum_error(depolarizing_error(gate_error, 1), ["u", "h", "x", "z"])
        model.add_all_qubit_quantum_error(depolarizing_error(min(1.0, 2*gate_error), 2), ["cx"])
    if readout_error > 0:
        p = readout_error
        model.add_all_qubit_readout_error(ReadoutError([[1-p, p], [p, 1-p]]))
    return model

def run_noise_benchmark(random_count=20, seed=7):
    rng = np.random.default_rng(seed)
    states = []
    for _ in range(random_count):
        theta = float(np.arccos(rng.uniform(-1.0, 1.0)))
        phi = float(rng.uniform(0.0, 2.0*np.pi))
        states.append((theta, phi))

    # Error probabilities are model parameters, not measured hardware error rates.
    levels = [0.0, 0.001, 0.005, 0.01, 0.02, 0.03, 0.05]
    rows = []
    for level in levels:
        simulator = AerSimulator(noise_model=make_noise_model(level, level))
        fidelities = []
        for theta, phi in states:
            qc = build_teleportation_circuit(theta, phi, 0.0, verify=True)
            compiled = __import__("qiskit").transpile(qc, simulator, optimization_level=0)
            counts = simulator.run(compiled, shots=SHOTS).result().get_counts()
            _, fidelity = decode_counts(counts)
            fidelities.append(fidelity)
        avg = float(np.mean(fidelities))
        rows.append({"noise_parameter": level, "average_verification_success": avg,
                     "classical_limit": CLASSICAL_LIMIT, "states": random_count, "shots_per_state": SHOTS})
        print(f"noise={level:.3f} | average verification success={avg:.4f}")

    with open("noise_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    plt.figure(figsize=(8, 5))
    plt.plot([r["noise_parameter"] for r in rows],
             [r["average_verification_success"] for r in rows], marker="o", label="Teleportation")
    plt.axhline(CLASSICAL_LIMIT, linestyle="--", label="Classical limit (2/3)")
    plt.xlabel("Noise parameter (depolarizing + readout)")
    plt.ylabel("Average verification success")
    plt.title("Quantum Teleportation: Noise Sensitivity")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("noise_fidelity.png", dpi=200)
    plt.show()
    print("Saved noise_results.csv and noise_fidelity.png")
    return rows

if __name__ == "__main__":
    run_noise_benchmark()
