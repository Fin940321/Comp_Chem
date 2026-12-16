import glob
import os
import re


file_paths = glob.glob("*ts.log")

scf_done_values = {}
thermal_enthalpies = {}
thermal_free_energies = {}

def whatever_after_normal_termination(file_path, scf_done_values, thermal_enthalpies, thermal_free_energies):
    with open(file_path) as file:
        lines = file.readlines() #讀取整個文件並將每一行存入lines

    normal_termination_index = 0
    frequencies_index = 0
    scf_done_index = 0
    Thermochemical_corrections_index = 0
    Thermochemical_sum_index = 0
    scf_done_section = []
    Thermochemical_corrections = []
    Thermochemical_corrections_section = False
    Thermochemical_sum = []
    Thermochemical_sum_section = False


    for v, line in enumerate(lines):
        if "Normal termination" in line:
            normal_termination_index = v
            print(v)
            print(line)
            break
    if normal_termination_index == 0:
        return "沒有找到Normal termination"
    
    for w in range(normal_termination_index+1, len(lines)):
        if "SCF Done" in lines[w]:
            scf_done_index = w
            # print(w)
            # print(lines[scf_done_index])
            
            # 提取 SCF Done 的能量數值
            # 典型格式: SCF Done:  E(RHF) =  -151.913103170     A.U. after   12 cycles
            match = re.search(r'E\([^)]+\)\s*=\s*([-\d.]+)', lines[w])
            if match:
                scf_value = float(match.group(1))
                scf_value_rounded = round(scf_value, 6)
                scf_done_values[file_path] = scf_value_rounded
                print(f"SCF Done 能量值 (6位小數): {scf_value_rounded}")
            
            scf_done_section.append(lines[w].strip())
            # print(scf_done_section)
            break
    if scf_done_index == 0:
        print("未找到SCF Done")
        return None

    for x in range(normal_termination_index+1, len(lines)):
        if "Frequencies" in lines[x]:
            frequencies_index = x
            print(x)
            print(lines[frequencies_index])
            break
    if frequencies_index == 0:
        print("未找到Frequencies")
    
    for b in range(normal_termination_index+1, len(lines)):
        if "Zero-point vibrational energy" in lines[b]:
            Thermochemical_corrections_section = True
            Thermochemical_corrections_index = b
            continue
        elif Thermochemical_corrections_section:
            if "Warning -- explicit consideration of   1 degrees of freedom as" in lines[b]:
                Thermochemical_corrections_section = False
                # print(Thermochemical_corrections_index)
                # print(Thermochemical_corrections, '\n')
                break
            else:
                Thermochemical_corrections.append(lines[b].strip())
    
    for b in range(normal_termination_index+1, len(lines)):
        if "Thermal correction to Gibbs Free Energy" in lines[b]:
            Thermochemical_sum_section = True
            Thermochemical_sum_index = b
            continue
        elif Thermochemical_sum_section:
            if "Electronic" in lines[b]:
                Thermochemical_sum_section = False
                # print(Thermochemical_sum_index)
                # print(Thermochemical_sum, '\n')
                break
            else:
                Thermochemical_sum.append(lines[b].strip())
    
    if Thermochemical_corrections:
        for correction in Thermochemical_corrections:
            print('Entropy:', correction)
    else:
        print("未找到 Thermochemical corrections")

    if Thermochemical_sum:
        for sum_line in Thermochemical_sum:
            # 提取 Sum of electronic and thermal Enthalpies 數值
            if "Sum of electronic and thermal Enthalpies=" in sum_line:
                match = re.search(r'=\s*([-\d.]+)', sum_line)
                if match:
                    enthalpy_value = float(match.group(1))
                    enthalpy_rounded = round(enthalpy_value, 6)
                    thermal_enthalpies[file_path] = enthalpy_rounded
                    print(f"Sum of electronic and thermal Enthalpies (6位小數): {enthalpy_rounded}")
            
            # 提取 Sum of electronic and thermal Free Energies 數值
            if "Sum of electronic and thermal Free Energies=" in sum_line:
                match = re.search(r'=\s*([-\d.]+)', sum_line)
                if match:
                    free_energy_value = float(match.group(1))
                    free_energy_rounded = round(free_energy_value, 6)
                    thermal_free_energies[file_path] = free_energy_rounded
                    print(f"Sum of electronic and thermal Free Energies (6位小數): {free_energy_rounded}")
            
            # 如果是標題行，調整格式使其對齊
            if "E (Thermal)" in sum_line and "CV" in sum_line and "S" in sum_line:
                print("                     E (Thermal)             CV                S")
            elif "KCal/Mol" in sum_line and "Cal/Mol-Kelvin" in sum_line:
                print("                     KCal/Mol        Cal/Mol-Kelvin    Cal/Mol-Kelvin")
            else:
                print(sum_line)
    else:
        print("未找到 Thermochemical sum")
    
    return scf_done_values.get(file_path)


def process_ts_files():
    """
    處理所有 ts 檔案的主函數
    
    返回:
        (scf_done_values, thermal_enthalpies, thermal_free_energies)
    """
    # 處理所有找到的 .log 檔案
    if file_paths:
        print(f"找到 {len(file_paths)} 個 ts .log 檔案")
        print("=" * 80)
        for file_path in file_paths:
            print(f"\n處理檔案: {file_path}")
            print("=" * 80)
            whatever_after_normal_termination(file_path)
            print("\n" + "=" * 80)
        
        # 輸出所有儲存的 SCF Done 數值
        print("\n" + "=" * 80)
        print("所有檔案的 SCF Done 能量值總結:")
        print("=" * 80)
        for file_name, scf_value in scf_done_values.items():
            print(f"{file_name}: {scf_value:.6f}")
        print("=" * 80)
        
        # 輸出所有儲存的 Sum of electronic and thermal Enthalpies 數值
        print("\n" + "=" * 80)
        print("所有檔案的 Sum of electronic and thermal Enthalpies 總結:")
        print("=" * 80)
        for file_name, enthalpy_value in thermal_enthalpies.items():
            print(f"{file_name}: {enthalpy_value:.6f}")
        print("=" * 80)
        
        # 輸出所有儲存的 Sum of electronic and thermal Free Energies 數值
        print("\n" + "=" * 80)
        print("所有檔案的 Sum of electronic and thermal Free Energies 總結:")
        print("=" * 80)
        for file_name, free_energy_value in thermal_free_energies.items():
            print(f"{file_name}: {free_energy_value:.6f}")
        print("=" * 80)
    else:
        print("未找到任何 ts .log 檔案")
    
    return scf_done_values, thermal_enthalpies, thermal_free_energies


# 當直接執行此腳本時才運行
if __name__ == "__main__":
    process_ts_files()
            

# 處理所有找到的 .log 檔案
if file_paths:
    print(f"找到 {len(file_paths)} 個 .log 檔案")
    print("=" * 80)
    for file_path in file_paths:
        print(f"\n處理檔案: {file_path}")
        print("=" * 80)
        whatever_after_normal_termination(file_path)
        print("\n" + "=" * 80)
    
    # 輸出所有儲存的 SCF Done 數值
    print("\n" + "=" * 80)
    print("所有檔案的 SCF Done 能量值總結:")
    print("=" * 80)
    for file_name, scf_value in scf_done_values.items():
        print(f"{file_name}: {scf_value:.6f}")
    print("=" * 80)
    
    # 輸出所有儲存的 Sum of electronic and thermal Enthalpies 數值
    print("\n" + "=" * 80)
    print("所有檔案的 Sum of electronic and thermal Enthalpies 總結:")
    print("=" * 80)
    for file_name, enthalpy_value in thermal_enthalpies.items():
        print(f"{file_name}: {enthalpy_value:.6f}")
    print("=" * 80)
    
    # 輸出所有儲存的 Sum of electronic and thermal Free Energies 數值
    print("\n" + "=" * 80)
    print("所有檔案的 Sum of electronic and thermal Free Energies 總結:")
    print("=" * 80)
    for file_name, free_energy_value in thermal_free_energies.items():
        print(f"{file_name}: {free_energy_value:.6f}")
    print("=" * 80)