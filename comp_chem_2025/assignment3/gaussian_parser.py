"""
Unified Gaussian Log Parser
Linus Edition: One function to rule them all

"If you're doing something twice, you're doing it wrong."
                                        - Linus Torvalds
"""

import glob
import re
from tqdm import tqdm


def parse_gaussian_logs(file_pattern):
    """
    Parse Gaussian log files matching the pattern.
    
    Args:
        file_pattern: glob pattern (e.g., "*react.log" or ["*react.log", "*prod.log"])
    
    Returns:
        Tuple of 5 dictionaries:
        (scf_done, thermal_enthalpies, thermal_free_energies, 
         zero_point_energies, entropies)
        Each is a dict {filename: value}
    """
    # Handle multiple patterns
    if isinstance(file_pattern, str):
        file_paths = glob.glob(file_pattern)
    else:
        file_paths = []
        for pattern in file_pattern:
            file_paths.extend(glob.glob(pattern))
    
    scf_done_values = {}
    thermal_enthalpies = {}
    thermal_free_energies = {}
    zero_point_energies = {}
    entropies = {}
    
    if not file_paths:
        print(f"⚠ No files found matching pattern: {file_pattern}")
        return scf_done_values, thermal_enthalpies, thermal_free_energies, zero_point_energies, entropies
    
    print(f"Found {len(file_paths)} files")
    
    for file_path in file_paths:
        print(f"\nProcessing: {file_path}")
        print("=" * 80)
        
        with open(file_path) as f:
            lines = f.readlines()
        
        # Find "Normal termination"
        normal_term_idx = None
        for i, line in enumerate(lines):
            if "Normal termination" in line:
                normal_term_idx = i
                break
        
        if normal_term_idx is None:
            print(f"  ❌ No 'Normal termination' found in {file_path}")
            continue
        
        # Extract SCF Done
        for i in range(normal_term_idx + 1, len(lines)):
            if "SCF Done" in lines[i]:
                match = re.search(r'E\([^)]+\)\s*=\s*([-\d.]+)', lines[i])
                if match:
                    scf_value = round(float(match.group(1)), 6)
                    scf_done_values[file_path] = scf_value
                    print(f"  SCF Done: {scf_value:.6f}")
                break
        
        # Extract Frequencies
        for i in range(normal_term_idx + 1, len(lines)):
            if "Frequencies" in lines[i]:
                print(f"  {lines[i].strip()}")
                break
        
        # Extract Zero-point correction (in kcal/mol)
        for i in range(normal_term_idx + 1, len(lines)):
            if "Zero-point vibrational energy" in lines[i]:
                # Next line contains the kcal/mol value
                if i + 1 < len(lines):
                    match = re.search(r'([\d.]+)\s+\(Kcal/Mol\)', lines[i + 1])
                    if match:
                        zpe_value = round(float(match.group(1)), 6)
                        zero_point_energies[file_path] = zpe_value
                        print(f"  Zero-point Energy: {zpe_value:.6f} kcal/mol")
                break
        
        # Extract Thermochemical data
        thermo_start = None
        for i in range(normal_term_idx + 1, len(lines)):
            if "Thermal correction to Gibbs Free Energy" in lines[i]:
                thermo_start = i
                break
        
        if thermo_start:
            for i in range(thermo_start, len(lines)):
                line = lines[i]
                
                if "Sum of electronic and thermal Enthalpies=" in line:
                    match = re.search(r'=\s*([-\d.]+)', line)
                    if match:
                        value = round(float(match.group(1)), 6)
                        thermal_enthalpies[file_path] = value
                        print(f"  Thermal Enthalpy: {value:.6f}")
                
                if "Sum of electronic and thermal Free Energies=" in line:
                    match = re.search(r'=\s*([-\d.]+)', line)
                    if match:
                        value = round(float(match.group(1)), 6)
                        thermal_free_energies[file_path] = value
                        print(f"  Thermal Free Energy: {value:.6f}")
                
                # Extract Entropy from Total line (third column)
                if "Total" in line and "E (Thermal)" not in line:
                    parts = line.split()
                    if len(parts) >= 4 and parts[0] == "Total":
                        try:
                            entropy_value = round(float(parts[3]), 6)
                            entropies[file_path] = entropy_value
                            print(f"  Entropy: {entropy_value:.6f} cal/mol-K")
                        except (ValueError, IndexError):
                            pass
                    print(f"  {line.strip()}")
                
                # Stop at "Electronic"
                if "Electronic" in line and "Sum of" not in line:
                    break
        
        print("=" * 80)
    
    return scf_done_values, thermal_enthalpies, thermal_free_energies, zero_point_energies, entropies
