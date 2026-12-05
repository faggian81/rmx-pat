# Simulatore del pannello

Prototipo 0.1 dell'interfaccia e delle funzioni di RMX PaT, eseguito nel browser con la Web Audio API.

- Versione online (artifact privato): https://claude.ai/artifact/GN2pUD7XabAhe1m2rp1nfC
- `index.html`: pagina completa, si apre direttamente nel browser.
- `rmx-pat-sim.html`: sorgente pubblicato come artifact (stesso contenuto, senza `<html>`/`<body>`).

Il blocco `<script id="dsp">` contiene il motore audio (`RmxDsp`): elabora un campione alla volta come farà il firmware del Daisy, quindi è la base da portare in C++ (DaisySP).

## Controlli simulati

Seguono la mappa dei pin in [docs/02-breadboard-stadio-audio.md](../docs/02-breadboard-stadio-audio.md): OLED 128x64, encoder con pulsante (scelta Scene FX, push = ON/OFF), TAP, manopole DEPTH / BEAT / MIX / RELEASE, pad 1 = Roll, pad 2–4 = X-Pad, pulsante RELEASE FX.

Dalla versione 0.2 ci sono anche le tre manopole grandi FILTER (LPF a sinistra, HPF a destra, spento al centro), FLANGER (a tempo, un giro ogni 2 battute) e, dalla 0.3, CRUSH al posto del WAH (bit da 16 a 4 e campionamento fino a circa 2 kHz), con le stesse mappe di `firmware/src/knob_fx.h`. Il MIDI IN non c'è più.

## Decisioni

- Scene FX acceso premendo l'encoder, senza tasto FX ON separato (confermato da Enrico).
- Roll a tempo: parte dall'ultimo punto di griglia (BEAT, max 1 battito) recuperato dal buffer (richiesto da Enrico).

## Ipotesi aperte

Elencate in fondo alla pagina: significato di MIX, coda dell'eco allo spegnimento, 8 valori di BEAT condivisi, X-Pad dentro lo Scene FX, durata dei Release FX, BPM stimato.
