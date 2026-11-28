import os
import json
import csv
import random
import openpyxl

def generisi_test_podatke(broj_fajlova_po_tipu=250):
    trenutni_direktorijum = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(trenutni_direktorijum, "data")
    
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        
    print(f"Generišem fajlove u: {data_dir}")
    
    for i in range(1, broj_fajlova_po_tipu + 1):
        trenutna_temp = round(random.uniform(15.0, 35.0), 1)
        zeljena_temp = round(random.uniform(18.0, 26.0), 1)
        vlaznost_vazduha = round(random.uniform(0.0, 100.0), 1)
        
        # 1. CSV fajlovi - delimiter promenjen u ';' 
        csv_ime = f"fajl_{i}.csv"
        with open(os.path.join(data_dir, csv_ime), "w", newline="", encoding="utf-8") as f:
            pisac = csv.writer(f, delimiter=';')
            pisac.writerow(["trenutna", "zeljena", "vlaznost"])
            pisac.writerow([trenutna_temp, zeljena_temp, vlaznost_vazduha])
            
        # 2. JSON fajlovi
        json_ime = f"fajl_{i}.json"
        with open(os.path.join(data_dir, json_ime), "w", encoding="utf-8") as f:
            json.dump({"trenutna": trenutna_temp, "zeljena": zeljena_temp, "vlaznost": vlaznost_vazduha}, f, indent=4)
            
        # 3. TXT fajlovi
        txt_ime = f"fajl_{i}.txt"
        with open(os.path.join(data_dir, txt_ime), "w", encoding="utf-8") as f:
            f.write(f"{trenutna_temp} {zeljena_temp} {vlaznost_vazduha}")
            
        # 4. Excel (.xlsx) fajlovi
        xlsx_ime = f"fajl_{i}.xlsx"
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Podaci"
        
        ws.append(["trenutna", "zeljena", "vlaznost"])
        ws.append([trenutna_temp, zeljena_temp, vlaznost_vazduha])
        
        wb.save(os.path.join(data_dir, xlsx_ime))
            
    print(f"Uspešno generisano {broj_fajlova_po_tipu * 4} test fajlova!")

if __name__ == "__main__":
    generisi_test_podatke(broj_fajlova_po_tipu=2500)


