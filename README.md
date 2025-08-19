# Network Topology Tool - Prototype (v2)
This prototype parses Cisco-like router configuration files and builds a hierarchical topology, performs basic validations, runs a simple multithreaded Day-1/Day-2 simulator, and **generates a Packet Tracer–style topology diagram `topology.png`**.

**New in v2**:
- `topology.py` — generates `topology.png` using `networkx` + `matplotlib`.
- `main.py` now invokes topology generation automatically after analysis.

**How to run (Windows)**:
1. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
2. Run the tool (from the package folder):
   ```powershell
   python main.py --conf-dir conf --run-sim
   ```

Output files:
- `report.json` — topology + detected issues.
- `logs/sim_logs.json` — simulation logs.
- `topology.png` — auto-generated topology diagram (Packet Tracer–style).

