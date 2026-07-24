#!/usr/bin/env python3

import sys
import os

def parse_args():
    """Parses command line arguments for structure file and chain ID."""
    if len(sys.argv) != 3:
        print("Usage: python3 prepare_structure.py -structure=XXXX.pdb -chain=A")
        sys.exit(1)

    structure_file = None
    chain_id = None

    for arg in sys.argv[1:]:
        if arg.startswith("-structure="):
            structure_file = arg.split("=", 1)[1]
        elif arg.startswith("-chain="):
            chain_id = arg.split("=", 1)[1]

    if structure_file is None or chain_id is None:
        print("Error: both -structure and -chain must be provided.")
        print("Usage: python3 prepare_structure.py -structure=XXXX.pdb -chain=A")
        sys.exit(1)

    if len(chain_id) != 1:
        print("Error: chain must be a single character, e.g., A")
        sys.exit(1)

    return structure_file, chain_id


def main():
    structure_file, chain_id = parse_args()

    if not os.path.isfile(structure_file):
        print(f"Error: file not found -> {structure_file}")
        sys.exit(1)

    pdb_basename = os.path.basename(structure_file)      # e.g., 6cl4.pdb
    pdb_code = os.path.splitext(pdb_basename)[0]         # e.g., 6cl4
    output_pdb = f"{pdb_code}_{chain_id}_cleared.pdb"

    filtered_lines = []
    detected_chains = set()

    # Extract atoms for the specified chain
    with open(structure_file, "r") as f:
        for line in f:
            if line.startswith("ATOM"):
                if len(line) > 21:
                    detected_chains.add(line[21])
                    if line[21] == chain_id:
                        filtered_lines.append(line.rstrip("\n"))

    if not filtered_lines:
        print(f"Error: no ATOM lines found for chain '{chain_id}'")
        if detected_chains:
            print("Detected chains in file:", ", ".join(sorted(detected_chains)))
        sys.exit(1)

    # Save the filtered structure
    with open(output_pdb, "w") as out:
        for line in filtered_lines:
            out.write(line + "\n")

    print("OK: Chain extraction complete")
    print(f"OK: Input PDB      : {structure_file}")
    print(f"OK: Selected chain : {chain_id}")
    print(f"OK: Output PDB     : {output_pdb}")
    print(f"OK: ATOM lines kept: {len(filtered_lines)}")


if __name__ == "__main__":
    main()
    
