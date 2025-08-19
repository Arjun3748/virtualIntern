Sample run (from inside the package root):

# Windows
python -m pip install -r requirements.txt
python main.py --conf-dir conf --run-sim

This will parse conf/R*/config.dump, build a topology, create report.json with issues,
generate topology.png, and run a short simulation whose logs are saved under logs/sim_logs.json.
