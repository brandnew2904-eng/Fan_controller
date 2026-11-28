import json
import pandas as pd
import pytest
from fan_controller import izracunaj_brzinu_ventilatora, moja_glavna_funkcija


def test_izracunaj_brzinu_pravila():
    # Velika negativna greska -> brzo
    assert izracunaj_brzinu_ventilatora(35.0, 20.0, 40.0) > 70.0
    # Mala negativna greska + visoka vlaznost -> brzo
    assert izracunaj_brzinu_ventilatora(24.0, 20.0, 85.0) > 70.0
    # Mala negativna greska + niska vlaznost -> sporo
    assert 35.0 < izracunaj_brzinu_ventilatora(24.0, 20.0, 20.0) < 65.0
    # Nula greska + visoka vlaznost -> sporo
    assert 35.0 < izracunaj_brzinu_ventilatora(20.0, 20.0, 85.0) < 65.0
    # Nula greska + srednja vlaznost -> ugasen
    assert izracunaj_brzinu_ventilatora(20.0, 20.0, 50.0) < 25.0
    # Pozitivna greska (hladnije od zeljenog) -> ugasen
    assert izracunaj_brzinu_ventilatora(15.0, 25.0, 50.0) < 25.0


def test_csv_formati(tmp_path):
    # CSV sa 3 kolone (tačka-zarez)
    f3 = tmp_path / "tri.csv"
    f3.write_text("trenutna;zeljena;vlaznost\n30.0;20.0;80.0\n", encoding="utf-8")
    brzina, tt, tz, tv = moja_glavna_funkcija(str(f3))
    assert (tt, tz, tv) == (30.0, 20.0, 80.0)
    assert brzina > 70.0

    # CSV sa 2 kolone (podrazumevana vlaznost 75.0)
    f2 = tmp_path / "dve.csv"
    f2.write_text("trenutna,zeljena\n24.0,20.0\n", encoding="utf-8")
    _, tt, tz, tv = moja_glavna_funkcija(str(f2))
    assert (tt, tz, tv) == (24.0, 20.0, 75.0)

    # CSV sa losim formatom reda (1 kolona) -> ValueError
    f_los = tmp_path / "los.csv"
    f_los.write_text("trenutna\n25.0\n", encoding="utf-8")
    with pytest.raises(ValueError):
        moja_glavna_funkcija(str(f_los))

    # Prazan CSV (samo zaglavlje) -> ValueError
    f_prazan = tmp_path / "prazan.csv"
    f_prazan.write_text("trenutna,zeljena,vlaznost\n", encoding="utf-8")
    with pytest.raises(ValueError):
        moja_glavna_funkcija(str(f_prazan))


def test_json_txt_excel_i_ostali_formati(tmp_path):
    # JSON fajl
    f_json = tmp_path / "podaci.json"
    f_json.write_text(json.dumps({"trenutna": 25.0, "zeljena": 20.0}), encoding="utf-8")
    _, tt, tz, tv = moja_glavna_funkcija(str(f_json))
    assert (tt, tz, tv) == (25.0, 20.0, 44.0)

    # TXT sa 3 vrednosti
    f_txt3 = tmp_path / "tri.txt"
    f_txt3.write_text("28.0 20.0 60.0", encoding="utf-8")
    _, tt, tz, tv = moja_glavna_funkcija(str(f_txt3))
    assert (tt, tz, tv) == (28.0, 20.0, 60.0)

    # TXT sa 2 vrednosti
    f_txt2 = tmp_path / "dve.txt"
    f_txt2.write_text("22.0 20.0", encoding="utf-8")
    _, tt, tz, tv = moja_glavna_funkcija(str(f_txt2))
    assert (tt, tz, tv) == (22.0, 20.0, 75.0)

    # Excel (.xlsx) fajl
    f_xlsx = tmp_path / "podaci.xlsx"
    pd.DataFrame({"trenutna": [26.0], "zeljena": [20.0], "vlaznost": [55.0]}).to_excel(f_xlsx, index=False)
    _, tt, tz, tv = moja_glavna_funkcija(str(f_xlsx))
    assert (tt, tz, tv) == (26.0, 20.0, 55.0)

    # Nepoznata ekstenzija (koristi podrazumevane vrednosti)
    f_drugo = tmp_path / "podaci.dat"
    f_drugo.write_text("ignorisi", encoding="utf-8")
    _, tt, tz, tv = moja_glavna_funkcija(str(f_drugo))
    assert (tt, tz, tv) == (31.5, 20.0, 75.0)


