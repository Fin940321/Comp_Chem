file_path = "b3lyp_CCl2O.log"

def whatever_after_normal_termination(file_path):
    with open(file_path) as file:
        lines = file.readlines() #讀取整個文件並將每一行存入lines

    normal_termination_index = 0
    frequencies_index = 0
    scf_done_index = 0
    frequencies = []
    frequencies_section = False
    Thermochemical_corrections = []
    Thermochemical_corrections_section = False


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
            print(w)
            print(lines[scf_done_index])
            break
    if scf_done_index == 0:
        print("未找到SCF Done")

    for x in range(normal_termination_index+1, len(lines)):
        if "Frequencies" in lines[x]:
            frequencies_index = x
            print(x)
            print(lines[frequencies_index])
            break
    if frequencies_index == 0:
        print("未找到Frequencies")
    
    for a in range(normal_termination_index+1, len(lines)):
        if "and normal coordinates:" in lines[a]:
            frequencies_index = a
            frequencies_section = True
            continue
        elif frequencies_section:
            if "-------------------" in lines[a]:
                frequencies_section = False
                break
            else:
                frequencies.append(lines[a].strip())
    
    for b in range(normal_termination_index+1, len(lines)):
        if "Zero-point correction" in lines[b]:
            Thermochemical_corrections_section = True
            continue
        elif Thermochemical_corrections_section:
            if "Thermal correction to Gibbs Free Energy" in lines[b]:
                Thermochemical_corrections.append(lines[b].strip())
                Thermochemical_corrections_section = False
                break
            else:
                Thermochemical_corrections.append(lines[b].strip())

    if frequencies:
        for freq in frequencies:
            print(freq)
    else:
        print("未找到 frequencies")
    
    if Thermochemical_corrections:
        for correction in Thermochemical_corrections:
            print(correction)
    else:
        print("未找到 Thermochemical corrections")
            

whatever_after_normal_termination(file_path)