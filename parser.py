import re
from collections import defaultdict

def parse_config(path):
    data = open(path).read().splitlines()
    hostname = None
    interfaces = []
    cur_intf = None
    for line in data:
        line = line.strip()
        if not line: continue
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
        elif line.startswith('mtu') and cur_intf is not None:
            try:
                cur_intf['mtu'] = int(line.split()[1])
            except:
                pass
        elif line.startswith('bandwidth') and cur_intf is not None:
            try:
                cur_intf['bandwidth'] = int(line.split()[1])
            except:
                pass
        elif line.startswith('!'):
            continue
    if cur_intf:
        interfaces.append(cur_intf)
    return {'hostname': hostname, 'interfaces': interfaces}
