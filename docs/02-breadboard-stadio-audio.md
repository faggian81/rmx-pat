# Breadboard Daisy e stadio audio

3 dicembre 2026

Lo stadio d'ingresso attenua di 13,4 dB e quello d'uscita ridà 13,4 dB: il loop FX resta a guadagno unitario e il Daisy lavora con circa 15 dB di margine sopra il livello nominale del mixer.

## Piano dei livelli

Il Daisy Seed accetta circa 1 Vrms (3,6 Vpp) a fondo scala in ingresso ed esce con 1 Vrms a 0 dBFS ([datasheet](https://www.electrokit.com/upload/product/41020/41020659/Daisy_Seed_datasheet_v1.0.5.pdf)). Il mixer rotary4 lavora a 0 dBu (0,775 Vrms) con picchi fino a +21 dBu (8,7 Vrms): senza attenuazione il codec saturerebbe già a +2 dBu.

| Punto | Livello nominale | Livello massimo |
| --- | --- | --- |
| FX SEND del mixer | 0 dBu | +21 dBu |
| Dopo lo stadio d'ingresso (×0,213) | −13,4 dBu, circa −15,6 dBFS | 0 dBFS a +15,6 dBu in ingresso |
| Uscita Daisy | uguale all'ingresso con effetto a guadagno 1 | 1 Vrms |
| Dopo lo stadio d'uscita (×4,7) | 0 dBu verso il RETURN | +15,6 dBu |

Sopra +15,6 dBu in ingresso il codec satura. Un master che sfora i +15 dBu è già molto rosso sul meter del rotary4, e un LED di clip lo segnala.

## Stadio d'ingresso e d'uscita

Due stadi invertenti con NE5532 (lo stesso op-amp del rotary4): ogni NE5532 doppio fa L e R. Le due inversioni si annullano, quindi la fase del master resta corretta.

```
FX SEND (RCA) ── C1 2,2 µF film ── R1 47k ──┬── (−) NE5532 ── R3 1k ── AUDIO IN Daisy (pin 16/17)
                  │                        │      (+) a GND
                 R0 100k a GND             └── R2 10k ∥ C2 100 pF ── uscita op-amp

AUDIO OUT Daisy (pin 18/19) ── C3 2,2 µF film ── R4 10k ──┬── (−) NE5532 ── R6 100 Ω ── RETURN (RCA, via relay)
                                                         │      (+) a GND
                                                         └── R5 47k ∥ C4 47 pF ── uscita op-amp
```

| Componente | Valore | Funzione |
| --- | --- | --- |
| R0 | 100 kΩ | Tiene a massa l'ingresso, niente bump quando colleghi il cavo |
| C1, C3 | 2,2 µF film (WIMA MKS2) | Blocco DC, taglio a circa 1,5 Hz (C1) e 7 Hz (C3) |
| R1 / R2 | 47 kΩ / 10 kΩ, 1% | Guadagno −0,213 (−13,4 dB); impedenza d'ingresso 47 kΩ vista dal SEND |
| C2 | 100 pF C0G | Taglio a circa 160 kHz, contro RF e oscillazioni |
| R3 | 1 kΩ | Limita la corrente nel codec se l'op-amp va oltre ±1,8 V con un picco a +21 dBu |
| R4 / R5 | 10 kΩ / 47 kΩ, 1% | Guadagno −4,7 (+13,4 dB) |
| C4 | 47 pF C0G | Stabilità, taglio a circa 72 kHz |
| R6 | 100 Ω | Disaccoppia il cavo verso il RETURN (come il SEND del rotary4) |

Con ±12 V l'NE5532 d'uscita arriva oltre +20 dBu, quindi il collo di bottiglia resta solo il codec. R1/R2 si possono cambiare dopo le prime prove per avere più o meno margine.

**Con il Seed2 DFM l'uscita è differenziale** (pad D4/D5 per L−/L+, D6/D7 per R+/R−). Lo stadio d'uscita diventa un amplificatore differenziale con lo stesso NE5532: OUT− va all'ingresso non invertente e OUT+ a quello invertente, così l'inversione compensa quella dello stadio d'ingresso e la fase del master resta corretta. Valori: 10 kΩ in serie a ciascun ramo (con 2,2 µF film), 47 kΩ in retroazione e 47 kΩ verso massa sul ramo non invertente, guadagno 4,7. Il datasheet dice "0 dBFS @ 1 Vrms" ma non chiarisce se sia tra i due rami o per ramo: se fosse per ramo il differenziale vale 2 Vrms e i 47 kΩ vanno portati a 22 kΩ (guadagno 2,2). Lo misuriamo sulla breadboard. Il differenziale ha un vantaggio: cancella il rumore digitale comune ai due rami.

## Relay di bypass e alimentazione

Nel rotary4 il RETURN sostituisce il master, quindi se l'effettiera è spenta o si blocca il master tace finché non spegni FX ON. Il relay evita questo caso.

- **Relay:** DPDT di segnale (Panasonic TQ2-5V o Omron G6K-2F-Y 5 V) che collega L e R del SEND direttamente al RETURN quando non è alimentato. Il firmware lo eccita solo dopo l'avvio, quando l'audio è pronto.
- **Pilotaggio:** MOSFET logic level dal pin D26 del Daisy (sulla scheda base è un TN0702N3: il 2N7000/2N7002 ha soglia fino a 3 V e con 3,3 V non è affidabile), diodo 1N4148 sulla bobina.
- **Watchdog:** se il firmware si pianta, il watchdog dell'STM32 lo riavvia e il relay ricade in bypass durante il riavvio.
- **Alimentatore:** 12 V DC esterno, 1 A, jack DC e diodo contro l'inversione di polarità.
- **Daisy:** VIN accetta da 4 a 17 V, quindi prende i 12 V direttamente.
- **Op-amp:** DC-DC isolato da 12 V a ±12 V (es. Traco TMR 3-1222, 3 W), filtro LC, 100 µF + 100 nF per ramo vicino agli NE5532.
- **5 V per relay e display:** 7805 o AMS1117-5 dai 12 V.

Il Seed2 DFM vuole almeno 6,1 V su VIN (6,5 V nello schema di riferimento Rev5) e con la sola USB il codec non funziona. Sulla breadboard servono quindi i 12 V su VIN fin da subito, la USB solo per caricare il firmware, e un alimentatore da banco ±12 V per gli op-amp; il DC-DC arriva con la PCB.

## Breadboard: controlli e mappa dei pin

Il minimo per suonare i primi effetti (Echo a tempo, Roll, tap tempo) e provare tutti i sottosistemi: 4 manopole, 1 encoder, 6 pulsanti, display, microSD e relay.

| Segnale | Pad Seed2 DFM | Pin Seed classico | Collegato a |
| --- | --- | --- | --- |
| SDMMC1 (D1–D6) | E10, E9, E8, E7, E6, E5 | 2–7 | microSD (pull-up 47 kΩ come da datasheet DFM, tranne E5) |
| Encoder A/B (D7, D8) | B6, B2 | 8, 9 | Encoder con pulsante (scelta effetto, menu) |
| Pulsante encoder (D9) | B1 | 10 | Conferma |
| TAP (D10) | B4 | 11 | Pulsante tap tempo |
| I2C1 SCL/SDA (D11, D12) | B7, B8 | 12, 13 | OLED SSD1306 128x64 (BPM, effetto, beat) |
| AUDIO IN L/R | D1, D2 | 16, 17 | Stadio d'ingresso |
| AUDIO VCOM | D3 | – | Riferimento del codec, solo condensatore verso AGND (da verificare) |
| AUDIO OUT L−/L+/R+/R− | D4, D5, D6, D7 | 18, 19 (non differenziali) | Stadio d'uscita |
| +3V3A | A5 | 21 | Alimentazione delle manopole |
| DEPTH (A0) | C7 | 22 | Manopola: intensità dello Scene FX |
| BEAT (A1) | C1 | 23 | Manopola: 1/4–2 battute |
| MIX (A2) | C5 | 24 | Manopola: dry/wet |
| RELEASE (A3) | C4 | 25 | Manopola: scelta Release FX |
| PAD 1–4 (A4–A7) | C2, C3, C6, C9 | 26–29 | Pulsanti: Roll e 3 campioni X-Pad |
| RELEASE FX (A8) | C8 | 30 | Pulsante che lancia il Release FX |
| FILTER, FLANGER (A9, A10) | E1, E2 | 31, 32 | Manopole grandi: filtro HPF/LPF e flanger |
| WAH (A11) | E4 | 35 | Manopola grande: wah |
| LED clip (D0) | D9 | 1 | LED rosso sul picco d'ingresso |
| LED beat (D27) | D10 | 34 | LED a tempo |
| Relay (D26) | E3 | 33 | Gate del MOSFET del relè |
| VIN | A1, A2 | 39 | 12 V (sul DFM almeno 6,1 V, anche in breadboard) |
| GND | A6–A10 | 20, 40 | Massa |

Sul DFM i pad C4, C5, C6, C8 e C9 (sul Seed classico i pin 24, 25, 28, 29 e 30) reggono solo 3,3 V: manopole e pulsanti sempre su +3V3, con pull-up interni. Sul DFM restano liberi D14 (B5) e D30–D32, per aggiunte future; D13 (B3) va al RES del display da 2,42" del pannello.

Il Seed2 DFM ha i pad a passo 1,27 mm (footprint `DAISY_SEED2_DFM_PTH` in [kicad/lib/DaisyKiCad](../kicad/lib/DaisyKiCad)), quindi non entra direttamente in una breadboard. Per la fase breadboard serve una piccola schedina adattatrice da 1,27 a 2,54 mm, che può essere la prima PCB del progetto. Il Seed classico invece ha 40 pin a 2,54 mm.

## Distinta componenti indicativa

Circa 110–150 € per breadboard e stadio audio su millefori. Prezzi stimati a memoria, da verificare su Mouser.

| Componente | Q.tà | Prezzo indicativo |
| --- | --- | --- |
| [Daisy Seed2 DFM 65 MB](https://daisy.audio/products/daisy-seed2-dfm) (o Daisy Seed 65 MB) | 1 | 35 $ |
| Potenziometri 10 kΩ lineari 9 mm (Alpha) | 4 | 6 € |
| Encoder con pulsante (Bourns PEC11R) | 1 | 3 € |
| Pulsanti tattili 12 mm | 6 | 3 € |
| OLED SSD1306 128x64 I2C | 1 | 8 € |
| Breakout microSD passivo | 1 | 5 € |
| NE5532 DIP-8 con zoccolo | 2 | 2 € |
| Resistenze metal film 1% (47k, 10k, 100k, 1k, 100 Ω) | 1 set | 3 € |
| Condensatori film 2,2 µF (WIMA MKS2) e C0G 100/47 pF | 4 + 4 | 6 € |
| Relay TQ2-5V o G6K-2F-Y, TN0702N3, 1N4148 | 1 set | 6 € |
| RCA da pannello | 4 | 8 € |
| DC-DC Traco TMR 3-1222, jack DC, 7805, condensatori | 1 set | 25 € |
| Alimentatore 12 V 1 A | 1 | 10 € |
| Breadboard grande, millefori, cavetti | 1 set | 15 € |

## Da verificare

- Il fondo scala del codec cambia con la revisione del Seed (WM8731, PCM3060, Seed2 DFM): da rimisurare sulla scheda comprata.
- Il datasheet non chiarisce quanto l'ingresso regga oltre 1,8 V di picco: R3 da 1 kΩ è una protezione prudente, da confermare sullo schema della revisione scelta.
- Il datasheet DFM ha qualche incoerenza (pad C1 indicato come "+3V3 output only" in tabella 3, funzione del pad AUDIO VCOM non descritta): da chiarire prima di disegnare la PCB, e lo schema ridotto Rev5 non include la pagina del codec.
- Modelli di DC-DC e relay da controllare su Mouser.

## Fonti

- [Daisy Seed datasheet v1.0.5](https://www.electrokit.com/upload/product/41020/41020659/Daisy_Seed_datasheet_v1.0.5.pdf)
- [Forum Electro-Smith: livelli di linea sul Daisy Seed](https://forum.electro-smith.com/t/not-getting-line-levels-into-out-of-daisy-seed/2495)
- [Forum Electro-Smith: specifiche I/O analogico](https://forum.electro-smith.com/t/analog-audio-io-specs/4128)
- [Daisy Seed2 DFM datasheet v1.0.12](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed2-dfm/Daisy_Seed2_DFM_v1-0-12.pdf) e [schema ridotto Rev5](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed2-dfm/ES_Daisy_Seed2_DFM_Rev5-REDUCED.pdf)
- Libreria KiCad DaisyKiCad (Electrosmith, MIT), copiata in `kicad/lib/DaisyKiCad`
- Repo rotary4-mixer, `docs/SPEC.md` e `docs/CIRCUITS.md` (livelli e loop FX)
