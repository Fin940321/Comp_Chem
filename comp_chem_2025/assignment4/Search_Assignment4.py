import glob
import os
import re

#### 自動讀取當前目錄下所有 .log 檔案
file_paths = glob.glob("*.log")

### 手動指定多個 .log 檔案
#file_paths = ["hf_react.log", "hf_ts.log", "hf_prod.log"]
#file_paths = ["b3lyp_react.log", "b3lyp_ts.log", "b3lyp_prod.log"]

# 儲存所有檔案的 SCF Done 數值
scf_done_values = {}
# 儲存所有檔案的 Sum of electronic and thermal Enthalpies 數值
thermal_enthalpies = {}
# 儲存所有檔案的 Sum of electronic and thermal Free Energies 數值
thermal_free_energies = {}

def whatever_after_normal_termination(file_path):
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

    # 先檢查是否有 Error termination
    error_termination = False
    for line in lines:
        if "Error termination" in line:
            error_termination = True
            print("⚠️  此檔案計算失敗 (Error termination)")
            return None

    # 找到最後一個 Normal termination
    # 重要:不要用 break,因為 Gaussian 可能有多次優化
    # 每次優化都有 Normal termination,我們要最後一個!
    for v, line in enumerate(lines):
        if "Normal termination" in line:
            normal_termination_index = v
            # 不要 break,繼續找最後一個
    
    if normal_termination_index == 0:
        print("❌ 沒有找到 Normal termination")
        return None
    
    print(f"✓ 找到最後一個 Normal termination 在第 {normal_termination_index} 行")
    
    # 從最後一個 Normal termination 往前搜尋數據
    for w in range(normal_termination_index-1, -1, -1):
        if "SCF Done" in lines[w]:
            scf_done_index = w
            #print(w)
            #print(lines[scf_done_index])
            
            # 提取 SCF Done 的能量數值
            # 典型格式: SCF Done:  E(RHF) =  -151.913103170     A.U. after   12 cycles
            match = re.search(r'E\([^)]+\)\s*=\s*([-\d.]+)', lines[w])
            if match:
                scf_value = float(match.group(1))
                scf_value_rounded = round(scf_value, 6)
                scf_done_values[file_path] = scf_value_rounded
                print(f"SCF Done 能量值 (6位小數): {scf_value_rounded}")
            
            scf_done_section.append(lines[w].strip())
            #print(scf_done_section)
            break
    if scf_done_index == 0:
        print("⚠️  未找到 SCF Done")
        return None

    # 從最後一個 Normal termination 往前搜尋 Frequencies
    frequencies_list = []
    for x in range(normal_termination_index-1, -1, -1):
        if "Frequencies --" in lines[x]:
            frequencies_index = x
            # 提取該行的所有頻率數值
            freq_line = lines[x].split("--")[1].strip()
            frequencies_list.insert(0, freq_line)
    
    if frequencies_list:
        print(f"✓ 找到 Frequencies:")
        for freq in frequencies_list:
            print(f"  {freq}")
    else:
        print("ℹ️  未找到 Frequencies (可能不是頻率計算)")
    
    # 從最後一個 Normal termination 往前搜尋 Thermochemical corrections
    for b in range(normal_termination_index-1, -1, -1):
        if "Warning -- explicit consideration of   1 degrees of freedom as" in lines[b]:
            Thermochemical_corrections_section = False
            break
        elif "Zero-point vibrational energy" in lines[b]:
            Thermochemical_corrections_section = True
            Thermochemical_corrections_index = b
            break
        elif Thermochemical_corrections_section:
            Thermochemical_corrections.insert(0, lines[b].strip())
    
    # 從最後一個 Normal termination 往前搜尋 Thermochemical sum
    for b in range(normal_termination_index-1, -1, -1):
        if "Electronic" in lines[b]:
            Thermochemical_sum_section = False
            break
        elif "Thermal correction to Gibbs Free Energy" in lines[b]:
            Thermochemical_sum_section = True
            Thermochemical_sum_index = b
            Thermochemical_sum.insert(0, lines[b].strip())
            continue
        elif Thermochemical_sum_section:
            Thermochemical_sum.insert(0, lines[b].strip())
    
    # if Thermochemical_corrections:
    #     for correction in Thermochemical_corrections:
    #         print('Entropy:', correction)
    # else:        print("未找到 Thermochemical corrections")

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
            

# 處理所有找到的 .log 檔案
if file_paths:
    print(f"\n找到 {len(file_paths)} 個 .log 檔案")
    print("=" * 80)
    
    successful_files = []
    failed_files = []
    
    for file_path in file_paths:
        print(f"\n📄 處理檔案: {file_path}")
        print("=" * 80)
        result = whatever_after_normal_termination(file_path)
        if result is None:
            failed_files.append(file_path)
        else:
            successful_files.append(file_path)
        print("\n" + "=" * 80)
    
    # 總結報告
    print("\n" + "=" * 80)
    print("📊 處理結果總結")
    print("=" * 80)
    print(f"✓ 成功: {len(successful_files)} 個檔案")
    print(f"✗ 失敗: {len(failed_files)} 個檔案")
    
    if failed_files:
        print("\n失敗的檔案列表:")
        for f in failed_files:
            print(f"  - {f}")
    
else:
    print("未找到任何 .log 檔案")