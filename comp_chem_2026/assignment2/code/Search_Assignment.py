import os

# 1. 以程式位置定位 assignment2 資料夾，讀取指定分子的 log 檔。
folder_name = "ClCHO"
target_names = [folder_name, f"b3lyp_{folder_name}"]
file_type = "log"

path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
target_folder = os.path.join(path, folder_name)
output_folder = os.path.join(path, "Results", f"{folder_name}_results")

os.makedirs(output_folder, exist_ok=True)

for target_name in target_names:
    file_path = os.path.join(target_folder, f"{target_name}.{file_type}")

    with open(file_path) as file:
        lines = file.readlines()
    print(f"讀取檔案：{file_path}")

    # 2. 準備儲存擷取到的數值，None 表示未找到。
    frequencies = []
    zero_point = None
    enthalpy = None
    gibbs = None
    termination_count = 0
    correction_count = 0

    # 3. 只讀取第一個與最後一個 Normal termination 之間的計算。
    for line in lines:
        if "Normal termination" in line:
            termination_count += 1
            if termination_count == 2:
                break
            continue

        if termination_count == 0:
            continue

        text = line.strip()
        if text.startswith("SCF Done:"):
            print(text)

        if text.startswith("Frequencies --"):
            print(text)
            numbers = text.split("--")[1].split()
            for number in numbers:
                frequencies.append(float(number))

        if text.startswith("Zero-point correction="):
            print(text)
            zero_point = float(text.split("=")[1].split()[0])
            correction_count += 1

        if text.startswith("Thermal correction to Enthalpy="):
            print(text)
            enthalpy = float(text.split("=")[1].split()[0])
            correction_count += 1

        if text.startswith("Thermal correction to Gibbs Free Energy="):
            print(text)
            gibbs = float(text.split("=")[1].split()[0])
            correction_count += 1

    # 4. 確認計算完成、數值完整，才開始下一步
    if termination_count != 2:
        raise ValueError("未找到兩次 Normal termination，請確認計算已完成。")
    if len(frequencies) != 6:
        raise ValueError("應有六個頻率，請檢查 log 檔。")
    if zero_point is None or enthalpy is None or gibbs is None or correction_count != 3:
        raise ValueError("三個修正值有缺少或重複，請檢查 log 檔。")

    # 5. 乘以 627.5095，把 Hartree/particle 換成 kcal/mol
    conversion = 627.5095
    zero_point = zero_point * conversion
    enthalpy = enthalpy * conversion
    gibbs = gibbs * conversion

    # 6. 頻率單位為 cm^-1，每行存一個數值
    with open(f"{output_folder}/{target_name}_frequencies.dat", "w") as file:
        for frequency in frequencies:
            file.write(f"{frequency:.1f}\n")

    with open(f"{output_folder}/{target_name}_zero_point_correction.dat", "w") as file:
        file.write(f"{zero_point:.1f}\n")

    with open(f"{output_folder}/{target_name}_thermal_correction_enthalpy.dat", "w") as file:
        file.write(f"{enthalpy:.1f}\n")

    with open(f"{output_folder}/{target_name}_thermal_correction_gibbs.dat", "w") as file:
        file.write(f"{gibbs:.1f}\n")

    print(f"四個 .dat 檔案已儲存至：{output_folder}\n")
