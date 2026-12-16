"""
Assignment 3 - Gaussian Log Files Analysis
Main Controller - Linus Edition

"One clean solution beats three messy ones."
                            - Linus Torvalds
"""

import Analysis.New_Analysis.Others.Codes.comp_chem.assignment3.gaussian_parser as gp
import Analysis.New_Analysis.Others.Codes.comp_chem.assignment3.calculate_assig3 as calc


def main():
    print("=" * 80)
    print("  Gaussian Log Files Analysis - Assignment 3")
    print("=" * 80)
    print()
    
    # Parse all log files at once
    print("STEP 1: Parsing all Gaussian log files")
    print("=" * 80)
    
    scf, enthalpy, free_energy, zpe, entropy = gp.parse_gaussian_logs(
        ["*react.log", "*ts.log", "*prod.log"]
    )
    
    print(f"\nTotal files processed: {len(scf)}")
    print(f"  SCF Done values: {len(scf)}")
    print(f"  Enthalpies: {len(enthalpy)}")
    print(f"  Free Energies: {len(free_energy)}")
    print(f"  Zero-point Energies: {len(zpe)}")
    print(f"  Entropies: {len(entropy)}")
    
    if len(scf) == 0:
        print("\n❌ Error: No data found!")
        return
    
    # Calculate reaction energies
    print("\n" + "=" * 80)
    print("STEP 2: Calculating Reaction Energies and Activation Barriers")
    print("=" * 80)
    
    results = calc.calculate_all_reaction_energies(scf, enthalpy, free_energy)
    
    # Print results
    print("\n" + "=" * 80)
    print("FINAL RESULTS")
    print("=" * 80)
    calc.print_all_results(results)
    
    print("\n" + "=" * 80)
    print("✓ Analysis Complete")
    print("=" * 80)


if __name__ == "__main__":
    main()
