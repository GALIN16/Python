# 🧬 PDBExplorer

## Description

PDBExplorer is a Python program used to download, read, and analyse protein structure files (PDB files) from the RCSB Protein Data Bank.  
It allows users to view structure details, extract sequences, write FASTA files, modify chain IDs, and plot temperature factors.

## How to run the script

## Features

- 🧬 View PDB details (HEADER, TITLE, SOURCE, KEYWORDS, AUTHOR, RESOLUTION, JOURNAL).
- 🧬 Extract protein sequences for specific chains.
- 🧬 Write sequences to FASTA format.
- 🧬 Print or save ATOM/HETATM records.
- 🧬 Modify chain IDs and save new PDB files.
- 🧬 Plot temperature factors (B-factors).



## Requirements

- Python 3.11
- requests module
- matplotlib



## Create conda Environment, Install requests module and matplotlib

```bash
conda create -n py311 python=3.11
conda activate py311
conda install -c conda-forge requests
conda install -c conda-forge matplotlib
