# Firmware RMX PaT (Daisy Seed2 DFM)

Versione 0.1: lo scheletro su cui crescono gli effetti. Compila con libDaisy e DaisySP (sottomoduli in `lib/`, versioni fissate) e occupa circa 103 KB dei 128 KB di flash interna.

## Cosa fa già

| Parte | Comportamento |
|---|---|
| Relè di bypass | All'accensione resta in bypass (SEND diretto su RETURN). Dopo 300 ms di audio funzionante il firmware lo eccita e il segnale passa dal Daisy. |
| Watchdog | Se il programma si blocca per più di 0,5 s il chip si riavvia e il relè ricade subito in bypass: il mixer non resta muto. |
| FILTER | Manopola al centro (45–55 %) spento; a sinistra passa-basso da 15 kHz a 120 Hz, a destra passa-alto da 20 Hz a 6 kHz. |
| FLANGER | Manopola a zero spento; girando aumentano profondità e feedback. L'oscillazione fa un giro ogni 2 battute. |
| CRUSH | Manopola a zero spento; girando calano i bit (da 16 a 4) e la frequenza di campionamento (fino a circa 2 kHz). Ha preso il posto del WAH, troppo simile al FILTER. |
| TAP | Media degli ultimi 4 tocchi, da 60 a 200 BPM. Ogni tocco rimette in fase la battuta. |
| LED BEAT / CLIP | BEAT lampeggia a ogni battito; CLIP si accende 100 ms quando l'ingresso supera −1 dBFS. |
| Display | BPM, Scene FX scelto con l'encoder (premi per ON/OFF, per ora solo sul display), effetti a manopola accesi e pad premuti, utile per collaudare i fili. |

## Da fare

Scene FX, Roll, X-Pad (KICK, CLAP, HAT con i campioni nella flash QSPI), Release FX, MIX, DEPTH, BEAT e RELEASE. Il riferimento è il motore del simulatore in `sim/`.

## Compilare e caricare

Serve la toolchain ARM (`gcc-arm-none-eabi`, su Zorin: `sudo apt install gcc-arm-none-eabi make dfu-util`).

```sh
cd firmware
git submodule update --init --recursive
make -C lib/libDaisy && make -C lib/DaisySP   # solo la prima volta
make
```

Per caricare: collega la USB del Daisy, tieni premuto **BOOT**, premi e rilascia **RESET**, rilascia BOOT, poi `make program-dfu`. Per l'audio serve anche il 12 V: con la sola USB il codec del DFM non funziona.

## File

| File | Contenuto |
|---|---|
| `src/pins.h` | Mappa dei pin, uguale alla tabella di J101 in `docs/03` e `docs/04` |
| `src/main.cpp` | Avvio, callback audio, comandi, display |
| `src/knob_fx.h` | FILTER, FLANGER e CRUSH |
| `src/tempo.h` | Tap tempo e fase della battuta |
| `src/watchdog.h` | Watchdog IWDG1 |
