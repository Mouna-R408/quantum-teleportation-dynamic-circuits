
"""Dynamic-circuit quantum teleportation using Qiskit 2.x."""

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister


def build_teleportation_circuit(theta, phi, lam=0.0, verify=True):

    q = QuantumRegister(3, "q")

    c0 = ClassicalRegister(1, "c0")
    c1 = ClassicalRegister(1, "c1")
    bob = ClassicalRegister(1, "bob")

    qc = QuantumCircuit(q, c0, c1, bob)

    # Create a separate one-qubit preparation gate.
    prep = QuantumCircuit(1, name="StatePreparation")
    prep.u(theta, phi, lam, 0)

    prep_gate = prep.to_gate(label="U")

    # Alice prepares the unknown payload state on q0.
    qc.append(prep_gate, [q[0]])
    qc.barrier()

    # Create shared Bell pair between q1 and q2.
    qc.h(q[1])
    qc.cx(q[1], q[2])
    qc.barrier()

    # Alice performs Bell-basis encoding.
    qc.cx(q[0], q[1])
    qc.h(q[0])
    qc.barrier()

    # Mid-circuit measurements.
    qc.measure(q[0], c0[0])
    qc.measure(q[1], c1[0])

    # Dynamic feed-forward corrections.
    with qc.if_test((c1, 1)):
        qc.x(q[2])

    with qc.if_test((c0, 1)):
        qc.z(q[2])

    qc.barrier()

    # Verify Bob's reconstructed state using U dagger.
    if verify:
        qc.append(prep_gate.inverse(), [q[2]])
        qc.measure(q[2], bob[0])

    return qc


def decode_counts(counts):

    alice = {
        "00": 0,
        "01": 0,
        "10": 0,
        "11": 0
    }

    bob_zero = 0
    total = sum(counts.values())

    for raw, number in counts.items():

        parts = raw.split()

        if len(parts) != 3:
            raise ValueError(f"Unexpected count format: {raw}")

        bob_bits, c1_bits, c0_bits = parts

        alice_key = c1_bits[-1] + c0_bits[-1]

        alice[alice_key] += number

        if bob_bits[-1] == "0":
            bob_zero += number

    fidelity = bob_zero / total if total else 0.0

    return alice, fidelity
