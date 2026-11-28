import json
import numpy as np
import matplotlib.pyplot as plt
import skfuzzy as fuzz
import pandas as pd 
from skfuzzy import control as ctrl
import os

# 1. DEFINIŠEMO PROMENLJIVE I OPSEGE
# Umesto trenutne i željene temperature definišemo grešku (opseg od -20 do +20)
greska = ctrl.Antecedent(np.arange(-20, 21, 1), 'greska')
vlaznost_vazduha = ctrl.Antecedent(np.arange(0, 100, 1), 'vlaznost_vazduha')
brzina_ventilatora = ctrl.Consequent(np.arange(0, 101, 1), 'brzina_ventilatora', defuzzify_method='centroid')

# 2. FUNKCIJE PRIPADNOSTI ZA GREŠKU 
greska['velika_negativna'] = fuzz.trimf(greska.universe, [-20, -20, -4])
greska['mala_negativna']   = fuzz.trimf(greska.universe, [-10, -4, 0])
greska['nula']             = fuzz.trimf(greska.universe, [-1.5, 0, 1.5])
greska['pozitivna'] = fuzz.trapmf(greska.universe, [0, 10, 20, 20])

# 3. FUNKCIJE PRIPADNOSTI ZA VLAŽNOST VAZDUHA
# Niska vlažnost: pun efekat ispod 25%, opada do 45%
vlaznost_vazduha['niska']   = fuzz.trapmf(vlaznost_vazduha.universe, [0, 0, 25, 45])
# Srednja (normalna) vlažnost: pun efekat u zoni 40-60%, preklapa se sa obe strane
vlaznost_vazduha['srednja'] = fuzz.trapmf(vlaznost_vazduha.universe, [30, 40, 60, 70])
# Visoka vlažnost: počinje da raste od 55%, pun efekat preko 75%
vlaznost_vazduha['visoka']  = fuzz.trapmf(vlaznost_vazduha.universe, [55, 75, 100, 100])

# 4. FUNKCIJE PRIPADNOSTI ZA BRZINU VENTILATORA
brzina_ventilatora['ugasen'] = fuzz.trimf(brzina_ventilatora.universe, [0, 0, 45])
brzina_ventilatora['sporo']  = fuzz.trimf(brzina_ventilatora.universe, [20, 50, 80])
brzina_ventilatora['brzo']   = fuzz.trimf(brzina_ventilatora.universe, [55, 100, 100])

# 5. KREIRAMO PRAVILA I SISTEM
pravilo1 = ctrl.Rule(greska['velika_negativna'] | (greska['mala_negativna'] & vlaznost_vazduha['visoka']), brzina_ventilatora['brzo'])
pravilo2 = ctrl.Rule(greska['mala_negativna'] & (vlaznost_vazduha['srednja'] | vlaznost_vazduha['niska']), brzina_ventilatora['sporo'])
pravilo3 = ctrl.Rule(greska['nula'] & vlaznost_vazduha['visoka'], brzina_ventilatora['sporo'])
pravilo4 = ctrl.Rule(greska['nula'] & (vlaznost_vazduha['srednja'] | vlaznost_vazduha['niska']), brzina_ventilatora['ugasen'])
pravilo5 = ctrl.Rule(greska['pozitivna'], brzina_ventilatora['ugasen'])

# 6. KREIRAMO SIMULACIJU
ventilator_sistem = ctrl.ControlSystem([pravilo1, pravilo2, pravilo3, pravilo4, pravilo5])
simulacija = ctrl.ControlSystemSimulation(ventilator_sistem)

# funkcija u fan_controller.py
def izracunaj_brzinu_ventilatora(t_trenutna, t_zeljena, t_vlaznost=44.0):
    t_greska = np.clip(t_zeljena - t_trenutna, -20, 20)
    
    simulacija.input['greska'] = t_greska
    simulacija.input['vlaznost_vazduha'] = t_vlaznost
    simulacija.compute()
    
    return float(simulacija.output['brzina_ventilatora'])

# VIZUALIZACIJA
# 1. Osiguravanje da folder postoji (sprečava grešku ako folder nije ručno kreiran)
os.makedirs("reports", exist_ok=True)
# 2. os.path.join (ili pathlib) umesto ručnog kucanja kosih crta
putanja = os.path.join("reports", "greska_membership.png")
# 3. Pozivanje view() (u novijim verzijama skfuzzy on ne vraća uvek fig, 
#    aktivna figura pomoću plt.gcf())

# 7. FUNKCIJA KOJA ČITA TABELU, RAČUNA GREŠKU I POKREĆE SIMULACIJU
def moja_glavna_funkcija(putanja_do_fajla):
    t_trenutna = 31.5
    t_zeljena = 20.0
    t_vlaznost = 75.0
    
    # Čitanje podataka iz fajla 
    if putanja_do_fajla.endswith('.csv'):
        with open(putanja_do_fajla, 'r', encoding='utf-8') as f:
            linije = [linija.strip() for linija in f.readlines() if linija.strip()]
            
            if len(linije) > 1:
                # Zamenjujemo tačka-zarez zarezom 
                podaci = linije[1].replace(';', ',').split(',')
                
                if len(podaci) >= 3:
                    t_trenutna = float(podaci[0])
                    t_zeljena = float(podaci[1])
                    t_vlaznost = float(podaci[2])
                elif len(podaci) == 2:
                    t_trenutna = float(podaci[0])
                    t_zeljena = float(podaci[1])
                else:
                    raise ValueError(f"Fajl {putanja_do_fajla} ima neispravan format reda: {podaci}")
            else:
                raise ValueError(f"Fajl {putanja_do_fajla} je prazan ili ima samo zaglavlje!")
            
    elif putanja_do_fajla.endswith('.json'):
        with open(putanja_do_fajla, 'r', encoding='utf-8') as f:
            podaci = json.load(f)
            t_trenutna = float(podaci['trenutna'])
            t_zeljena = float(podaci['zeljena'])
            t_vlaznost = float(podaci.get('vlaznost', 44.0))
                
    elif putanja_do_fajla.endswith('.txt'):
        with open(putanja_do_fajla, 'r', encoding='utf-8') as f:
            sadrzaj = f.read().split()
            if len(sadrzaj) >= 3:
                t_trenutna = float(sadrzaj[0])
                t_zeljena = float(sadrzaj[1])
                t_vlaznost = float(sadrzaj[2])
            elif len(sadrzaj) == 2:
                t_trenutna = float(sadrzaj[0])
                t_zeljena = float(sadrzaj[1])

    elif putanja_do_fajla.endswith('.xlsx') or putanja_do_fajla.endswith('.xls'):
        # pd.read_excel sam otvara binarni Excel fajl
        df = pd.read_excel(putanja_do_fajla)
        t_trenutna = float(df['trenutna'][0])
        t_zeljena = float(df['zeljena'][0])
        t_vlaznost = float(df['vlaznost'][0])

    # Računanje greške pre prosleđivanja u fazi sistem
    t_greska = t_zeljena - t_trenutna

    brzina = izracunaj_brzinu_ventilatora(t_trenutna, t_zeljena, t_vlaznost)
    return brzina, t_trenutna, t_zeljena, t_vlaznost

def sacuvaj_grafik_promenljive(promenljiva, naslov, ime_fajla, folder="reports", prikazi=False):
    """Prikazuje i čuva grafik funkcija pripadnosti za skfuzzy promenljivu."""
    os.makedirs(folder, exist_ok=True)
    putanja = os.path.join(folder, ime_fajla)
    
    promenljiva.view()
    fig = plt.gcf()
    ax = plt.gca()
    
    ax.set_title(naslov)
    fig.savefig(putanja, dpi=300, bbox_inches="tight")
    
    if prikazi:
        plt.show()
    plt.close(fig)

def generisi_sve_grafike(folder="reports", prikazi=False):
    """Generiše i čuva grafike za sve fazi promenljive."""
    sacuvaj_grafik_promenljive(
        greska, 
        "Funkcije pripadnosti za grešku", 
        "greska_membership.png",
        folder=folder,
        prikazi=prikazi
    )
    sacuvaj_grafik_promenljive(
        brzina_ventilatora, 
        "Funkcije pripadnosti za brzinu ventilatora", 
        "brzina_ventilatora_membership.png",
        folder=folder,
        prikazi=prikazi
    )
    sacuvaj_grafik_promenljive(
        vlaznost_vazduha, 
        "Funkcije pripadnosti za vlažnost vazduha", 
        "vlaznost_vazduha_membership.png",
        folder=folder,
        prikazi=prikazi
    )

# Ovaj deo se izvršava SAMO kada se direktno pokrene fan_controller.py
if __name__ == "__main__":
    generisi_sve_grafike()




