#!/usr/local/anaconda3/bin/python

import sys

# Check for correct number of arguments
if len(sys.argv) != 2:
    print("Usage: ./sparse.py <Adj_file>")
    sys.exit()

adj_file = sys.argv[1]
sparse_file = adj_file + "_sparse"
resid_file = "resid_list.txt"

# 1. Load the adjacency matrix file
with open(adj_file, 'r') as f:
    # Read, strip whitespace, and handle potential empty lines
    lines = [line.strip().replace(" ", "") for line in f if line.strip()]

# 2. Load the residue list
try:
    with open(resid_file, 'r') as f:
        resid_list = [int(line.strip()) for line in f if line.strip()]
except FileNotFoundError:
    print("Error: resid_list.txt not found in the current directory.")
    sys.exit()

# Verify that the residue list size matches the matrix dimensions
if len(resid_list) != len(lines):
    print(f"Error: The size of resid_list.txt ({len(resid_list)}) does not match the Adjacency matrix dimensions ({len(lines)}).")
    sys.exit()

# 3. Write the sparse matrix file
with open(sparse_file, 'w') as out:
    out.write(f"{len(lines)}\n")
    for row_idx, line in enumerate(lines):
        for col_idx, val in enumerate(line):
            # Only record connected residues (where value is '1')
            if val == "1":
                res_i = resid_list[row_idx]
                res_j = resid_list[col_idx]
                out.write(f"{res_i},{res_j}\n")

print(f"Sparse matrix successfully saved to: {sparse_file}")

