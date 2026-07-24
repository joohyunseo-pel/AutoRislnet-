#!/usr/bin/env python3

import sys
import networkx as nx
from math import sqrt

def average(lst):
    return sum(lst) / len(lst)

def stddev(lst):
    n = len(lst)
    total = sum(lst)
    sumsqr = sum(i**2 for i in lst)
    try:
        sd = sqrt((sumsqr / n) - (total / n) ** 2)
    except ValueError:
        sd = 0
    return sd

# ─────────────────────────────────────
# Verify arguments
if len(sys.argv) != 2:
    print("Usage: ./calculate_bc_cc.py <Adj_sparse_file>")
    sys.exit(1)

InFile = sys.argv[1]

# ─────────────────────────────────────
# Load input file
with open(InFile, 'r') as a:
    lines = [line.strip() for line in a if line.strip()]

try:
    NodeList = set()
    Edge_list = []

    for line in lines[1:]:  # First line is the number of nodes
        a, b = map(int, line.split(","))
        NodeList.update([a, b])
        Edge_list.append((a, b))

    Nodes = sorted(NodeList)

except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)

# ─────────────────────────────────────
# Create Graph and calculate centrality
G = nx.Graph()
G.add_nodes_from(Nodes)
G.add_edges_from(Edge_list)

bc = nx.betweenness_centrality(G)
cc = nx.closeness_centrality(G)

bcs = list(bc.values())
ccs = list(cc.values())

bc_avg, bc_stddev = average(bcs), stddev(bcs)
cc_avg, cc_stddev = average(ccs), stddev(ccs)

# Calculate Z-scores
bc_Z = {m: (bc[m] - bc_avg) / bc_stddev if bc_stddev != 0 else 0 for m in Nodes}
cc_Z = {m: (cc[m] - cc_avg) / cc_stddev if cc_stddev != 0 else 0 for m in Nodes}

# ─────────────────────────────────────
# Save results
with open("centrality.csv", "w") as out:
    out.write("Residue,BC_Z,CC_Z\n")
    for m in Nodes:
        out.write(f"{m},{bc_Z[m]},{cc_Z[m]}\n")

with open("bc.txt", "w") as f_bc:
    for m in Nodes:
        f_bc.write(f"{m}\t{bc_Z[m]}\n")

with open("cc.txt", "w") as f_cc:
    for m in Nodes:
        f_cc.write(f"{m}\t{cc_Z[m]}\n")

print("Success: BC and CC calculation complete. Results saved to bc.txt, cc.txt, and centrality.csv.")

