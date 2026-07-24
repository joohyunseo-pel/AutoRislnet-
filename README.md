# AutoRislnet
AutoRislnet is an automated computational pipeline for identifying candidate residues and amino acid substitutions associated with improved protein stability. The pipeline integrates residue interaction network analysis, evolutionary conservation, solvent accessibility, and Rosetta-based stability prediction. 

---
# Table of Contents

- [Overview](#overview)
- [Workflow](#workflow)
  - [1. Residue Interaction Network Analysis](#1-residue-interaction-network-analysis)
  - [2. Primary Candidate-Residue Filtering](#2-primary-candidate-residue-filtering)
  - [3. Secondary Filtering](#3-secondary-filtering)
  - [4. Mutation Generation and Stability Prediction](#4-mutation-generation-and-stability-prediction)
- [Software Requirements](#software-requirements)
- [Usage](#usage)
- [Main Output Files](#main-output-files)
-  [ConSurf Database Configuration](#consurf-database-configuration)
- [Residue Numbering](#residue-numbering)
- [Rosetta Reproducibility](#rosetta-reproducibility)

  ---
# Overview 
Protein thermostability engineering often requires screening a large number of possible mutation sites and amino acid substitutions. Autorislnet was developed to reduce this search space by systematically identifying structurally relevant and experimentally tractable candidate residues. 

The pipeline performs the following major steps: 
1. Prepares and validates an input protein structure.
2. Constructs a residue interaction network.
3. Calculates residue-level network metrics.
4. Selects candidate residues using network-based criteria.
5. Applies evolutionary conservation and solvent-accessibility filters.
6. Generates all non-native amino acid substitutions at the selected positions.
7. Prepares Rosetta monomer ΔΔG calculations.
8. Collects and ranks predicted stability changes.

---
# Workflow 
The AutoRislnet consists of four main stages.
<img width="1426" height="605" alt="image" src="https://github.com/user-attachments/assets/3ecf4928-1a14-431c-82f4-01b0b0302c39" />

## 1. Residue interaction network analysis
A residue interaction network is constructed from the input protein structure. Each amino acid residue is represented as a node, and residue-residue interactions are represented as edges. 

The following network descriptors are calculated for each residue:
- contact number
- Betweenness centrality
- Closeness centrality

## 2. Primary candidate-residue filtering
Candidate residues are initially selected using the following criteria: 
- Contact number ≤ 4
- Standardized betweenness centrality < 0
- Standardized closeness centrality > 0
The centrality thresholds refer to standardized values calculated across residues in the analyzed protein structure.

## 3. Secondary filtering 
The initially selected residues are further filtered using evolutionary and structural information:
- ConSurf score between 1 and 3
- Relative accessible surface area greater than 20%
These criteria prioritize relatively variable and solvent-accessible residues while reducing the likelihood of disrupting highly conserved structural or functional regions.

## 4. Mutation generation and stability prediction
For each selected residue, all 19 non-native amino acid substitutions are generated. 
The resulting variants are evaluated using Rosetta monomer ΔΔG calculations. Predicted variants are subsequently ranked according to their calculated stability changes. 
Negative ΔΔG values indicate mutations predicted to stabilize the protein relative to the wild-type structure, whereas positive values indicate predicted destabilization. 

---
# Software Requirements
- Octave
- NetworkX
- Perl
- Consurf 1.0.5
- DSSP
- Rosetta
  - `relax.linuxgccrelease`
  - `ddg_monomer_linuxgccrelease`


---
# Usage
Run the complete Autorislnet pipeline using:

```bash
chmod +x scripts/autorislnet_full_run.sh
nohup ./scripts/autorislnet_full_run.sh <pdb_file> <chain_id> > run.log 2>&1 &
```

Example:

```nohup ./scripts/autorislnet_full_run.sh 4fer.pdb A > run.log 2>&1 &```

The pipeline requires: 
- `<pdb_file>`: input protein structure in PDB format
- `<chain_id>`: target protein chain

---
# Main Output Files

The pipeline generates the following major output files:


- `*_cleared.pdb`: preprocessed chain-specific structure
- `Adj`: residue adjacency matrix
- `cn.txt`: residue contact numbers
- `centrality.csv`: BC, CC, ZBC, and ZCC values
- `parsed_conservation_scores.csv`: parsed ConSurf conservation scores
- `*_rasa.csv`: residue-level relative accessible surface area
- `*_all_merged.csv`: merged residue-level descriptors
- `*_final_filtered.csv`: residues satisfying all filtering criteria
- `*_renumbered_0001.pdb`: renumbered relaxed structure
- `*_saturated_simple.mutfile`: Rosetta mutation file
- `ddg_predictions.out`: Rosetta `ddg_monomer` output
- `ddg_predictions_final_real_numbers.csv`: ranked predictions with restored residue numbering


---
# ConSurf Database Configuration 
The automated AutoRiSLnet pipeline is intended to perform local ConSurf analysis using the UniRef90 sequence database.

The ConSurf web server analysis used Swiss-Prot. However, compared with the Swiss-Prot-based analysis, a UniRef90-based analysis produced fewer residues marked with an asterisk (`*`) in the `COLOR` field of the `consurf.grades` output. An asterisk indicates that the conservation assignment for the corresponding residue is considered low confidence.

ConSurf 1.0.5 does not directly accept `UniRef90` as a database option and only recognizes predefined labels such as `UNIPROT` and `SWISSPROT`. Therefore, users should run ConSurf with:

`--DB UNIPROT`

and configure the local ConSurf installation so that the BLAST database path associated with the `UNIPROT` option points to a locally installed UniRef90 database.

Under this configuration, `UNIPROT` is only the database label recognized by ConSurf, whereas UniRef90 is the sequence database actually searched.

Users must establish this mapping before running the pipeline. If the `UNIPROT` option remains mapped to another database, such as Swiss-Prot, the retrieved homologs, conservation grades, and number of low-confidence assignments may differ.


---
# Residue Numbering

Protein structures may use different starting residue numbers depending on
their original PDB numbering. 
For Rosetta `ddg_monomer` analysis, the input PDB structure is renumbered so
that the first residue starts at 1. The residue numbers in the `*_saturated_simple.mutfile` are
adjusted accordingly to match the renumbered PDB structure.

For example, if the original PDB chain starts at residue 4, original residue
26 is renumbered as residue 23. A mutation such as `Y26A` is therefore written
as `Y23A` in the Rosetta mutfile, allowing Rosetta to apply the mutation to the
intended residue in the renumbered structure.

After the ΔΔG calculation, the original PDB residue numbering is restored in
the `ddg_predictions_final_real_numbers.csv`.

---
# Rosetta Reproducibility

Rosetta FastRelax and `ddg_monomer` involve stochastic structural sampling. Therefore, independent runs may produce different numerical ΔΔG values or mutation rankings, even when the same input structure and mutfile are used. AutoRiSLnet should be regarded as a candidate-prioritization pipeline rather than a deterministic predictor of experimental thermostability. Predicted variants should be validated experimentally.




