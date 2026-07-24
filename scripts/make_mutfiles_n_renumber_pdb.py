#!/usr/bin/env python3
import pandas as pd
import sys
import os

def generate_final_files(pdb_file, chain_id):
    # Fixed base directory
    base_dir = "/home/halin/AutoRislnet_Automation/REAL_AutoRislnet_Automation/autorislnet_uni_auto"
    
    # CSV 파일 경로는 고정
    csv_path = os.path.join(base_dir, "4fer_A_final_filtered.csv")
    
    # [수정된 부분] 4fer_A_renumbered_0001.pdb 등에서 4fer_A 부분을 추출
    # 입력 파일명이 4fer_A_cleared.pdb라면, 4fer_A를 추출하여 사용
    filename_base = os.path.basename(pdb_file).split('_cleared')[0]
    
    # 원하는 파일명 규칙 적용
    output_mutfile = os.path.join(base_dir, f"{filename_base}_saturated_simple.mutfile")
    output_pdb = os.path.join(base_dir, f"{filename_base}_renumbered_0001.pdb")
    
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found at: {csv_path}")
        sys.exit(1)

    aa_dict = {'ALA':'A','CYS':'C','ASP':'D','GLU':'E','PHE':'F','GLY':'G','HIS':'H','ILE':'I','LYS':'K','LEU':'L','MET':'M','ASN':'N','PRO':'P','GLN':'Q','ARG':'R','SER':'S','THR':'T','VAL':'V','TRP':'W','TYR':'Y'}

    # 1. Read PDB and identify residues
    res_info = {}
    with open(pdb_file, 'r') as f:
        for line in f:
            if line.startswith("ATOM") and line[21:22].strip() == chain_id:
                res_num = int(line[22:26].strip())
                res_name = line[17:20].strip()
                res_info[res_num] = aa_dict.get(res_name, 'X')
    
    if not res_info:
        print(f"Error: No residues found for chain {chain_id}")
        return

    min_res = min(res_info.keys())
    offset = min_res - 1

    # 2. Generate Mutfile
    df = pd.read_csv(csv_path)
    candidates = df['Residue'].tolist()
    
    with open(output_mutfile, 'w') as f_mut:
        f_mut.write(f"total {len(candidates)*19}\n")
        for res in candidates:
            if res in res_info:
                orig = res_info[res]
                for target in "ACDEFGHIKLMNPQRSTVWY":
                    if target != orig:
                        f_mut.write(f"1\n{orig} {res-offset} {target}\n")

    # 3. Renumber PDB
    with open(pdb_file, 'r') as f_in, open(output_pdb, 'w') as f_out:
        for line in f_in:
            if line.startswith(("ATOM", "HETATM")) and line[21:22].strip() == chain_id:
                new_num = int(line[22:26].strip()) - offset
                f_out.write(line[:22] + f"{new_num:>4}" + line[26:])
            else:
                f_out.write(line)
    print(f"Success: {output_mutfile} and {output_pdb} created.")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 make_mutfiles_n_renumber_pdb.py <pdb_file_path> <chain_id>")
        sys.exit(1)
    else:
        generate_final_files(sys.argv[1], sys.argv[2])
        
