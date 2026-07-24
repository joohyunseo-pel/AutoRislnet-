# AutoRislnet
AutoRislnet is an automated computational pipeline for identifying candidate residues and amino acid substitutions associated with improved protein stability. The pipeline integrates residue interaction network analysis, evolutionary conservation, solvent accessibility, and Rosetta-based stability prediction. 

## Overview 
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

## Workflow 
The AutoRislnet consists of four main stages.
## 1. Residue interaction network analysis
A residue interaction network is constructued from the input protein structure. Each amino acid residue is represented as a node, and residue-residue interactions are represented as edges. 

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
- Consurf score between 1 and 3
- Relative accessible surface area greather than 20%
These criteria prioritize relatively variable and solvent-accessible residues while reducing the likelihood of disrupting highly conserved structural or functional regions.

## 4. Mutation generation and stability prediction
For each selected residue, all 19 non-native amino acid substitutions are generated. 
The resulting variants are evaluated using Rosetta monomer ΔΔG calculations. Predicted variants are subsequently ranked according to their calculated stability changes. 
Negative ΔΔG values indictate mutations predicted to stabilize the protein relative to the wild-type structure, wheareas positive values indicate predicted desatbilization. 

## Requirements
- Octave
- NetworkX
- Perl
- Consurf 1.0.5
- 
- DSSP
- Rosetta (relax, ddg_monomer) 

## ConSurf Databse Configuration 
The local ConSurf analysis in Autorislnet uses the UniRef90 sequence database for homologous sequence searches. 

Consurf 1.0.5 does not directly accept UniRef90 as a database option and only recognizes predefined options such as UNIPROT and SWISSPROT. Therefore, the pipeline is executed using: --DB UNIPROT


