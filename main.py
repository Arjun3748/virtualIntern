#!/usr/bin/env python3
import os, argparse, json, time, logging
from parser import parse_config
from netmodel import build_topology, analyze_topology
from simulator import RouterThread
from topology import draw_topology
from queue import Queue

def discover_configs(conf_dir):
    cfgs = {}
    for root, dirs, files in os.walk(conf_dir):
        for f in files:
            if f.endswith('.dump'):
                path = os.path.join(root, f)
                key = os.path.basename(root)  # R1, R2 ...
                cfgs[key] = parse_config(path)
    return cfgs

def assign_ports(G, base=10000):
    mapping = {}
    i = 0
    for n in G.nodes():
        mapping[n] = base + i
        i += 1
    return mapping

def run_simulation(G, parsed):
    # assign ports and prepare neighbor lists
    ports = assign_ports(G)
    logq = Queue()
    threads = {}
    for n in G.nodes():
        neighbors = []
        for nbr in G.neighbors(n):
            neighbors.append((nbr, ports[nbr]))
        t = RouterThread(n, ports[n], neighbors, logq)
        t.start()
        threads[n] = t
    print('Simulator started. Running 8 seconds...')
    time.sleep(8)
    # simulate a link failure: pick first edge and stop sending to that neighbor by killing neighbor thread
    if G.number_of_edges() > 0:
        u,v = list(G.edges())[0]
        print(f'Simulating failure of node {v} (stopping its thread)')
        threads[v].stop()
    time.sleep(4)
    # stop all
    for t in threads.values():
        t.stop()
    # collect logs
    logs = []
    while not logq.empty():
        logs.append(logq.get())
    return logs

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--conf-dir', default='conf', help='Config directory')
    parser.add_argument('--run-sim', action='store_true', help='Run day-1/day-2 simulation')
    args = parser.parse_args()

    parsed = discover_configs(args.conf_dir)
    print('Parsed configs:', list(parsed.keys()))
    G = build_topology(parsed)
    issues = analyze_topology(G)
    report = {'nodes': list(G.nodes()), 'edges': list(G.edges()), 'issues': issues}
    with open('report.json','w') as f:
        json.dump(report, f, indent=2)
    print('Report written to report.json')
    # draw topology image
    try:
        out = draw_topology(G, parsed, out='topology.png')
        print('Topology diagram written to', out)
    except Exception as e:
        print('Failed to draw topology:', e)
    if args.run_sim:
        logs = run_simulation(G, parsed)
        os.makedirs('logs', exist_ok=True)
        with open('logs/sim_logs.json','w') as f:
            json.dump(logs, f, indent=2)
        print('Simulation logs written to logs/sim_logs.json')

if __name__=='__main__':
    os.makedirs('logs', exist_ok=True)
    main()
