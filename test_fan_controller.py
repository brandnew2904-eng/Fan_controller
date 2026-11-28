import pytest
from fan_controller import izracunaj_brzinu_ventilatora

def test_ubrzanje_pri_rastu_temperature():
    # Željena temperatura je 22°C, a trenutna raste sa 23°C na 35°C
    brzina_blago_toplo = izracunaj_brzinu_ventilatora(t_trenutna=23.0, t_zeljena=22.0, t_vlaznost=50.0)
    brzina_veoma_toplo = izracunaj_brzinu_ventilatora(t_trenutna=35.0, t_zeljena=22.0, t_vlaznost=50.0)
    
    assert brzina_veoma_toplo > brzina_blago_toplo
    assert brzina_veoma_toplo > 75.0  # Očekujemo visoku brzinu ("brzo")

def test_usporavanje_pri_hladjenju():
    # Temperatura pada sa 32°C na 22°C -> ventilator mora da uspori
    brzina_pocetna = izracunaj_brzinu_ventilatora(t_trenutna=32.0, t_zeljena=22.0, t_vlaznost=45.0)
    brzina_srednja = izracunaj_brzinu_ventilatora(t_trenutna=26.0, t_zeljena=22.0, t_vlaznost=45.0)
    brzina_ciljna  = izracunaj_brzinu_ventilatora(t_trenutna=22.0, t_zeljena=22.0, t_vlaznost=45.0)

    assert brzina_pocetna > brzina_srednja > brzina_ciljna
    assert brzina_ciljna < 20.0  # Na ciljnoj temperaturi i normalnoj vlažnosti ventilator treba da je skoro ugašen

def test_uticaj_vlaznosti_vazduha():
    # Na ciljnoj temperaturi (greška = 0), visoka vlažnost mora da pokrene ventilator
    brzina_suvo = izracunaj_brzinu_ventilatora(t_trenutna=22.0, t_zeljena=22.0, t_vlaznost=30.0)
    brzina_vlazno = izracunaj_brzinu_ventilatora(t_trenutna=22.0, t_zeljena=22.0, t_vlaznost=85.0)

    assert brzina_vlazno > brzina_suvo
    assert 35.0 <= brzina_vlazno <= 65.0  # Pravilo 3 daje "sporo" (oko 50%)

def test_ekstremne_vrednosti_opsega():
    # Provera da li np.clip štiti sistem kada je greška van [-20, 20]
    brzina_ekstremno_toplo = izracunaj_brzinu_ventilatora(t_trenutna=60.0, t_zeljena=20.0, t_vlaznost=90.0)
    brzina_ekstremno_hladno = izracunaj_brzinu_ventilatora(t_trenutna=5.0, t_zeljena=25.0, t_vlaznost=20.0)

    assert 0.0 <= brzina_ekstremno_hladno <= 100.0
    assert 0.0 <= brzina_ekstremno_toplo <= 100.0


import json
import pandas as pd
from fan_controller import moja_glavna_funkcija

def test_citanje_csv_formata(tmp_path):
    # Testira CSV sa tačka-zarezom (;)
    fajl = tmp_path / "podaci.csv"
    fajl.write_text("trenutna;zeljena;vlaznost\n30.0;22.0;60.0", encoding="utf-8")
    
    brzina, tren, zelj, vlaz = moja_glavna_funkcija(str(fajl))
    assert tren == 30.0
    assert zelj == 22.0
    assert vlaz == 60.0
    assert brzina > 50.0  # Ventilator mora da ubrza

def test_citanje_json_formata(tmp_path):
    # Testira JSON bez polja 'vlaznost' (proverava podrazumevanu vrednost 44.0)
    fajl = tmp_path / "podaci.json"
    fajl.write_text(json.dumps({"trenutna": 20.0, "zeljena": 22.0}), encoding="utf-8")
    
    brzina, tren, zelj, vlaz = moja_glavna_funkcija(str(fajl))
    assert vlaz == 44.0
    assert brzina < 25.0  # Hladnije od željenog -> ventilator usporava/gasi se

def test_citanje_txt_formata(tmp_path):
    fajl = tmp_path / "podaci.txt"
    fajl.write_text("28.5 22.0 75.0", encoding="utf-8")
    
    brzina, tren, zelj, vlaz = moja_glavna_funkcija(str(fajl))
    assert tren == 28.5
    assert brzina > 60.0

def test_citanje_excel_formata(tmp_path):
    fajl = tmp_path / "podaci.xlsx"
    df = pd.DataFrame({"trenutna": [25.0], "zeljena": [22.0], "vlaznost": [50.0]})
    df.to_excel(fajl, index=False)
    
    brzina, tren, zelj, vlaz = moja_glavna_funkcija(str(fajl))
    assert tren == 25.0
    assert 0.0 <= brzina <= 100.0

def test_prazan_csv_izbacuje_gresku(tmp_path):
    # Proverava da li aplikacija pravilno prijavljuje ValueError za prazan fajl
    fajl = tmp_path / "prazan.csv"
    fajl.write_text("trenutna,zeljena,vlaznost\n", encoding="utf-8")
    
    with pytest.raises(ValueError):
        moja_glavna_funkcija(str(fajl))

