#!/usr/bin/env python3

import sys

# MaxASA reference values (Tien et al., 2013)
maxasa = {
    'A': 121, 'R': 265, 'N': 187, 'D': 187, 'C': 148,
    'Q': 214, 'E': 214, 'G': 97,  'H': 216, 'I': 195,
    'L': 191, 'K': 230, 'M': 203, 'F': 228, 'P': 154,
    'S': 143, 'T': 163, 'W': 264, 'Y': 255, 'V': 165
}

def compute_rasa_from_dssp(dssp_path, output_path=None):
    """
    Parses DSSP output file and calculates Relative Solvent Accessibility (RASA).
    """
    try:
        with open(dssp_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: File not found: {dssp_path}")
        sys.exit(1)

    data_started = False
    results = []

    for line in lines:
        # Detect the start of the data section in DSSP file
        if line.startswith("  #  RESIDUE"):
            data_started = True
            continue
        if data_started:
            try:
                # Extract residue number, amino acid, and accessibility (ACC)
                res_num = int(line[5:10].strip())
                aa = line[13].strip()
                acc = int(line[34:38].strip())
                
                if aa in maxasa:
                    rasa = acc / maxasa[aa]
                    results.append((res_num, aa, acc, rasa))
            except Exception:
                # Skip malformed lines or breaks in the data
                continue

    # Write to CSV or print to console
    if output_path:
        with open(output_path, 'w') as out:
            out.write("Residue_Number,Amino_Acid,ACC,RASA\n")
            for res_num, aa, acc, rasa in results:
                out.write(f"{res_num},{aa},{acc},{rasa:.3f}\n")
        print(f"RASA values successfully written to: {output_path}")
    else:
        print("Residue_Number  AA  ACC  RASA")
        for res_num, aa, acc, rasa in results:
            print(f"{res_num:>14}  {aa}  {acc:>4}  {rasa:.3f}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 compute_rasa.py <dssp_file> [output_csv]")
        sys.exit(1)

    dssp_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    compute_rasa_from_dssp(dssp_file, output_file)
    
