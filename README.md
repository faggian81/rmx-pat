# RMX PaT

Effettiera DJ fai da te ispirata alla Pioneer RMX-1000, **senza la sezione Isolator** (c'è già nel mixer).
Si collega in send/return al loop FX del mixer [rotary4-mixer](https://github.com/faggian81/rotary4-mixer).

## Stato

- Architettura approvata (3 dicembre 2026): modulo **Electrosmith Daisy Seed2 DFM** su una scheda carrier progettata da zero.
- Scheda base v0 in KiCad: Daisy, stadio audio, relè di bypass e alimentazione, con i controlli in breadboard su cavo flat. Gerber e carrello Mouser in [fab/](fab).
- Pannello comandi e case: scatola in alluminio da Amazon (250 × 190 × 110 mm), comandi da catalogo, dime di foratura 1:1 in [fab/pannello/](fab/pannello).

## Effetti previsti

| Sezione | Effetti |
| --- | --- |
| Scene FX – Build Up | BPF Echo, Echo, Noise, Spiral Up, Reverb Up |
| Scene FX – Break Down | HPF Echo, LPF Echo, Crush Echo, Spiral Down, Reverb Down |
| X-Pad FX | Roll + campioni Kick, Clap, Hat (nella flash del Daisy, niente microSD) |
| Release FX | Vinyl Brake, Echo, Back Spin |
| FX con manopola | Filter (HPF/LPF sulla stessa manopola), Flanger, Crush (bitcrusher) |
| BPM | Tap tempo; rilevamento automatico in v2 (MIDI tolto il 4 dicembre 2026) |

Trans e Isolator sono esclusi.

## Documenti

- [docs/01-architettura.md](docs/01-architettura.md): confronto tra Pi 3, Daisy Seed, Teensy 4.1 e ADAU1701, e scelta.
- [docs/02-breadboard-stadio-audio.md](docs/02-breadboard-stadio-audio.md): piano dei livelli, stadio d'ingresso/uscita, relay di bypass, alimentazione, mappa dei pin e distinta.
- [docs/03-scheda-base.md](docs/03-scheda-base.md): scheda base v0, connettore verso la breadboard, file di produzione e come rigenerarli.
- [docs/04-pannello-e-case.md](docs/04-pannello-e-case.md): case, comandi, collegamenti a J101, lista della spesa e dime di foratura.
