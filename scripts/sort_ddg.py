#!/usr/bin/env python3
import pandas as pd
import sys
import os
import re

def restore_residue_number(description, actual_start_num):
    """
    Restores the original PDB residue numbering by applying a universal offset.
    Formula: Rosetta_Index (1-based) + (PDB_Start_Number - 1)
    """
    try:
        # Regex matches mutation format: e.g., A23K (WT_AA, Rosetta_Num, Mut_AA)
        match = re.search(r"([A-Za-z])(\d+)([A-Za-z])", description)
        if match:
            wt_aa, rosetta_num, mut_aa = match.groups()
            # Calculate the actual PDB residue number
            real_num = int(rosetta_num) + (actual_start_num - 1)
            return f"{wt_aa}{real_num}{mut_aa}"
        return description
    except Exception:
        return description

def process_ddg(file_path, actual_start_num):
    """
    Parses Rosetta's ddg_predictions.out, applies the PDB offset, 
    and sorts the results by the 'total' ddG score.
    """
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return

    output_path = os.path.splitext(file_path)[0] + "_final_real_numbers.csv"

    try:
        data = []
        columns = None
        
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                # Split by whitespace
                parts = re.split(r'\s+', line)
                
                # Remove 'ddG:' prefix if present
                if parts[0] == 'ddG:':
                    parts = parts[1:]
                
                # Detect the header row containing 'total'
                if 'total' in [p.lower() for p in parts] and columns is None:
                    columns = parts
                    continue
                
                # Append data row
                if columns and len(parts) >= len(columns):
                    data.append(parts[:len(columns)])

        if not data:
            print("Error: No data rows found in the output file.")
            return

        df = pd.DataFrame(data, columns=columns)
        
        # Normalize column names
        df.columns = [c.strip() for c in df.columns]
        
        # Identify key columns
        desc_col = [c for c in df.columns if 'description' in c.lower()][0]
        total_col = [c for c in df.columns if 'total' in c.lower()][0]

        # Convert to numeric
        df[total_col] = pd.to_numeric(df[total_col], errors='coerce')
        
        # Apply the universal residue offset
        df[desc_col] = df[desc_col].apply(lambda x: restore_residue_number(str(x), actual_start_num))

        # Sort by total ddG (ascending)
        df_sorted = df.dropna(subset=[total_col]).sort_values(by=total_col, ascending=True)

        # Save to CSV
        df_sorted.to_csv(output_path, index=False, encoding='utf-8-sig')

        print(f"--- Processing Complete ---")
        print(f"Applied offset (Start Residue): {actual_start_num}")
        print(f"Sorted results saved to: {output_path}")
        print("\n--- Top 5 Candidates ---")
        print(df_sorted[[desc_col, total_col]].head(5).to_string(index=False))

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 sort_ddg.py <filename> <start_residue_number>")
        sys.exit(1)
        
    process_ddg(sys.argv[1], int(sys.argv[2]))
    
