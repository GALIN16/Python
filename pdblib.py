#!/usr/bin/env python

import os
import requests
import textwrap
import matplotlib.pyplot as plt

# Ensure the data directory exists if not, it will be created
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def download_pdb(pdb_id):
    """
    Downloads a PDB file from RCSB if it doesn't already exist locally.
    Returns the file path.
    """
    pdb_id = pdb_id.upper()
    file_path = os.path.join(DATA_DIR, f"{pdb_id}.pdb")

    if os.path.exists(file_path):
        print(f"File {pdb_id}.pdb is available locally.")
        return file_path
    print(f"File {pdb_id}.pdb not found locally. Downloading from RCSB...")
    url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
    try:
        response = requests.get(url)
        #must not crash if other errors like network issues occur
        response.raise_for_status()

        with open(file_path, "w") as f:
            f.write(response.text)
        print("Download complete.")
        return file_path

    except requests.exceptions.RequestException as e:
        print(f"Unavailable: Could not download {pdb_id}. Error: {e}")
        return None

#wraps to 80 characters
def wrap_text(text, width=80):
    """
    Wraps text to the characters specified.
    """
    if not text:
        return "Unavailable"
    return textwrap.fill(text, width=width)

#gets the header
def get_header(file_path):
    """
    Gets the header of the PDB file.
    """
    if not file_path or not os.path.exists(file_path):
        return "Unavailable"

    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("HEADER"):
                return line[10:].strip()

    return "Unavailable"

#gets the title
def get_title(file_path):
    """
    Gets the title of the PDB file.
    """
    if not file_path or not os.path.exists(file_path):
        return "Unavailable"

    title = ""

    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("TITLE"):
                title += line[10:].strip() + " "

    if not title:
        return "Unavailable"

    return title.strip()

#get the source details
def get_source(file_path):
    """
    Gets the source details of the PDB file.
    """
    if not file_path or not os.path.exists(file_path):
        return "Unavailable"

    source = ""

    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("SOURCE"):
                source += line[10:].strip() + " "

    if not source:
        return "Unavailable"

    return source.strip()

#get the keywords
def get_keywords(file_path):
    """
    Gets the keywords of the PDB file.
    """
    if not file_path or not os.path.exists(file_path):
        return "Unavailable"

    keywords = ""

    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("KEYWDS"):
                keywords += line[10:].strip() + " "

    if not keywords:
        return "Unavailable"

    return keywords.strip()

#gets the author
def get_author(file_path):
    """
    Gets the author of the PDB file.
    """
    if not file_path or not os.path.exists(file_path):
        return "Unavailable"

    author = ""

    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("AUTHOR"):
                author += line[10:].strip() + " "

    if not author:
        return "Unavailable"

    return author.strip()

#get resolution
def get_resolution(file_path):
    """
    Gets the resolution of the PDB file.
    """
    if not file_path or not os.path.exists(file_path):
        return "Unavailable"

    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("REMARK   2 RESOLUTION."):
                return line[23:].strip()

    return "Unavailable"

#gets the journal title
def get_jrnl_title(file_path):
    """
    Gets the journal title of the PDB file.
    """
    if not file_path or not os.path.exists(file_path):
        return "Unavailable"

    journal = ""

    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("JRNL") and "TITL" in line:
                journal += line[19:].strip() + " "

    if not journal:
        return "Unavailable"

    return journal.strip()

# Standard mapping of 3-letter amino acid codes to 1-letter codes
AA_MAP = {
    'ALA': 'A', 'ARG': 'R', 'ASN': 'N', 'ASP': 'D', 'CYS': 'C',
    'GLN': 'Q', 'GLU': 'E', 'GLY': 'G', 'HIS': 'H', 'ILE': 'I',
    'LEU': 'L', 'LYS': 'K', 'MET': 'M', 'PHE': 'F', 'PRO': 'P',
    'SER': 'S', 'THR': 'T', 'TRP': 'W', 'TYR': 'Y', 'VAL': 'V'
}

#To be able to print single-letter protein residues
def get_sequence(file_path, chain_id):
    """
    Extracts the protein sequence from SEQRES records and will
    return the sequence as a single continuous string.
    """
    sequence = ""
    chain_id = chain_id.upper() # to reduce error, make sure it is always capitalized

    with open(file_path, 'r') as file:
        for line in file:
            if line.startswith("SEQRES"):
                # Chain ID is at index 11
                current_chain = line[11].strip()
                if current_chain == chain_id or chain_id == "ALL":
                    # Residues start at index 19, separated by spaces
                    residues = line[19:70].split()
                    for res in residues:
                        sequence += AA_MAP.get(res, "X") # 'X' if it is unknown
    return sequence

#creates the fasta file
def write_fasta(file_path, target_chain, output_filename):
    """
    Writes a FASTA formatted file. If target_chain is None or empty, 
    it writes all chains found in the PDB file.
    """
    #Get the PDB header
    header_info = get_header(file_path)
    #Get the name of the PDB file removing .pdb
    pdb_name = os.path.basename(file_path).replace('.pdb', '')
    #Store the header here to add to the FASTA file header
    pdb_title = header_info
    #Create an empty list for the chains to be stored in
    chains_to_process = []

    # check what chains exist if no specific chain is given
    if not target_chain: #if chain id is  not given
        with open(file_path, 'r') as file:
            for line in file:
                if line.startswith("SEQRES"):
                    c_id = line[11].strip()
                    if c_id not in chains_to_process:
                        chains_to_process.append(c_id)
    else: #if chain is specified
        chains_to_process = [target_chain.upper()]

    with open(output_filename, 'w') as out_file:
        for chain in chains_to_process:
            seq = get_sequence(file_path, chain)
            if seq:
                out_file.write(f">{pdb_name}_{chain} | {pdb_title}\n")
                out_file.write(wrap_text(seq, 80) + "\n")

#filters through, if you want ATOM, HETATM or both
def filter_atom_lines(file_path, chain_id, record_type=None):
    """
    Returns a list of ATOM/HETATM lines filtered by chain_id and optionally record_type.
    """
    chain_id = chain_id.upper()
    filtered_lines = []

    with open(file_path, 'r') as file:
        for line in file:
            is_atom = line.startswith("ATOM")
            is_hetatm = line.startswith("HETATM")

            if is_atom or is_hetatm:
                current_chain = line[21].strip()
                current_type = line[0:6].strip()

                # Check conditions,if no record type is specified, all atom types are included, otherwise only the specified type is selected.
                chain_match = (current_chain == chain_id)
                type_match = True if not record_type else (current_type == record_type.upper())
                # Add to  list
                if chain_match and type_match:
                    filtered_lines.append(line)

    return filtered_lines

#alters to the chain you want
def alter_chain_id(file_path, old_chain, new_chain, output_filename):
    """
    Reads a PDB, replaces old_chain with new_chain in all coordinate records,
    and saves it to a new file.
    """
    old_chain = old_chain.upper()
    new_chain = new_chain.upper()

    with open(file_path, 'r') as infile, open(F"{output_filename}.txt", 'w') as outfile:
        for line in infile:
            # Modify chain ID at index 21 for coordinate records
            if line.startswith(("ATOM  ", "HETATM", "TER   ", "SEQRES")):
                if line[21] == old_chain:
                    line = line[:21] + new_chain + line[22:]
            outfile.write(line)

#plot your graph using matplotlib
def plot_temperature_factor(file_path, chain_id, dimensions, output_filename):
    """
    Generates a line plot of Alpha Carbon (CA) B-factors using matplotlib
    and saves it to an image file (e.g., .png).
    """
    chain_id = chain_id.upper()
    res_nums = []
    b_factors = []

    with open(file_path, 'r') as file:
        for line in file:
            if line.startswith("ATOM  ") and line[21] == chain_id:
                # Filter for Alpha Carbons to represent the backbone
                atom_name = line[12:16].strip()
                if atom_name == "CA":
                    res_nums.append(line[22:26].strip())
                    # B-factor is in columns 61-66
                    b_factors.append(float(line[60:66].strip()))

    if not b_factors:
        return False

    # plotting using matplotlib
    try:
        # dimensions to plot like (10, 5)
        plt.figure(figsize=dimensions)
        plt.plot(range(len(res_nums)), b_factors, color='blue', linewidth=1.5)
        plt.title(f"B-factor Plot for Chain {chain_id} (Alpha Carbons)")
        plt.xlabel("Residue Index")
        plt.ylabel("Temperature Factor (B-factor)")
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        plt.savefig(output_filename)
        show = plt.show()
        return show
    except Exception as e:
        print(f"Error generating plot: {e}")
        return False
