import os
import networkx as nx
import matplotlib.pyplot as plt
from collections import defaultdict
from ipaddress import ip_network

def parse_config(path):
    with open(path) as f:
        data = f.read().splitlines()
    hostname = None
    interfaces = []
    cur_intf = None
    for line in data:
        line = line.strip()
        if not line: 
            continue
        if line.startswith('hostname'):
            hostname = line.split()[1]
        elif line.startswith('interface'):
            if cur_intf:
                interfaces.append(cur_intf)
            cur_intf = {'name': line.split()[1]}
        elif line.startswith('description') and cur_intf is not None:
            cur_intf['description'] = ' '.join(line.split()[1:])
        elif line.startswith('ip address') and cur_intf is not None:
            parts = line.split()
            cur_intf['ip'] = parts[2]
            cur_intf['mask'] = parts[3]
        elif line.startswith('!'):
            continue
    if cur_intf:
        interfaces.append(cur_intf)
    return {'hostname': hostname, 'interfaces': interfaces}

def build_topology(config_dir):
    configs = {}
    for fname in os.listdir(config_dir):
        if fname.endswith(".dump"):
            conf = parse_config(os.path.join(config_dir, fname))
            configs[conf['hostname']] = conf

    G = nx.Graph()

    # Add routers as nodes
    for hostname, conf in configs.items():
        G.add_node(hostname, type="router")

    # Add edges using descriptions
    for hostname, conf in configs.items():
        for intf in conf['interfaces']:
            if 'description' in intf and 'ip' in intf:
                desc = intf['description']
                if desc.startswith("to "):  # e.g. "to R2"
                    neighbor = desc.split()[1]
                    if neighbor in configs:
                        # Edge label = IP + mask
                        edge_label = f"{intf['ip']}/{intf['mask']}"
                        G.add_edge(hostname, neighbor, label=edge_label)

    return G

def draw_topology(G):
    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(10,7))

    nx.draw_networkx_nodes(G, pos, node_size=2000, node_color="skyblue", edgecolors="black")
    nx.draw_networkx_labels(G, pos, font_size=10, font_weight="bold")

    nx.draw_networkx_edges(G, pos, width=2)
    labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=8)

    plt.axis("off")
    plt.show()

# Example usage
# G = build_topology("Conf")
# draw_topology(G)


# ---- Run ----
if __name__ == "__main__":
    config_dir = "Conf"   # path to configs folder
    G, devices = build_topology(config_dir)
    draw_topology(G, devices)
