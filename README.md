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
A ressidue interaction network is constructued from the input protein structure. Each amino acid residue is represented as a node, and residue-residue interactions are represented as edges. 

The following network descriptors are calculated for each residue:
- contact number
- Betweenness centrality
- Closeness centrality 
