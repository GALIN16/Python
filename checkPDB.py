#!/usr/bin/env python

import pdblib


print("\n" + "="*140)
print(" "*20 + "🧬 PDB Explorer")
print("="*140)
print(" 🧬 Welcome to PDB Explorer! This program is a Python tool used to download, read, and analyse PDB files from the RCSB database. It allows" +  "\n" + " users to view structure details, extract protein sequences, write FASTA files, modify chain IDs, and plot temperature factors." + "\n" +"  Please select an option below:")
print(" 🧬  1. Load/Download a PDB file")
print(" 🧬  2. Print the PDB header")
print(" 🧬  3. Print the title")
print(" 🧬  4. Print the source details")
print(" 🧬  5. Print the keywords")
print(" 🧬  6. Print the author")
print(" 🧬  7. Print the resolution")
print(" 🧬  8. Print the journal title")
print(" 🧬  9. Print protein residues (Sequence) for a chain")
print(" 🧬  10. Export sequence to FASTA file")
print(" 🧬  11. Extract ATOM/HETATM lines (Print or Save)")
print(" 🧬  12. Alter a chain ID and save to a new file")
print(" 🧬  13. Plot temperature factor (B-factor)")
print(" 🧬  Q. Quit")
print("="*140)


current_pdb_file = None
    #  Continuously ask for user input
while True:
        choice = input("\nEnter your choice (1-13, or Q to quit): ").strip()

        #  The program exits ONLY if the user enters quit, q, or Q
        if choice in ['q', 'Q', 'quit', 'QUIT']:
            print("Thank you for using PDB Explorer ❤️  now exiting...Goodbye!")
            break

        # Prevent running tools without a loaded file
        if choice in ['2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13'] and not current_pdb_file:
            print("Hint: You need to load a PDB file first! Please select Option 1.")
            continue

        try:
            if choice == '1':
                pdb_id = input("Enter a 4-character PDB ID (e.g., 1HIV): ").strip()
                if not pdb_id.isalnum():
                    print("Hint: PDB IDs contain only letters and numbers. Please try again.")
                    continue

                # The pdblib function handles checking locally or in the data folder
                loaded_file = pdblib.download_pdb(pdb_id)
                if loaded_file:
                    current_pdb_file = loaded_file
                else:
                    print("Could not load the specified PDB file. Please try another.")
            # if you choose option 2 you get the header
       	    elif choice == "2":
                print("\nHEADER:")
                print(pdblib.wrap_text(pdblib.get_header(current_pdb_file)))

            # if you choose option 3 you get the title
            elif choice == "3":
                print("\nTITLE:")
                print(pdblib.wrap_text(pdblib.get_title(current_pdb_file)))

           # if you choose option 4 you get the source details
            elif choice == "4":
                print("\nSOURCE:")
                print(pdblib.wrap_text(pdblib.get_source(current_pdb_file)))

           # if you choose option 5 you get the keywords
            elif choice == "5":
                print("\nKEYWORDS:")
                print(pdblib.wrap_text(pdblib.get_keywords(current_pdb_file)))

           # if you choose option 6 you get the author
            elif choice == "6":
                print("\nAUTHOR:")
                print(pdblib.wrap_text(pdblib.get_author(current_pdb_file)))

            # if you choose option 7 you get the resolution
            elif choice == "7":
                print("\nRESOLUTION:")
                print(pdblib.wrap_text(pdblib.get_resolution(current_pdb_file)))

            # if you choose option 8 you get the journal title
            elif choice == "8":
                print("\nJOURNAL TITLE:")
                print(pdblib.wrap_text(pdblib.get_jrnl_title(current_pdb_file)))

            # if you choose option 9 you get the protein residues
            elif choice == '9':
                chain = input("Enter the Chain ID (e.g., A): ").strip()
                if not chain.isalpha():
                    print("Hint: Chain IDs are usually single alphabetic letters. Please try again.")
                    continue

                seq = pdblib.get_sequence(current_pdb_file, chain)
                if seq:
                    print(f"\nChain {chain.upper()} Sequence:")
                    print(pdblib.wrap_text(seq))
                else:
                    print(f"Unavailable: No sequence found for chain {chain.upper()}.")

            # if you choose option 10 you get the FASTA file
            elif choice == '10':
                chain = input("Enter the Chain ID (leave blank for ALL chains): ").strip()
                out_file = input("Enter the output FASTA filename (e.g., out.fasta): ").strip()

                if chain and not chain.isalpha():
                    print("Hint: Chain IDs are alphabetic. Leaving it blank exports all chains.")
                    continue
                if not out_file:
                    print("Hint: You must provide an output filename.")
                    continue

                pdblib.write_fasta(current_pdb_file, chain if chain else None, out_file)
                print(f"Success: FASTA saved to {out_file}")

            # if you choose option 11 you get ATOM/HETATM lines, both if you want
            elif choice == '11':
                chain = input("Enter the Chain ID: ").strip()
                if not chain.isalpha():
                    print("Hint: Chain IDs are alphabetic.")
                    continue

                record = input("Enter Record Type (ATOM, HETATM, or leave blank for both): ").strip()
                action = input("Do you want to (P)rint to screen or (W)rite to file? [P/W]: ").strip().upper()

                if action not in ['P', 'W']:
                    print("Hint: Please type 'P' for Print or 'W' for Write.")
                    continue

                lines = pdblib.filter_atom_lines(current_pdb_file, chain, record if record else None)

                if not lines:
                    print(f"Unavailable: No matching lines found for chain {chain.upper()}.")
                    continue

                if action == 'P':
                    for line in lines:
                        print(line, end="")
                elif action == 'W':
                    out_file = input("Enter the output filename: ").strip()
                    with open(out_file, 'w') as f:
                        f.writelines(lines)
                    print(f"Success: Extracted lines saved to {out_file}")

            # if you choose option 12 you get to alter the chain
            elif choice == '12':
                old_chain = input("Enter the Chain ID you want to alter: ").strip()
                new_chain = input("Enter the new Chain ID: ").strip()
                out_file = input("Enter the output filename for the new PDB: ").strip()

                if not old_chain.isalpha() or not new_chain.isalpha():
                    print("Hint: Both old and new Chain IDs should be alphabetic letters.")
                    continue

                pdblib.alter_chain_id(current_pdb_file, old_chain, new_chain, out_file)
                print(f"Success: Modified PDB saved to {out_file}")

            # if you choose option 13 you get the plotted graph
            elif choice == '13':
                chain = input("Enter the Chain ID: ").strip()
                if not chain.isalpha():
                    print("Hint: Chain IDs are alphabetic.")
                    continue

                dimens_input = input("Enter plot dimensions as width,height (e.g., 10,5): ").strip()
                try:
                    # Convert the string "10,5" into float
                    w, h = map(float, dimens_input.split(','))
                    dimensions = (w, h)
                except ValueError:
                    print("Hint: Please enter dimensions as two numbers separated by a comma.")
                    continue

                out_file = input("Enter the output filename for the plot (e.g., plot.png): ").strip()
                success = pdblib.plot_temperature_factor(current_pdb_file, chain, dimensions, out_file)

                if success:
                    print(f"Success: B-factor plot saved to {out_file}")
                else:
                    print(f"Unavailable: Could not generate plot. Check if chain {chain.upper()} exists.")

            else:
                print("Invalid choice. Please select a number from 1 to 13, or Q to quit.")

        # Catches the errors to prevent the program from crashing with a traceback
        except Exception as e:
            print(f"An unexpected error occurred: {e}. Please check your inputs and try again.")

