import numpy as np

def group_files_by_method(file_names):
    """
    根據檔案名中的方法（如 hf, b3lyp）將檔案分組
    
    參數:
        file_names: 檔案名列表
    
    返回:
        字典 {方法名: [檔案列表]}
    """
    groups = {}
    for file_name in file_names:
        # 提取方法名（檔案名中第一個 _ 之前的部分）
        method = file_name.split('_')[0].lower()
        if method not in groups:
            groups[method] = []
        groups[method].append(file_name)
    return groups


def calculate_reaction_energies_for_group(scf_done_dict, thermal_enthalpies_dict, thermal_free_energies_dict, file_group):
    """
    計算單組檔案的反應能量和活化能障
    
    參數:
        scf_done_dict: SCF Done 能量值字典 {檔案名: 能量值}
        thermal_enthalpies_dict: Sum of electronic and thermal Enthalpies 字典
        thermal_free_energies_dict: Sum of electronic and thermal Free Energies 字典
        file_group: 要計算的檔案列表
    
    返回:
        結果字典包含所有計算值
    """
    
    # 自動識別反應物、過渡態、產物
    react_file = [f for f in file_group if 'react' in f][0] if any('react' in f for f in file_group) else None
    ts_file = [f for f in file_group if 'ts' in f][0] if any('ts' in f for f in file_group) else None
    prod_file = [f for f in file_group if 'prod' in f][0] if any('prod' in f for f in file_group) else None
    
    if not all([react_file, ts_file, prod_file]):
        print(f"警告：無法識別完整的反應物(react)、過渡態(ts)、產物(prod)檔案於: {file_group}")
        return None
    
    # 提取數值
    prod_SCF = scf_done_dict[prod_file]
    ts_SCF = scf_done_dict[ts_file]
    react_enthalpy = thermal_enthalpies_dict[react_file]
    react_free_energy = thermal_free_energies_dict[react_file]
    
    # 計算反應能量（焓）
    reaction_energy_enthalpy = (prod_SCF - react_enthalpy) * 627.5095
    
    # 計算活化能障（焓）
    barrier_enthalpy = (ts_SCF - react_enthalpy) * 627.5095
    
    # 計算反應能量（自由能）
    reaction_energy_free_energy = (prod_SCF - react_free_energy) * 627.5095
    
    # 計算活化能障（自由能）
    barrier_free_energy = (ts_SCF - react_free_energy) * 627.5095
    
    # 儲存結果
    results = {
        'reaction_energy_enthalpy': round(reaction_energy_enthalpy, 1),
        'barrier_enthalpy': round(barrier_enthalpy, 1),
        'reaction_energy_free_energy': round(reaction_energy_free_energy, 1),
        'barrier_free_energy': round(barrier_free_energy, 1),
        'react_file': react_file,
        'ts_file': ts_file,
        'prod_file': prod_file
    }
    
    return results


def calculate_all_reaction_energies(scf_done_dict, thermal_enthalpies_dict, thermal_free_energies_dict):
    """
    計算所有方法的反應能量和活化能障
    
    參數:
        scf_done_dict: SCF Done 能量值字典 {檔案名: 能量值}
        thermal_enthalpies_dict: Sum of electronic and thermal Enthalpies 字典
        thermal_free_energies_dict: Sum of electronic and thermal Free Energies 字典
    
    返回:
        字典 {方法名: 結果字典}
    """
    # 將檔案按方法分組
    file_groups = group_files_by_method(list(scf_done_dict.keys()))
    
    all_results = {}
    for method, files in file_groups.items():
        results = calculate_reaction_energies_for_group(
            scf_done_dict, thermal_enthalpies_dict, thermal_free_energies_dict, files
        )
        if results:
            all_results[method] = results
    
    return all_results


def print_results(method, results):
    """
    格式化輸出單組計算結果
    
    參數:
        method: 方法名稱
        results: calculate_reaction_energies_for_group 返回的結果字典
    """
    if results is None:
        print("無法計算結果")
        return
    
    print("\n" + "=" * 80)
    print(f"反應能量與活化能障計算結果 - {method.upper()} 方法")
    print("=" * 80)
    print(f"反應物: {results['react_file']}")
    print(f"過渡態: {results['ts_file']}")
    print(f"產物:   {results['prod_file']}")
    print("-" * 80)
    print(f"反應能量 (焓):     {results['reaction_energy_enthalpy']:>8.1f} kcal/mol")
    print(f"活化能障 (焓):     {results['barrier_enthalpy']:>8.1f} kcal/mol")
    print("-" * 80)
    print(f"反應能量 (自由能): {results['reaction_energy_free_energy']:>8.1f} kcal/mol")
    print(f"活化能障 (自由能): {results['barrier_free_energy']:>8.1f} kcal/mol")
    print("=" * 80)


def print_all_results(all_results):
    """
    格式化輸出所有方法的計算結果
    
    參數:
        all_results: calculate_all_reaction_energies 返回的結果字典
    """
    if not all_results:
        print("無法計算結果")
        return
    
    for method, results in all_results.items():
        print_results(method, results)


# 如果直接執行此檔案（不是被導入），則執行以下程式碼
if __name__ == "__main__":
    # 原始的測試數據
    prod_SCF_energy = np.array([-152.034553, -153.796260])
    ts_SCF_energy = np.array([-151.913103, -153.714173])
    react_Total_enthalpies = np.array([-151.971092, -153.736587])
    react_Total_free_energies = np.array([-152.018251, -153.797178])
    
    Reaction_energy_enthalpy = (prod_SCF_energy - react_Total_enthalpies) * 627.5095
    Barrier_enthalpy = (ts_SCF_energy - react_Total_enthalpies) * 627.5095
    print("Reaction energy (enthalpy) in kcal/mol:", np.round(Reaction_energy_enthalpy, 1))
    print("Barrier height (enthalpy) in kcal/mol:", np.round(Barrier_enthalpy, 1))
    
    Reaction_energy_free_energy = (prod_SCF_energy - react_Total_free_energies) * 627.5095
    Barrier_free_energy = (ts_SCF_energy - react_Total_free_energies) * 627.5095
    print("Reaction energy (free energy) in kcal/mol:", np.round(Reaction_energy_free_energy, 1))
    print("Barrier height (free energy) in kcal/mol:", np.round(Barrier_free_energy, 1))