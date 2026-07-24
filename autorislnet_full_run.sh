#!/bin/bash

# --- 1. Configuration ---
BASE_DIR="/home/halin/AutoRislnet_Automation/REAL_AutoRislnet_Automation/autorislnet_uni_auto"
ROSETTA_BIN="/opt/rosetta.source.release-371/main/source/bin"
ROSETTA_DB="/opt/rosetta.source.release-371/main/database"

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <pdb_file> <chain_id>"
    exit 1
fi

INPUT_PDB=$1
CHAIN_ID=$2
PDB_ID=$(basename "$INPUT_PDB" .pdb)
BASE_NAME="${PDB_ID}_${CHAIN_ID}"

cd "$BASE_DIR" || { echo "Directory $BASE_DIR not found"; exit 1; }

# Standardized file names
CLEARED_PDB="${BASE_NAME}_cleared.pdb"
FINAL_PDB="${BASE_NAME}_renumbered_0001.pdb"
MUTFILE="${BASE_NAME}_saturated_simple.mutfile"
OUT_FILE="ddg_predictions.out"

echo "--- Starting pipeline for $BASE_NAME ---"

# --- [STEP 1] Preprocessing ---
python3 ./scripts/prepare_structure.py -structure="$INPUT_PDB" -chain="$CHAIN_ID"
echo "2" > contfile
echo "$CLEARED_PDB" > list2
perl ./scripts/eqedge_psg.pl processing "$CLEARED_PDB"

# --- [STEP 0: Extract Start Residue Number from Cleared PDB] ---
# We extract this AFTER Step 1, as the cleared file is the authoritative source
START_RES=$(grep "ATOM" "$CLEARED_PDB" | awk -v chain="$CHAIN_ID" '$5 == chain {print $6; exit}')

if [ -z "$START_RES" ]; then
    echo "Error: Could not extract start residue number from $CLEARED_PDB"
    exit 1
fi
echo "--- Starting residue number detected: $START_RES ---"

if [ ! -f "resid_list.txt" ]; then
    grep "CA" "$CLEARED_PDB" | awk '{print $6}' > resid_list.txt
fi

# --- [STEP 2] Network Metrics ---
echo "--- Calculating network metrics ---"
octave --no-gui --quiet --eval "addpath('./scripts'); contact_num('Adj');"
python3 ./scripts/sparse.py "Adj"
python3 ./scripts/calculate_bc_cc.py "Adj_sparse"

# --- [STEP 3] Consurf ---
echo "--- Running Consurf ---"
mkdir -p ./consurf_outputs
perl /opt/consurf-1.0.5/consurf --PDB "$INPUT_PDB" --CHAIN "$CHAIN_ID" --Out_Dir ./consurf_outputs --DB UNIPROT --m --debug > consurf_run.log 2>&1
python3 ./scripts/parse_color.py "./consurf_outputs/${BASE_NAME}_consurf.grades"

# --- [STEP 4] RASA ---
echo "--- Calculating RASA (DSSP) ---"
source $(conda info --base)/etc/profile.d/conda.sh
conda activate dssp300
mkdssp -i "$CLEARED_PDB" -o "${BASE_NAME}_cleared.dssp"
python3 ./scripts/compute_rasa.py "${BASE_NAME}_cleared.dssp" "${BASE_NAME}_rasa.csv"
conda deactivate

# --- [STEP 5] Filtering ---
echo "--- Filtering residues ---"
python3 ./scripts/filtered_residues.py "$BASE_NAME"

# --- [STEP 6] Rosetta Relax ---
echo "--- Running Rosetta Relax ---"
$ROSETTA_BIN/relax.linuxgccrelease -database $ROSETTA_DB -s "$CLEARED_PDB" -relax:fast -nstruct 1

# --- [STEP 7] Mutfile & Renumbering ---
echo "--- Generating Mutfiles and Renumbering ---"
python3 ./scripts/make_mutfiles_n_renumber_pdb.py "$CLEARED_PDB" "$CHAIN_ID"

# --- [STEP 8] Rosetta ddg_monomer ---
echo "--- Running Rosetta ddg_monomer ---"
$ROSETTA_BIN/ddg_monomer.linuxgccrelease \
    -database $ROSETTA_DB \
    -s "$FINAL_PDB" \
    -ddg:mut_file "$MUTFILE" \
    -ddg:iterations 50 \
    -ddg:min \
    -ddg:mean \
    -out:file:scorefile "$OUT_FILE"

# --- [STEP 9] Sort ddG Results ---
echo "--- Sorting ddG Results ---"
if [ -f "$OUT_FILE" ]; then
    python3 ./scripts/sort_ddg.py "$OUT_FILE" "$START_RES"
else
    echo "Error: $OUT_FILE not found. ddG_monomer failed."
    exit 1
fi

echo "--- Pipeline finished successfully! ---"

