#!/usr/bin/env python3

import os
import re
import csv
import sys

# Usage: python3 parse_color.py [input_grades_file]
if len(sys.argv) < 2:
    print("Usage: python3 parse_color.py [input_grades_file]")
    sys.exit(1)

input_file_path = sys.argv[1]
output_file_path = "parsed_conservation_scores.csv"

csv_data = []

try:
    with open(input_file_path, 'r') as f:
        for line in f:
            line = line.strip()
            # Skip empty lines or header/info lines (only process lines starting with a digit)
            if not line or not line[0].isdigit():
                continue
                
            # split handles tabs and multiple spaces automatically
            parts = line.split()
            
            # .grades file structure:
            # parts[0]: POS, parts[1]: SEQ, parts[2]: 3LATOM, parts[3]: SCORE, parts[4]: COLOR
            try:
                atom_info = parts[2]
                # Remove the confidence asterisk (*) from the color value
                color_val = parts[4].replace('*', '')
                
                # Only extract if atom_info is not a gap ('-')
                if atom_info != '-':
                    # Extract numeric residue number from 3LATOM (e.g., 'SER4:A' -> '4')
                    res_num_match = re.search(r'\d+', atom_info)
                    if res_num_match:
                        res_num = res_num_match.group()
                        csv_data.append([res_num, color_val])
            except IndexError:
                continue

    # Save to CSV
    with open(output_file_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        # Write header
        writer.writerow(['Residue Number', 'COLOR'])
        # Write data
        writer.writerows(csv_data)

    print(f"CSV file saved successfully! Path: {output_file_path}")

except FileNotFoundError:
    print(f"Error: The file {input_file_path} was not found.")
except Exception as e:
    print(f"An error occurred: {e}")
    
