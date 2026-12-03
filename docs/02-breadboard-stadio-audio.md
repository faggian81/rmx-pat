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

## Relay di bypass e alimentazione

Nel rotary4 il RETURN sostituisce il master, quindi se l'effettiera è spenta o si blocca il master tace finché non spegni FX ON. Il relay evita questo caso.

- **Relay:** DPDT di segnale (Panasonic TQ2-5V o Omron G6K-2F-Y 5 V) che collega L e R del SEND direttamente al RETURN quando non è alimentato. Il firmware lo eccita solo dopo l'avvio, quando l'audio è pronto.
- **Pilotaggio:** MOSFET 2N7002 dal pin D26 del Daisy, diodo 1N4148 sulla bobina, bobina a 5 V.
- **Watchdog:** se il firmware si pianta, il watchdog dell'STM32 lo riavvia e il relay ricade in bypass durante il riavvio.
- **Alimentatore:** 12 V DC esterno, 1 A, jack DC e diodo contro l'inversione di polarità.
- **Daisy:** VIN accetta da 4 a 17 V, quindi prende i 12 V direttamente.
- **Op-amp:** DC-DC isolato da 12 V a ±12 V (es. Traco TMR 3-1222, 3 W), filtro LC, 100 µF + 100 nF per ramo vicino agli NE5532.
- **5 V per relay e display:** 7805 o AMS1117-5 dai 12 V.

Sulla breadboard il Daisy si alimenta dalla USB e gli op-amp da un alimentatore da banco ±12 V; il DC-DC arriva con la PCB.

## Breadboard: controlli e mappa dei pin

Il minimo per suonare i primi effetti (Echo a tempo, Roll, tap tempo) e provare tutti i sottosistemi: 4 manopole, 1 encoder, 6 pulsanti, display, microSD, MIDI in e relay.

| Pin Daisy | Segnale | Collegato a |
| --- | --- | --- |
| 2–7 (D1–D6) | SDMMC1 | Breakout microSD passivo (campioni X-Pad) |
| 8, 9 (D7, D8) | Encoder A/B | Encoder con pulsante (scelta effetto, menu) |
| 10 (D9) | Pulsante encoder | Conferma |
| 11 (D10) | TAP | Pulsante tap tempo |
| 12, 13 (D11, D12) | I2C1 SCL/SDA | OLED SSD1306 128x64 (BPM, effetto, beat) |
| 15 (D14) | USART1 RX | MIDI IN (DIN 5 pin con optoisolatore 6N138), per il MIDI clock |
| 16, 17 | AUDIO IN L/R | Stadio d'ingresso |
| 18, 19 | AUDIO OUT L/R | Stadio d'uscita |
| 20, 21 | AGND, +3V3A | Massa e alimentazione delle manopole |
| 22 (A0) | DEPTH | Manopola: intensità dello Scene FX |
| 23 (A1) | BEAT | Manopola: 1/4–2 battute |
| 24 (A2) | MIX | Manopola: dry/wet |
| 25 (A3) | RELEASE | Manopola: scelta Release FX (Vinyl Brake, Echo, Back Spin) |
| 26–29 (A4–A7) | PAD 1–4 | Pulsanti: Roll e 3 campioni X-Pad |
| 30 (A8) | RELEASE FX | Pulsante che lancia il Release FX |
| 31 (A9) | LED clip | LED rosso sul picco d'ingresso |
| 32 (A10) | LED beat | LED che lampeggia a tempo |
| 33 (D26) | Relay | Gate del 2N7002 |
| 39, 40 | VIN, GND | 12 V (USB in fase breadboard) |

I pin 24, 25, 28, 29 e 30 reggono solo 3,3 V: manopole e pulsanti sempre su +3V3, con pull-up interni. Restano liberi A11, D27 e i pin 14 e 1 per aggiunte future (secondo encoder, MIDI out).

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
| MIDI IN: DIN 5 pin, 6N138, 220 Ω, 1N4148 | 1 set | 4 € |
| NE5532 DIP-8 con zoccolo | 2 | 2 € |
| Resistenze metal film 1% (47k, 10k, 100k, 1k, 100 Ω) | 1 set | 3 € |
| Condensatori film 2,2 µF (WIMA MKS2) e C0G 100/47 pF | 4 + 4 | 6 € |
| Relay TQ2-5V o G6K-2F-Y, 2N7002, 1N4148 | 1 set | 6 € |
| RCA da pannello | 4 | 8 € |
| DC-DC Traco TMR 3-1222, jack DC, 7805, condensatori | 1 set | 25 € |
| Alimentatore 12 V 1 A | 1 | 10 € |
| Breadboard grande, millefori, cavetti | 1 set | 15 € |

## Da verificare

- Il fondo scala del codec cambia con la revisione del Seed (WM8731, PCM3060, Seed2 DFM): da rimisurare sulla scheda comprata.
- Il datasheet non chiarisce quanto l'ingresso regga oltre 1,8 V di picco: R3 da 1 kΩ è una protezione prudente, da confermare sullo schema della revisione scelta.
- Il pinout del Seed2 DFM va confrontato con quello del Seed classico prima di cablare.
- Modelli di DC-DC e relay da controllare su Mouser.

## Fonti

- [Daisy Seed datasheet v1.0.5](https://www.electrokit.com/upload/product/41020/41020659/Daisy_Seed_datasheet_v1.0.5.pdf)
- [Forum Electro-Smith: livelli di linea sul Daisy Seed](https://forum.electro-smith.com/t/not-getting-line-levels-into-out-of-daisy-seed/2495)
- [Forum Electro-Smith: specifiche I/O analogico](https://forum.electro-smith.com/t/analog-audio-io-specs/4128)
- Repo rotary4-mixer, `docs/SPEC.md` e `docs/CIRCUITS.md` (livelli e loop FX)
