# RMX PaT

Effettiera DJ fai da te ispirata alla Pioneer RMX-1000, **senza la sezione Isolator** (c'è già nel mixer).
Si collega in send/return al loop FX del mixer [rotary4-mixer](https://github.com/faggian81/rotary4-mixer).

## Stato

- Architettura approvata (3 dicembre 2026): modulo **Electrosmith Daisy Seed** su una scheda carrier progettata da zero.
- Prossimo passo: breadboard con Daisy, controlli e stadio audio d'ingresso/uscita su millefori.

## Effetti previsti

| Sezione | Effetti |
| --- | --- |
| Scene FX – Build Up | BPF Echo, Echo, Noise, Spiral Up, Reverb Up |
| Scene FX – Break Down | HPF Echo, LPF Echo, Crush Echo, Spiral Down, Reverb Down |
| X-Pad FX | Roll + campioni (Kick, Snare, Clap, Hi-Hat, altri da microSD) |
| Release FX | Vinyl Brake, Echo, Back Spin |
| BPM | Tap tempo e MIDI clock; rilevamento automatico in v2 |

Trans e Isolator sono esclusi.

## Documenti

- [docs/01-architettura.md](docs/01-architettura.md): confronto tra Pi 3, Daisy Seed, Teensy 4.1 e ADAU1701, e scelta.
- [docs/02-breadboard-stadio-audio.md](docs/02-breadboard-stadio-audio.md): piano dei livelli, stadio d'ingresso/uscita, relay di bypass, alimentazione, mappa dei pin e distinta.
