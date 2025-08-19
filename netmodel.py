import networkx as nx
from collections import defaultdict

def build_topology(parsed_configs):
    G = nx.Graph()
    # add nodes
    for name, cfg in parsed_configs.items():
        G.add_node(name, type='router', hostname=cfg.get('hostname'), interfaces=cfg.get('interfaces', []))
    # simple heuristic: connect routers if one interface description mentions 'to-Rx' that matches other hostname
    hostnames = {cfg.get('hostname'): name for name, cfg in parsed_configs.items()}
    for name, cfg in parsed_configs.items():
        for intf in cfg.get('interfaces', []):
            desc = intf.get('description','').lower()
            for h, node in hostnames.items():
                if h and h.lower() in desc and node != name:
                    # If edge already exists, attach lists of interfaces
                    if G.has_edge(name, node):
                        # append interface metadata
                        G[name][node].setdefault('interfaces', []).append(intf)
                    else:
                        G.add_edge(name, node, interfaces=[intf], bandwidth=intf.get('bandwidth'))
    return G

def analyze_topology(G):
    issues = []
    # duplicate IPs
    ip_map = defaultdict(list)
    for n,d in G.nodes(data=True):
        for intf in d.get('interfaces', []):
            if 'ip' in intf:
                ip_map[intf['ip']].append((n,intf['name']))
    for ip, lst in ip_map.items():
        if len(lst) > 1:
            issues.append({'type':'duplicate_ip','ip':ip,'locations':lst})
    # mtu mismatches across edges
    for u,v,e in G.edges(data=True):
        mtu_u = None
        mtu_v = None
        # mtu of connecting interface
        for intf in G.nodes[u]['interfaces']:
            if 'description' in intf and G.nodes[v]['hostname'].lower() in intf['description'].lower():
                mtu_u = intf.get('mtu')
        for intf in G.nodes[v]['interfaces']:
            if 'description' in intf and G.nodes[u]['hostname'].lower() in intf['description'].lower():
                mtu_v = intf.get('mtu')
        if mtu_u and mtu_v and mtu_u != mtu_v:
            issues.append({'type':'mtu_mismatch','between':(u,v),'mtu':(mtu_u,mtu_v)})
    return issues
