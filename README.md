# Quantum Teleportation with Mid-Circuit Feed-Forward

**Project 12 — Quantum Communication & Dynamic Circuits**

This VS Code project implements a three-qubit quantum teleportation protocol using Qiskit 2.x dynamic circuits. Alice prepares a payload on `q0`; Alice and Bob share a Bell pair on `q1,q2`; Alice performs a Bell-basis measurement; Qiskit's `if_test` applies conditional X/Z corrections to Bob's `q2`.

## Requirements

- Python 3.10 or newer (Python 3.11 recommended)
- VS Code and the Python extension
- Internet access for the first package installation

## Setup (Windows PowerShell)

Open this folder in VS Code, then run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Select the `.venv` interpreter in VS Code: `Ctrl+Shift+P` → **Python: Select Interpreter**.

## Run

```powershell
python main.py
```

The program first runs a small Aer smoke test, prints and saves the circuit diagram, runs ideal verification for four named states plus 20 random Bloch-sphere states, then performs a noisy Aer benchmark.

Generated outputs:
- `ideal_results.csv` — Alice's measurement distribution and Bob's verification success for each input state.
- `noise_results.csv` — average verification success at each noise parameter.
- `noise_fidelity.png` — noise curve and classical 2/3 reference line.
- `teleportation_circuit.png` — circuit diagram (if Matplotlib rendering is supported).

## Run individual modules

```powershell
python fidelity_verifier.py
python noise_benchmark.py
```

## Important interpretation

Bob's verification success is measured by applying the inverse of the state-preparation unitary to Bob's qubit and measuring it. In the ideal simulator it should be 1.0 (up to simulator/API behavior). In the noisy simulator it estimates the probability that the reconstructed state passes this inverse-unitary test; it is an operational verification score, not a full state-tomography fidelity estimate for every individual state.

The noise values are deliberately chosen simulation parameters. They are **not** measured hardware error rates. Aer simulation is not a physical QPU experiment and does not demonstrate a real long-distance quantum network. Do not report expected benchmark values as your own results: run the code and use the generated CSV files.

## Troubleshooting

- Confirm the `.venv` interpreter is selected in VS Code.
- Run `python -m pip show qiskit qiskit-aer` to inspect installed versions.
- If dynamic `if_test` execution fails, update both packages with `python -m pip install --upgrade qiskit qiskit-aer`.
- Keep the complete error traceback when asking for debugging help.

## Project flow

1. Prepare arbitrary payload state `U(theta, phi, lambda)|0>` on q0.
2. Create the shared Bell pair on q1 and q2.
3. Apply CX(0,1), H(0) for Alice's Bell-basis encoder.
4. Measure q0 and q1 mid-circuit.
5. Apply conditional X and Z corrections on q2 using `if_test`.
6. Apply U† on q2 and measure Bob's verification bit.
7. Sweep random states and noise levels; save results and plots.
