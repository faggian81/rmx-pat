"""Netlist della scheda base v0 dell'effettiera: fonte di verità per schema e PCB.

Stesso metodo del mixer rotary4: questo file descrive componenti e collegamenti, gen_sch.py e
gen_pcb.py ne ricavano schema e circuito stampato. Valori e motivazioni in
docs/02-breadboard-stadio-audio.md e docs/03-scheda-base.md.

Blocchi (cifra dopo la lettera del riferimento):
  1xx  Daisy Seed2 DFM e connettori verso la breadboard dei controlli
  2xx  stadio d'ingresso (FX SEND del mixer -> codec), invertente, -13,4 dB
  3xx  stadio d'uscita (codec differenziale -> FX RETURN), differenziale, +13,4 dB
  4xx  relay di bypass (a riposo il SEND passa diretto al RETURN)
  9xx  alimentazione: 12 V DC, Daisy su VDC, DC-DC isolato ±12 V per gli op-amp

Convenzioni: un NE5532 per stadio stereo, unità A = sinistro, B = destro.
"""
import math

FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
FP_CC = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
FP_F72 = "Capacitor_THT:C_Rect_L7.2mm_W8.5mm_P5.00mm_FKP2_FKP2_MKS2_MKP2"   # TDK B32529 2,2 µF 63 V (7,8x7,8 mm); va bene anche WIMA MKS2 (7,2x7,2)
FP_CP5 = "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm"     # Panasonic FR 5x11: passo 2,0 mm
FP_CP63 = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
FP_CP8 = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
FP_DIP8 = "Package_DIP:DIP-8_W7.62mm"
FP_TO92 = "Package_TO_SOT_THT:TO-92_Inline_Wide"
FP_D35 = "Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal"
FP_D41 = "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal"
FP_FB = "Inductor_THT:L_Axial_L5.0mm_D3.6mm_P10.00mm_Horizontal_Murata_BL01RN1A2A2"
FP_LED = "LED_THT:LED_D3.0mm"
FP_HOLE = "MountingHole:MountingHole_3.2mm_M3"
FP_XH3 = "Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical"
FP_XH2 = "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical"
FP_DCDC = "Converter_DCDC:Converter_DCDC_TRACO_TMA-05xxD_12xxD_Dual_THT"
FP_RELAY = "Relay_THT:Relay_DPDT_Omron_G6K-2P"
FP_DAISY = "rmx:DAISY_SEED2_DFM_PTH"
FP_IDC = "Connector_IDC:IDC-Header_2x20_P2.54mm_Vertical"


VDC, VP, VN, GND, V3D, V3A = "VDC", "+12V", "-12V", "GND", "+3V3", "+3.3VA"
POWER_NETS = (VDC, VP, VN, GND, V3D, V3A)
FLAGGED = (VDC, VP, VN)      # reti alimentate da componenti passivi: servono i PWR_FLAG (GND la dà il pin Com del TMA)
SIDES = ("L", "R")

# Valori dello stadio audio (docs/02-breadboard-stadio-audio.md)
V = dict(
    in_Rbleed=100e3, in_C=2.2e-6, in_R1=47e3, in_R2=10e3, in_Cf=100e-12, in_Rcodec=1e3,
    out_C=2.2e-6, out_Rin=10e3, out_Rf=47e3, out_Cf=47e-12, out_Rs=100, out_Rbleed=100e3,
)

PARTS = {}
BLOCKS = {}
_block = None
_count = {}

OPAMP_UNITS = {"NE5532": {"A": 1, "B": 2, "PWR": 3}}


def block(title):
    global _block
    _block = title
    BLOCKS.setdefault(title, [])


def ref(prefix, blk):
    k = _count.get((prefix, blk), 0) + 1
    _count[(prefix, blk)] = k
    return f"{prefix}{blk}{k:02d}"


def part(r, lib, value, fp, pins, units=None):
    assert r not in PARTS, r
    PARTS[r] = dict(lib=lib, value=value, fp=fp, pins=pins)
    BLOCKS[_block] += [(r, u) for u in units] if units else [r]
    return r


def fmt(v):
    """47000 -> 47k, 2.2e-6 -> 2.2uF, 100 -> 100."""
    if v >= 1:
        for div, suf in ((1e6, "M"), (1e3, "k"), (1, "")):
            if v >= div:
                return f"{v / div:.3g}{suf}"
    for div, suf in ((1e-6, "uF"), (1e-9, "nF"), (1e-12, "pF")):
        if v >= div * 0.999:
            return f"{v / div:.3g}{suf}"
    raise ValueError(v)


def R(blk, value, a, b):
    return part(ref("R", blk), "Device:R", fmt(value), FP_R, {"1": a, "2": b})


def C(blk, value, a, b, fp=None):
    fp = fp or (FP_F72 if value >= 1e-6 else FP_CC)
    return part(ref("C", blk), "Device:C", fmt(value), fp, {"1": a, "2": b})


def CP(blk, value, plus, minus, fp=FP_CP63):
    return part(ref("C", blk), "Device:C_Polarized", fmt(value), fp, {"1": plus, "2": minus})


def opamp(blk, nets_a, nets_b):
    """NE5532: nets_x = (uscita, ingresso -, ingresso +)."""
    pins = {"1": nets_a[0], "2": nets_a[1], "3": nets_a[2], "4": VN,
            "5": nets_b[2], "6": nets_b[1], "7": nets_b[0], "8": VP}
    r = part(ref("U", blk), "Amplifier_Operational:NE5532", "NE5532", FP_DIP8, pins, units=["A", "B", "PWR"])
    C(blk, 100e-9, VP, GND)
    C(blk, 100e-9, GND, VN)
    return r


# --- 1: Daisy Seed2 DFM e connettori dei controlli ---------------------------------------
block("Daisy Seed2 DFM e connettori dei controlli")
# GPIO del DFM: nome -> pad (datasheet v1.0.12, tabella 2)
PAD = {"D0": "D9", "D1": "E10", "D2": "E9", "D3": "E8", "D4": "E7", "D5": "E6", "D6": "E5",
       "D7": "B6", "D8": "B2", "D9": "B1", "D10": "B4", "D11": "B7", "D12": "B8", "D13": "B3",
       "D14": "B5", "D15": "C7", "D16": "C1", "D17": "C5", "D18": "C4", "D19": "C2", "D20": "C3",
       "D21": "C6", "D22": "C9", "D23": "C8", "D24": "E1", "D25": "E2", "D26": "E3", "D27": "D10",
       "D28": "E4", "D29": "B10", "D30": "B9", "D31": "C10", "D32": "D8"}
daisy = {"A1": VDC, "A2": VDC, "A3": V3D, "A4": V3D, "A5": V3A,
         "A6": GND, "A7": GND, "A8": GND, "A9": GND, "A10": GND,
         "D1": "AIN_L", "D2": "AIN_R", "D3": None,                       # AUDIO VCOM non collegato
         "D4": "AOUT_L_N", "D5": "AOUT_L_P", "D6": "AOUT_R_P", "D7": "AOUT_R_N"}
for name, pad in PAD.items():
    daisy[pad] = "RELAY_CTL" if name == "D26" else None if name in ("D29", "D30") else name   # D29/D30: USB del modulo
part("U101", "rmx:Daisy_Seed2_DFM", "Daisy_Seed2_DFM", FP_DAISY, daisy)

# Un solo connettore IDC 2x20 verso la breadboard (cavo flat + adattatore tipo "T-cobbler"):
# tutti i GPIO liberi, alimentazioni e una coppia di GND ogni 8 segnali.
IDC = ["+3.3VA", "+3V3",
       "D15", "D16", "D17", "D18", "D19", "D20", "D21", "D22",       # A0..A7: manopole e pad
       "GND", "GND",
       "D23", "D24", "D25", "D28", "D7", "D8", "D9", "D10",          # A8..A11, encoder, TAP
       "GND", "GND",
       "D11", "D12", "D13", "D14", "D0", "D27", "D31", "D32",        # I2C1, USART1 (MIDI), liberi
       "GND", "GND",
       "D1", "D2", "D3", "D4", "D5", "D6",                           # liberi (pad illuminati): niente microSD
       "+3V3", "GND"]
part("J101", "Connector_Generic:Conn_02x20_Odd_Even", "BREADBOARD 2x20", FP_IDC,
     {str(i + 1): n for i, n in enumerate(IDC)})
# Niente microSD (scelta di Enrico, 5/12/2026): i campioni X-Pad stanno nella flash QSPI del Daisy,
# quindi niente pull-up su D1-D6, che restano GPIO liberi (a riposo non devono accendere nulla).
C(1, 100e-9, V3D, GND)
C(1, 100e-9, V3A, GND)

# --- 2: stadio d'ingresso ------------------------------------------------------------------
block("Ingresso: FX SEND -> codec (-13,4 dB)")
part("J201", "Connector_Generic:Conn_01x03", "FX SEND IN", FP_XH3, {"1": "SEND_L", "2": "SEND_R", "3": GND})
for s in SIDES:
    R(2, V["in_Rbleed"], f"SEND_{s}", GND)
    C(2, V["in_C"], f"SEND_{s}", f"INC_{s}")
    R(2, V["in_R1"], f"INC_{s}", f"INN_{s}")
    R(2, V["in_R2"], f"INN_{s}", f"INO_{s}")
    C(2, V["in_Cf"], f"INN_{s}", f"INO_{s}")
    R(2, V["in_Rcodec"], f"INO_{s}", f"AIN_{s}")
opamp(2, ("INO_L", "INN_L", GND), ("INO_R", "INN_R", GND))

# --- 3: stadio d'uscita --------------------------------------------------------------------
block("Uscita: codec differenziale -> FX RETURN (+13,4 dB)")
for s in SIDES:
    # OUT- verso l'ingresso non invertente, OUT+ verso quello invertente: l'inversione
    # compensa quella dello stadio d'ingresso e la fase del master resta corretta.
    C(3, V["out_C"], f"AOUT_{s}_N", f"OPC_{s}")
    R(3, V["out_Rin"], f"OPC_{s}", f"OP_{s}")
    R(3, V["out_Rf"], f"OP_{s}", GND)
    C(3, V["out_C"], f"AOUT_{s}_P", f"ONC_{s}")
    R(3, V["out_Rin"], f"ONC_{s}", f"ON_{s}")
    R(3, V["out_Rf"], f"ON_{s}", f"OO_{s}")
    C(3, V["out_Cf"], f"ON_{s}", f"OO_{s}")
    R(3, V["out_Rs"], f"OO_{s}", f"WET_{s}")
    R(3, V["out_Rbleed"], f"RET_{s}", GND)
opamp(3, ("OO_L", "ON_L", "OP_L"), ("OO_R", "ON_R", "OP_R"))
part("J301", "Connector_Generic:Conn_01x03", "FX RETURN OUT", FP_XH3, {"1": "RET_L", "2": "RET_R", "3": GND})

# --- 4: relay di bypass --------------------------------------------------------------------
block("Relay di bypass")
# G6K-2 (simbolo KiCad): bobina 1-8; contatto 1: COM 3, NC 2, NO 4; contatto 2: COM 6, NC 7, NO 5
part("K401", "rmx:G6K-2", "G6K-2P DC12", FP_RELAY,
     {"1": VDC, "8": "RLY_D", "3": "RET_L", "2": "SEND_L", "4": "WET_L",
      "6": "RET_R", "7": "SEND_R", "5": "WET_R"})
part("D401", "Device:D", "1N4148", FP_D35, {"1": VDC, "2": "RLY_D"})
# TN0702N3 invece del 2N7000: soglia 0,5-1,0 V, conduce pieno con i 3,3 V del Daisy (il 2N7000 ha
# soglia fino a 3,0 V e con certi esemplari non eccita il relè). Stessa piedinatura S-G-D in TO-92.
part("Q401", "Transistor_FET:2N7000", "TN0702N3", FP_TO92, {"1": GND, "2": "RLY_G", "3": "RLY_D"})
R(4, 1e3, "RELAY_CTL", "RLY_G")
R(4, 100e3, "RLY_G", GND)

# --- 9: alimentazione ----------------------------------------------------------------------
block("Alimentazione")
# 12 V da una presa DC da pannello sul retro, collegata con due fili a J901 (pin 1 = +12 V):
# la scheda può stare ovunque nel case e la spina entra sempre fino in fondo.
part("J901", "Connector_Generic:Conn_01x02", "12V IN", FP_XH2, {"1": "VJACK", "2": GND})
part("D901", "Device:D_Schottky", "1N5819", FP_D41, {"1": VDC, "2": "VJACK"})
CP(9, 100e-6, VDC, GND, FP_CP8)
C(9, 100e-9, VDC, GND)
part("U901", "rmx:TMA-1212D", "TMA 1212D", FP_DCDC,
     {"1": VDC, "2": GND, "4": "VN_RAW", "5": GND, "6": "VP_RAW"})
CP(9, 10e-6, "VP_RAW", GND, FP_CP5)
CP(9, 10e-6, GND, "VN_RAW", FP_CP5)
part("FB901", "Device:FerriteBead", "BL01RN1A1D2B", FP_FB, {"1": "VP_RAW", "2": VP})
part("FB902", "Device:FerriteBead", "BL01RN1A1D2B", FP_FB, {"1": "VN_RAW", "2": VN})
CP(9, 47e-6, VP, GND, FP_CP63)
CP(9, 47e-6, GND, VN, FP_CP63)
R(9, 4.7e3, VDC, "LED_PWR")
part("D902", "Device:LED", "LED", FP_LED, {"1": GND, "2": "LED_PWR"})
for i in range(1, 5):
    part(f"H{i}", "Mechanical:MountingHole", "M3", FP_HOLE, {})

BLOCKS = list(BLOCKS.items())


def gains():
    """Guadagni a 1 kHz dei due stadi (op-amp ideale) e del loop completo."""
    w = 2 * math.pi * 1e3
    zf = 1 / (1 / V["in_R2"] + 1j * w * V["in_Cf"])
    zi = V["in_R1"] + 1 / (1j * w * V["in_C"])
    g_in = -zf / zi
    zf = 1 / (1 / V["out_Rf"] + 1j * w * V["out_Cf"])
    zi = V["out_Rin"] + 1 / (1j * w * V["out_C"])
    g_out = -zf / zi          # differenziale: Vout = (Rf/Rin)·(OUT- - OUT+) = -(Rf/Rin)·Vdiff
    return g_in, g_out


def check():
    nets = {}
    for r, p in PARTS.items():
        for pin, net in p["pins"].items():
            if net is not None:
                nets.setdefault(net, []).append(f"{r}.{pin}")
    single = {n: v for n, v in nets.items() if len(v) < 2}
    assert not single, f"net con un solo pin: {single}"
    placed = {it if isinstance(it, str) else it[0] for _, items in BLOCKS for it in items}
    assert placed == set(PARTS), set(PARTS) ^ placed
    g_in, g_out = gains()
    loop = g_in * g_out
    assert abs(20 * math.log10(abs(loop))) < 0.1, f"loop non unitario: {20 * math.log10(abs(loop)):.2f} dB"
    assert loop.real > 0, "il loop inverte la fase"
    return nets


if __name__ == "__main__":
    nets = check()
    g_in, g_out = gains()
    print(f"{len(PARTS)} componenti, {len(nets)} net")
    print(f"ingresso {20 * math.log10(abs(g_in)):+.2f} dB, uscita {20 * math.log10(abs(g_out)):+.2f} dB, "
          f"loop {20 * math.log10(abs(g_in * g_out)):+.2f} dB (fase {math.degrees(math.atan2((g_in * g_out).imag, (g_in * g_out).real)):+.1f}°)")
