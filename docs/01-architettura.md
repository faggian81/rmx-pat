# Proposta architettura hardware

3 dicembre 2026

La scelta è una scheda carrier progettata da noi attorno al modulo **Electrosmith Daisy Seed**: audio 24 bit, latenza sotto 1 ms, 64 MB di RAM per echo e roll lunghi, e niente da progettare sulla parte digitale. Approvata da Enrico il 3 dicembre 2026, senza il Pi 3.

## Requisiti presi dalla RMX-1000 (senza Isolator)

Specifiche audio di riferimento ([user guide](https://manualmachine.com/pioneerdj/rmx1000/18986635-user-guide)): 48 kHz, A/D e D/A 24 bit, 20 Hz–20 kHz, THD 0,005%, S/N 102 dB in modalità SEND/RETURN (−10 dB), headroom 20 dB, I/O RCA e jack 6,35.

| Sezione | Cosa fa | Cosa chiede all'hardware |
| --- | --- | --- |
| Scene FX – Build Up | BPF Echo, Echo, Noise, Spiral Up, Reverb Up | Delay a tempo lunghi (fino a 1–2 battute), riverbero, generatore di rumore, filtri |
| Scene FX – Break Down | HPF Echo, LPF Echo, Crush Echo, Spiral Down, Reverb Down | Come sopra, più bitcrusher |
| X-Pad FX | Campioni Kick, Snare, Clap, Hi-Hat, altri da SD | 4 pad, lettore campioni, slot microSD |
| Release FX | Vinyl Brake, Echo, Back Spin | Buffer audio con lettura a velocità variabile |
| Roll | Nella RMX è dentro Isolate FX: teniamo solo Roll, Trans escluso | Buffer di almeno 1 battuta |
| BPM | AUTO BPM e QUANTIZE | Tap tempo, MIDI clock in, poi rilevamento automatico |

Il vincolo più duro è la memoria: una battuta a 70 BPM dura 3,4 s, cioè circa 1,3 MB in stereo float a 48 kHz, e un echo a 2 battute ne chiede il doppio.

Il secondo vincolo viene dal mixer rotary4: con FX ON il RETURN sostituisce il segnale (DG413 tra RETURN e diretto), quindi tutto il master passa dall'effettiera. Serve un dry a guadagno unitario e un mix wet/dry interno, e la latenza va tenuta bassa per non sfasare il master rispetto alle cuffie. Il livello interno del mixer è 0 dBu con picchi fino a +21 dBu: lo stadio d'ingresso deve attenuare prima del codec e l'uscita ridare il guadagno.

## A – Raspberry Pi 3 + scheda audio I2S (scartata)

Ottimo per provare gli effetti a costo quasi zero, debole come prodotto da palco.

- **Audio:** HAT con ADC e DAC, tipo HiFiBerry DAC+ADC Pro (24 bit / 192 kHz).
- **Latenza:** circa 5–10 ms andata e ritorno con buffer da 128 campioni, con rischio di click (xrun).
- **Potenza DSP:** più che sufficiente, memoria senza limiti pratici; BPM automatico facile (aubio).
- **Controlli:** nessun ingresso analogico, serve un ADC esterno (MCP3008).
- **Alimentazione:** 5 V / 2,5 A; avvio 20–30 s; scheda SD fragile se si stacca la corrente.
- **PCB da zero:** solo una scheda controlli.
- **Costo indicativo:** 120–150 € oltre al Pi.

## B – Daisy Seed su scheda carrier nostra (scelta)

STM32H7 a 480 MHz, 64 MB di SDRAM, codec stereo 24 bit a bordo. Versione attuale: [Seed2 DFM](https://daisy.audio/products/daisy-seed2-dfm).

- **Audio:** 24 bit a 48 kHz (fino a 96 kHz).
- **Latenza:** sotto 1 ms con blocchi da 16–48 campioni, stabile (niente sistema operativo).
- **Potenza DSP:** basta per echo, riverbero, filtri, roll e crush insieme; 64 MB = circa 2,9 minuti di audio stereo float. DaisySP ha già delay, riverbero e filtri.
- **BPM:** tap tempo e MIDI clock subito; rilevamento automatico in v2.
- **Controlli:** 12 ingressi analogici, GPIO per encoder, pad e OLED; multiplexer CD4051 se servono più manopole.
- **I/O:** microSD per i campioni, USB per firmware e MIDI.
- **PCB da zero:** carrier a 2 strati con stadio analogico, alimentazione, controlli e zoccolo per il Daisy.
- **Costo indicativo:** 170–220 €. Daisy ha alzato i prezzi nel 2026 ([avviso](https://daisy.audio/blogs/blog/daisy-fulfillment-pricing-update-2026)).

## C – Teensy 4.1 + Audio Shield (alternativa)

- **Audio:** [Audio Shield Rev D](https://www.pjrc.com/store/teensy3_audio.html), SGTL5000 a 16 bit / 44,1 kHz.
- **Latenza:** circa 3 ms.
- **Memoria:** 1 MB interno, servono chip PSRAM (8–16 MB) per roll ed echo lunghi.
- **Costo indicativo:** 150–200 €.

**ADAU1701 (SigmaDSP):** scartato, troppo poca memoria per i delay a battuta, roll, back spin e campioni.

## Confronto

| | A – Pi 3 + HAT I2S | B – Daisy Seed | C – Teensy 4.1 + shield |
| --- | --- | --- | --- |
| Audio | 24 bit, buona | 24 bit, buona | 16 bit / 44,1 kHz di serie |
| Latenza andata/ritorno | 5–10 ms, con rischio click | sotto 1 ms | circa 3 ms |
| Memoria per echo/roll | Illimitata | 64 MB | 1 MB, 8–16 MB con PSRAM |
| BPM automatico | Facile (librerie Linux) | Da scrivere, v2 | Da scrivere, v2 |
| Avvio e affidabilità live | 20–30 s, SD fragile | Istantaneo | Istantaneo |
| PCB da progettare | Solo scheda controlli | Carrier con analogica | Carrier con analogica |
| Costo indicativo | 120–150 € (Pi già tuo) | 170–220 € | 150–200 € |

Costi stimati a memoria, da verificare con una distinta vera.

## Percorso a fasi

1. **Breadboard Daisy:** manopole, pulsanti, OLED. Primi effetti: Echo a tempo, Roll, tap tempo.
2. **Carrier PCB v1:** stadio linea per send/return, relay di bypass, alimentazione, controlli definitivi, microSD.
3. **Case in PETG e firmware completo:** Scene FX, X-Pad con campioni, Release FX, MIDI clock.
4. **Versione 2:** rilevamento BPM automatico e quantize.

## Fonti

- [RMX-1000 user guide (copia)](https://manualmachine.com/pioneerdj/rmx1000/18986635-user-guide); il PDF ufficiale non era scaricabile.
- [Pagina ufficiale RMX-1000](https://www.pioneerdj.com/en/product/dj-effectors/rmx-1000/)
- [Catalogo Daisy](https://daisy.audio/collections/daisy)
- [Teensy Audio Adaptor](https://www.pjrc.com/store/teensy3_audio.html)
- Repo rotary4-mixer, `docs/SPEC.md` e `docs/CIRCUITS.md`
