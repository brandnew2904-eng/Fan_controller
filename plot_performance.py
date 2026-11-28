import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec


def generisi_kompletan_izvestaj():
    trenutni_direktorijum = os.path.dirname(os.path.abspath(__file__))
    reports_dir = os.path.join(trenutni_direktorijum, "reports")
    excel_putanja: str = os.path.join(reports_dir, "izvestaj_performansi.xlsx")
    slika_putanja: str = os.path.join(reports_dir, "kompletan_izvestaj.png")

    if not os.path.exists(excel_putanja):
        print(f"Greška: Fajl '{excel_putanja}' ne postoji!")
        return

    df = pd.read_excel(excel_putanja)
    df = df[df["Rezultat_Brzina_Ventilatora"] != "GRESKA"].copy()

    numericke_kolone = [
        "Trenutna_Temperatura",
        "Zeljena_Temperatura",
        "Greska_Temperature",
        "Vlaznost_Vazduha",
        "Rezultat_Brzina_Ventilatora",
        "Vreme_Izvrsenja_Sekunde",
        "Maksimalna_Memorija_KB",
    ]
    for kol in numericke_kolone:
        df[kol] = pd.to_numeric(df[kol], errors="coerce")

    df.dropna(subset=numericke_kolone, inplace=True)

    # Redosled formata kao na vašoj slici
    redosled_formata = ["CSV", "JSON", "TXT", "EXCEL"]
    dostupni_formati = [f for f in redosled_formata if f in df["Format"].unique()]

    fig = plt.figure(figsize=(16, 12))
    gs = gridspec.GridSpec(2, 2, height_ratios=[1, 1.2], hspace=0.35, wspace=0.25)

    # 1. GORE LEVO: Prosečna brzina učitavanja i obrade
    ax1 = fig.add_subplot(gs[0, 0])
    vreme_po_formatu = (df.groupby("Format")["Vreme_Izvrsenja_Sekunde"].mean() * 1000).reindex(dostupni_formati)
    boje_vreme = ["#4CAF50", "#1E88E5", "#FF9800", "#1B8A3D"][:len(dostupni_formati)]

    bars1 = ax1.bar(vreme_po_formatu.index, vreme_po_formatu.values, color=boje_vreme, edgecolor="black", width=0.38)
    ax1.set_title("Prosečna brzina učitavanja i obrade", fontweight="bold", fontsize=12)
    ax1.set_ylabel("Vreme (ms)")
    ax1.set_ylim(0, vreme_po_formatu.max() * 1.12)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    for bar in bars1:
        visina = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, visina + 0.5, f"{visina:.3f} ms", ha="center", va="bottom", fontsize=9)

    # 2. GORE DESNO: Prosečno zauzeće RAM memorije
    ax2 = fig.add_subplot(gs[0, 1])
    mem_po_formatu = df.groupby("Format")["Maksimalna_Memorija_KB"].mean().reindex(dostupni_formati)
    boje_mem = ["#E91E63", "#9C27B0", "#00BCD4", "#00796B"][:len(dostupni_formati)]

    bars2 = ax2.bar(mem_po_formatu.index, mem_po_formatu.values, color=boje_mem, edgecolor="black", width=0.38)
    ax2.set_title("Prosečno zauzeće RAM memorije", fontweight="bold", fontsize=12)
    ax2.set_ylabel("Memorija (KB)")
    ax2.set_ylim(0, mem_po_formatu.max() * 1.12)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    for bar in bars2:
        visina = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, visina + 5, f"{visina:.2f} KB", ha="center", va="bottom", fontsize=9)

    # 3. DOLE LEVO: Postojeća 4D Analiza Odluka (3D prikaz)
    ax3 = fig.add_subplot(gs[1, 0], projection="3d")
    sc3 = ax3.scatter(
        df["Trenutna_Temperatura"],
        df["Zeljena_Temperatura"],
        df["Vlaznost_Vazduha"],
        c=df["Rezultat_Brzina_Ventilatora"],
        cmap="coolwarm",
        s=45,
        alpha=0.9,
        edgecolors="black",
        linewidth=0.6,
    )
    ax3.set_title("4D Analiza: Uticaj Temperatura i Vlažnosti", fontweight="bold", fontsize=11, pad=12)
    ax3.set_xlabel("Trenutna Temp. (°C)", labelpad=8)
    ax3.set_ylabel("Željena Temp. (°C)", labelpad=8)
    ax3.set_zlabel("Vlažnost Vazduha (%)", labelpad=6)
    cbar3 = fig.colorbar(sc3, ax=ax3, shrink=0.65, pad=0.1)
    cbar3.set_label("Rezultat: Brzina Ventilatora (%)")

    # 4. DOLE DESNO: Analiza odluka na osnovu Greške i Vlažnosti
    ax4 = fig.add_subplot(gs[1, 1])
    sc4 = ax4.scatter(
        df["Greska_Temperature"],
        df["Vlaznost_Vazduha"],
        c=df["Rezultat_Brzina_Ventilatora"],
        cmap="coolwarm",
        s=55,
        alpha=0.9,
        edgecolors="black",
        linewidth=0.6,
    )
    ax4.axvline(x=0, color="black", linestyle="--", linewidth=1.2, alpha=0.7, label="Nulta greška (0°C)")
    ax4.set_title("Analiza Odluka: Greška Temperature vs. Vlažnost", fontweight="bold", fontsize=11, pad=12)
    ax4.set_xlabel("Greška Temperature: Željena - Trenutna (°C)")
    ax4.set_ylabel("Vlažnost Vazduha (%)")
    ax4.legend(loc="upper right")
    ax4.grid(True, linestyle="--", alpha=0.4)
    cbar4 = fig.colorbar(sc4, ax=ax4, shrink=0.85)
    cbar4.set_label("Rezultat: Brzina Ventilatora (%)")

    plt.savefig(slika_putanja, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Izveštaj uspešno sačuvan u: {slika_putanja}")


if __name__ == "__main__":
    generisi_kompletan_izvestaj()
