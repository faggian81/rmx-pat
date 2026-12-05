"""Distinta base da netlist.py: fab/bom.csv (completa) e fab/mouser-bom.csv (da caricare nel BOM Tool di Mouser).

Il BOM Tool di Mouser (mouser.it > BOM Tool > carica file) abbina le righe dal codice del
produttore (Manufacturer Part Number): la colonna Mouser Part Number è compilata solo dove
il codice è stato controllato. Il Daisy Seed2 DFM non è su Mouser: si compra da daisy.audio.
"""
import csv
import os
from collections import defaultdict

from netlist import PARTS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BOARDS = 1

# (valore, footprint contiene) -> (produttore, codice produttore, codice Mouser, descrizione, scorta)
CATALOG = [
    (("47k", "R_Axial"), ("YAGEO", "MFR-25FBF52-47K", "", "Resistenza film metallico 47k 1% 0,25 W", 2)),
    (("100k", "R_Axial"), ("YAGEO", "MFR-25FBF52-100K", "", "Resistenza film metallico 100k 1% 0,25 W", 2)),
    (("10k", "R_Axial"), ("YAGEO", "MFR-25FBF52-10K", "", "Resistenza film metallico 10k 1% 0,25 W", 2)),
    (("1k", "R_Axial"), ("YAGEO", "MFR-25FBF52-1K", "", "Resistenza film metallico 1k 1% 0,25 W", 2)),
    (("100", "R_Axial"), ("YAGEO", "MFR-25FBF52-100R", "", "Resistenza film metallico 100 ohm 1% 0,25 W", 2)),
    (("4.7k", "R_Axial"), ("YAGEO", "MFR-25FBF52-4K7", "", "Resistenza film metallico 4,7k 1% 0,25 W", 1)),
    (("100nF", "C_Disc"), ("TDK", "FG28X7R1H104KNT06", "", "Condensatore ceramico 100 nF 50 V X7R, passo 5 mm", 3)),
    (("100pF", "C_Disc"), ("TDK", "FG28C0G1H101JNT06", "", "Condensatore ceramico 100 pF 50 V C0G, passo 5 mm", 2)),
    (("47pF", "C_Disc"), ("TDK", "FG28C0G1H470JNT06", "", "Condensatore ceramico 47 pF 50 V C0G, passo 5 mm", 2)),
    (("2.2uF", "C_Rect"), ("TDK", "B32529D0225J000", "", "Condensatore film poliestere 2,2 uF 63 V 5%, passo 5 mm, 7,8x7,8x13 mm", 0)),
    (("100uF", "CP_Radial"), ("Panasonic", "EEU-FR1V101", "", "Elettrolitico 100 uF 35 V, 8x11,5 mm, passo 3,5 mm", 0)),
    (("47uF", "CP_Radial"), ("Panasonic", "EEU-FR1V470", "", "Elettrolitico 47 uF 35 V, 6,3x11,2 mm, passo 2,5 mm", 0)),
    (("10uF", "CP_Radial"), ("Panasonic", "EEU-FR1V100", "", "Elettrolitico 10 uF 35 V, 5x11 mm, passo 2,0 mm", 0)),
    (("1N4148", ""), ("onsemi", "1N4148", "", "Diodo di segnale (ricircolo bobina relè)", 1)),
    (("1N5819", ""), ("onsemi", "1N5819RLG", "", "Diodo Schottky 1 A 40 V (protezione inversione)", 0)),
    (("LED", ""), ("Kingbright", "WP710A10GD", "", "LED verde 3 mm (alimentazione)", 0)),
    (("BL01RN1A1D2B", ""), ("Murata", "BL01RN1A1D2B", "", "Ferrite assiale 3,6x5 mm, 7 A", 0)),
    (("BREADBOARD 2x20", ""), ("Würth Elektronik", "61204021621", "", "Connettore box IDC 2x20 passo 2,54 mm diritto", 0)),
    (("FX SEND IN", ""), ("JST", "B3B-XH-A(LF)(SN)", "", "Connettore XH 3 poli diritto", 0)),
    (("FX RETURN OUT", ""), ("JST", "B3B-XH-A(LF)(SN)", "", "Connettore XH 3 poli diritto", 0)),
    (("12V IN", ""), ("JST", "B2B-XH-A(LF)(SN)", "", "Connettore XH 2 poli diritto (12 V dalla presa del retro)", 0)),
    (("G6K-2P DC12", ""), ("Omron", "G6K-2P DC12", "", "Relè di segnale DPDT bobina 12 V (bypass)", 0)),
    (("TN0702N3", ""), ("Microchip", "TN0702N3-G", "", "MOSFET N logic level TO-92, soglia 0,5-1 V (pilota relè)", 1)),
    (("NE5532", ""), ("Texas Instruments", "NE5532P", "595-NE5532P", "Doppio operazionale audio DIP-8", 0)),
    (("TMA 1212D", ""), ("TRACO Power", "TMA 1212D", "", "Convertitore DC/DC isolato 12 V -> +/-12 V 1 W", 0)),
]

# accessori senza riferimento sullo schema
EXTRA = [
    ("Amphenol", "20021311-00010T4LF", "", "Femmina 2x5 passo 1,27 mm passante per il Daisy Seed2 DFM", "U101", 5),
    ("Preci-Dip", "110-83-308-41-001101", "", "Zoccolo DIP-8 a tulipano per NE5532", "U201 U301", 2),
    ("JST", "XHP-3", "", "Alloggiamento volante XH 3 poli (cavi send/return)", "J201 J301", 2),
    ("JST", "XHP-2", "", "Alloggiamento volante XH 2 poli (cavo 12 V)", "J901", 1),
    ("JST", "SXH-001T-P0.6", "", "Contatto a crimpare XH 22-28 AWG", "J201 J301 J901", 10),
]
NOT_MOUSER = [("Electrosmith", "Daisy Seed2 DFM", "daisy.audio", "Modulo audio con STM32H7 e codec", "U101", 1)]


def lookup(value, fp):
    for (v, f), row in CATALOG:
        if v == value and f in fp:
            return row
    raise KeyError(f"manca nel catalogo: {value} {fp}")


def main():
    groups = defaultdict(list)
    for ref, p in PARTS.items():
        if ref.startswith("H") or ref == "U101":          # fori di montaggio; il Daisy non è su Mouser
            continue
        groups[(p["value"], p["fp"])].append(ref)
    rows = []
    for (value, fp), refs in groups.items():
        mfr, mpn, mouser, desc, spare = lookup(value, fp)
        refs.sort(key=lambda r: (r[0], int("".join(c for c in r if c.isdigit()))))
        rows.append([mouser, mpn, mfr, len(refs) * BOARDS + spare, desc, " ".join(refs), len(refs), fp])
    # stesso codice su più gruppi (i due connettori XH): una riga sola
    merged = {}
    for r in rows:
        if r[1] in merged:
            m = merged[r[1]]
            m[3] += r[3]
            m[5] += " " + r[5]
            m[6] += r[6]
        else:
            merged[r[1]] = r
    rows = sorted(merged.values(), key=lambda r: r[5])
    rows += [[mouser, mpn, mfr, q, desc, refs, q, ""] for mfr, mpn, mouser, desc, refs, q in EXTRA]
    os.makedirs(os.path.join(ROOT, "fab"), exist_ok=True)
    with open(os.path.join(ROOT, "fab", "mouser-bom.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Mouser Part Number", "Manufacturer Part Number", "Manufacturer", "Quantity",
                    "Description", "Customer Part Number"])
        for r in rows:
            w.writerow(r[:6])
    with open(os.path.join(ROOT, "fab", "bom.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Riferimenti", "Quantità sulla scheda", "Da ordinare (con scorta)", "Produttore",
                    "Codice produttore", "Codice Mouser", "Descrizione", "Footprint", "Fornitore"])
        for r in rows:
            w.writerow([r[5], r[6], r[3], r[2], r[1], r[0], r[4], r[7], "Mouser"])
        for mfr, mpn, shop, desc, refs, q in NOT_MOUSER:
            w.writerow([refs, q, q, mfr, mpn, "", desc, "rmx:DAISY_SEED2_DFM_PTH", shop])
    print(f"BOM: {len(rows)} righe Mouser + {len(NOT_MOUSER)} fuori Mouser -> fab/bom.csv, fab/mouser-bom.csv")


if __name__ == "__main__":
    main()
