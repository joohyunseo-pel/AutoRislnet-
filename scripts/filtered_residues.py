#!/usr/bin/env python3

import pandas as pd
import sys
import os

def filter_residues(base_name):
    # Use the current working directory as the base path
    base_path = os.getcwd()
    
    output_all = f"{base_name}_all_merged.csv"
    output_filtered = f"{base_name}_final_filtered.csv"

    # Load data
    try:
        df_cn = pd.read_csv(os.path.join(base_path, 'cn.txt'), sep='\s+', header=None, names=['Residue', 'Contact_Number'])
        df_cent = pd.read_csv(os.path.join(base_path, 'centrality.csv'))
        df_cons = pd.read_csv(os.path.join(base_path, 'parsed_conservation_scores.csv'))
        df_rasa = pd.read_csv(os.path.join(base_path, f'{base_name}_rasa.csv'))
    except Exception as e:
        print(f"Error: Failed to load input files: {e}")
        return

    # Rename columns for consistency
    df_cent = df_cent.rename(columns={'BC_Z': 'ZBC', 'CC_Z': 'ZCC'})
    df_cons = df_cons.rename(columns={'Residue Number': 'Residue', 'COLOR': 'Conservation_Score'})
    df_rasa = df_rasa.rename(columns={'Residue_Number': 'Residue'})

    # Merge data
    merged_all = df_cn.merge(df_cent, on='Residue') \
                      .merge(df_cons, on='Residue') \
                      .merge(df_rasa, on='Residue')

    column_order = ['Residue', 'Contact_Number', 'ZBC', 'ZCC', 'Conservation_Score', 'RASA']
    merged_all = merged_all[column_order]

    # Save merged data
    merged_all.to_csv(output_all, index=False)
    print(f"Full merge complete: {output_all} ({len(merged_all)} residues)")

    # Filtering
    filtered_data = merged_all[
        (merged_all['Contact_Number'] <= 4) &
        (merged_all['ZBC'] < 0) &
        (merged_all['ZCC'] > 0) &
        (merged_all['RASA'] >= 0.2) &
        (merged_all['Conservation_Score'].isin([1, 2, 3]))
    ].copy()

    # Save filtered data
    filtered_data.to_csv(output_filtered, index=False)
    print(f"Filtering complete: {output_filtered} ({len(filtered_data)} residues found)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 filtered_residues.py [base_filename]")
        sys.exit(1)
        
    filter_residues(sys.argv[1])
    
