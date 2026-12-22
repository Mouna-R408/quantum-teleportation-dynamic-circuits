"""Run the complete quantum teleportation project."""
from qiskit import transpile
from qiskit_aer import AerSimulator
from teleport_circuit import build_teleportation_circuit
from fidelity_verifier import run_ideal_tests
from noise_benchmark import run_noise_benchmark

def save_circuit_diagram():
    qc = build_teleportation_circuit(1.1, 0.7, 0.2, verify=True)
    print("\n--- Dynamic teleportation circuit ---")
    print(qc.draw(output="text"))
    try:
        qc.draw(output="mpl", filename="teleportation_circuit.png", fold=-1)
        print("Saved teleportation_circuit.png")
    except Exception as exc:
        print(f"Could not save circuit image (text diagram is still available): {exc}")

def smoke_test():
    """Check Aer can execute one dynamic-circuit circuit before long runs."""
    qc = build_teleportation_circuit(0.8, 0.4, 0.0, verify=True)
    simulator = AerSimulator()
    compiled = transpile(qc, simulator, optimization_level=0)
    counts = simulator.run(compiled, shots=256).result().get_counts()
    print("Smoke test counts:", counts)

if __name__ == "__main__":
    print("QUANTUM TELEPORTATION WITH MID-CIRCUIT FEED-FORWARD")
    smoke_test()
    save_circuit_diagram()
    print("\nRunning ideal-state verification...")
    run_ideal_tests(random_count=20)
    print("\nRunning noisy-simulator benchmark...")
    run_noise_benchmark(random_count=20)
    print("\nFinished. Inspect the generated CSV files and PNG figures.")
