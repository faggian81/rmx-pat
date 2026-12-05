# 03 · Scheda base v0

Prima PCB del progetto: porta il Daisy Seed2 DFM, lo stadio audio d'ingresso e d'uscita, il relè di bypass e l'alimentazione. I controlli (manopole, pulsanti, encoder, display) restano in breadboard e arrivano tramite un cavo flat a 40 poli. Lo scopo è provare suono, livelli e firmware prima di disegnare il pannello definitivo.

![PCB v0, rame e serigrafia](img/pcb-v0-rame.png)

## Cosa c'è sulla scheda

| Blocco | Componenti | Note |
|---|---|---|
| Daisy | U101 Seed2 DFM su 5 femmine 2x5 a passo 1,27 mm | USB del modulo sul bordo destro, raggiungibile per caricare il firmware |
| Ingresso (FX SEND IN) | J201 JST XH 3 poli, U201 NE5532 | Invertente, guadagno −13,4 dB: 0 dBu dal mixer arriva a circa −15,6 dBFS, il codec va a fondo scala (1 Vrms) con +15,6 dBu |
| Uscita (FX RETURN OUT) | J301 JST XH 3 poli, U301 NE5532 | Ricevitore differenziale sulle uscite bilanciate del codec, +13,4 dB: anello a guadagno unitario e fase conservata |
| Bypass | K401 Omron G6K-2P (DPDT), Q401 TN0702N3, D401 | A riposo SEND passa diretto su RETURN (anche a scheda spenta). Il firmware eccita il relè con D26 (pad E3) |
| Alimentazione | J901 JST XH 2 poli verso la presa 12 V del retro, D901 1N5819, U901 TRACO TMA 1212D, FB901/FB902 | 12 V in ingresso; ±12 V isolati per gli operazionali; VIN del Daisy dal 12 V |
| Controlli | J101 box IDC 2x20 | Tutti i GPIO liberi verso la breadboard o la scheda di smistamento |

Scheda 100 × 100 mm, 2 strati, 4 fori M3, tutti componenti passanti. Piani di massa su entrambi i lati.

I connettori audio sono JST XH: dalla scheda partono due cavetti a 3 fili (L, R, massa) verso le prese del pannello (RCA o jack, come preferisci per il send/return del mixer). Così le prese restano sul pannello e la scheda può stare ovunque nel contenitore.

## Alimentatore

Alimentatore da 12 V continui, **centrale positivo**, almeno 500 mA (consumo stimato 300 mA). Il diodo D901 protegge dall'inversione di polarità. Il VIN del Daisy riceve circa 11,6 V: il codec del Seed2 DFM ha bisogno di almeno 6,1 V su VIN, quindi **con la sola USB il Daisy si accende ma non suona**. Per il firmware va bene la USB, per l'audio serve il 12 V.

La presa dell'alimentatore non è sulla scheda: è una **presa DC 5,5 × 2,1 mm da pannello** sul retro del case, collegata a J901 con due fili (pin 1 = +12 V, contrassegnato dal quadrato sulla serigrafia; pin 2 = massa). Così la spina entra sempre fino in fondo e la scheda può stare dove vuoi.

## Connettore J101 verso la breadboard

Pin 1 è segnato con il triangolo sulla serigrafia. Ogni 8 segnali c'è una coppia di masse, per tenere pulito il cavo flat.

| Pin | Segnale | Pin | Segnale |
|---|---|---|---|
| 1 | +3.3VA (riferimento manopole) | 2 | +3V3 |
| 3 | D15 / A0 | 4 | D16 / A1 |
| 5 | D17 / A2 | 6 | D18 / A3 |
| 7 | D19 / A4 | 8 | D20 / A5 |
| 9 | D21 / A6 | 10 | D22 / A7 |
| 11 | GND | 12 | GND |
| 13 | D23 / A8 | 14 | D24 / A9 |
| 15 | D25 / A10 | 16 | D28 / A11 |
| 17 | D7 | 18 | D8 |
| 19 | D9 | 20 | D10 |
| 21 | GND | 22 | GND |
| 23 | D11 (I2C SCL) | 24 | D12 (I2C SDA) |
| 25 | D13 (RES display) | 26 | D14 (libero) |
| 27 | D0 | 28 | D27 |
| 29 | D31 | 30 | D32 |
| 31 | GND | 32 | GND |
| 33 | D1 (libero) | 34 | D2 (libero) |
| 35 | D3 (libero) | 36 | D4 (libero) |
| 37 | D5 (libero) | 38 | D6 (libero) |
| 39 | +3V3 | 40 | GND |

Le funzioni dei singoli pin (quale manopola su quale ingresso) sono in [02-breadboard-stadio-audio.md](02-breadboard-stadio-audio.md). D26 non è sul connettore perché comanda il relè sulla scheda. D29 e D30 sono la USB del modulo.

Attenzione: i pad C4, C5, C6, C8 e C9 del DFM (D18, D17, D21, D23, D22) reggono solo 3,3 V. Nessun segnale a 5 V sul connettore.

## Da sapere prima di montare

- **AUDIO VCOM (pad D3) non è collegato**, come da datasheet quando gli ingressi sono accoppiati in alternata.
- **Livello d'uscita da misurare.** Il guadagno dell'uscita (R302, R304, R308, R310 da 47k) presume 0,5 Vrms per ciascun ramo bilanciato del codec a fondo scala. Se misuri 1 Vrms per ramo, cambia queste quattro resistenze in 22k per tornare a guadagno unitario.
- **Niente microSD** (scelta del 5 dicembre 2026). I campioni di KICK, CLAP e HAT stanno nella flash QSPI del Daisy e si caricano insieme al firmware. Le linee D1–D6, che prima erano della microSD, sono GPIO liberi senza pull-up: vanno bene per i LED dei pad illuminati (5 uscite) tramite un ULN2003.
- **Zoccoli.** Il Daisy si innesta sulle 5 femmine 2x5 (Amphenol 20021311-00010T4LF, indicate dal datasheet: il modulo arriva con i maschi già montati). Gli NE5532 vanno su zoccolo, così si possono provare altri operazionali.
- **MOSFET del relè.** Q401 è un TN0702N3 (Microchip), che conduce pieno già con 1–1,5 V sul gate. Il 2N7000 della prima versione ha una soglia che arriva a 3,0 V: con i 3,3 V del Daisy alcuni esemplari non riescono a eccitare il relè. Stessa piedinatura, stesso footprint.
- **Sbroglio automatico.** Le piste sono fatte da Freerouting e chiuse dove serve da `tools/maze.py`. Per una scheda di prova va bene; nella v1 col pannello conviene rifinire a mano i percorsi audio.

## Controlli fatti

- Netlist: guadagno dell'anello 0,00 dB con fase −0,7° (`tools/netlist.py`).
- Schema e netlist coincidono: 64 componenti, 230 pin (`tools/verify_net.py`).
- DRC in KiCad 7.0.11 dopo la rigenerazione del 5 dicembre 2026 (senza microSD, J901 a 2 poli): 0 errori, 0 collegamenti mancanti, 0 via pendenti. In KiCad 10 restano solo gli avvisi "l'impronta non corrisponde alla libreria" per i footprint passanti, perché la scheda è generata con le librerie di KiCad 7 (le piazzole sono le stesse, si possono ignorare). Lo sbroglio usa Freerouting 2.0.1: con la 2.1.0 il file SES esce incompleto.
- ERC in KiCad 10.0.8 (`kicad-cli sch erc`): la prima prova ha trovato due errori, entrambi corretti. I due pin 3V3_D del Daisy erano due uscite di alimentazione unite (ora il secondo è passivo). Il PWR_FLAG sulla massa era di troppo, perché la massa la fornisce già il pin Com del TMA 1212D. I simboli del TMA 1212D e del relè G6K-2, che in KiCad 10 non ci sono più, sono copiati in `kicad/rmx.kicad_sym`.

## File di produzione

Tutto in [`fab/`](../fab):

| File | Uso |
|---|---|
| `rmx-pat-gerber.zip` | Gerber e forature da caricare su JLCPCB, PCBWay o simili: 2 strati, 1,6 mm, 100 × 100 mm |
| `mouser-bom.csv` | Carrello Mouser: su mouser.it, *BOM Tool > Carica*, abbina le righe dal codice produttore |
| `bom.csv` | Distinta completa, con il Daisy Seed2 DFM da comprare su daisy.audio |
| `rmx-pat-schema.pdf` | Schema elettrico |
| `rmx-pat-pcb-top.pdf`, `rmx-pat-pcb-bottom.pdf` | Lati della PCB in scala 1:1, utili per controllare gli ingombri dei componenti stampando |

Nel carrello Mouser ci sono le quantità per una scheda più qualche scorta sui passivi. I codici sono codici produttore: il BOM Tool di Mouser ti segnala eventuali righe non disponibili e propone alternative. Il passo dei condensatori è controllato sui datasheet: i ceramici TDK FG28 hanno passo 5 mm e corpo 4,0 × 2,5 mm. Il film da 2,2 µF è il TDK B32529D0225J000 (passo 5 mm, 7,8 × 7,8 × 13 mm, in produzione): il WIMA MKS2C042201K00KSSD della prima versione è fuori produzione. Il footprint è largo 8,5 mm, quindi va bene anche un WIMA MKS2 da 2,2 µF 63 V (7,2 × 7,2 mm) se lo trovi.

Fuori dal carrello: il Daisy Seed2 DFM (daisy.audio), l'alimentatore 12 V, la presa DC da pannello (nel carrello Amazon del pannello), il cavo flat a 40 poli con due connettori IDC e un adattatore da breadboard a 40 poli.

## Come rigenerare

Lo schema e la PCB si generano da `tools/netlist.py`, che è l'unica fonte. Non modificare a mano `.kicad_sch` o `.kicad_pcb`: le modifiche vanno nella netlist e poi si rigenera.

```sh
FREEROUTING=/percorso/freerouting.jar JAVA=/percorso/java tools/build.sh
```

Servono KiCad 7 o successivo (moduli Python `pcbnew` e `kicad-cli`), Java 21 o più recente e Freerouting 2.0.1 (la 2.1.0 scrive un SES incompleto). I file sono scritti in formato KiCad 7 e si aprono senza problemi in KiCad 10, che al salvataggio li converte al formato nuovo.

| Script | Cosa fa |
|---|---|
| `tools/kicad7lib.py` | Simbolo e footprint del Seed2 DFM dalla libreria Electrosmith (formato KiCad 9) in formato KiCad 7 |
| `tools/netlist.py` | Componenti, collegamenti e controllo dei guadagni |
| `tools/gen_sch.py` | Schema elettrico |
| `tools/verify_net.py` | Confronto tra netlist esportata da KiCad e `netlist.py` |
| `tools/gen_pcb.py` | Piazzamento, importazione delle piste, piani di massa, serigrafia, DRC |
| `tools/maze.py` | Chiude i pochi collegamenti che Freerouting lascia aperti |
| `tools/bom.py` | Distinta e carrello Mouser |
| `tools/render_pcb.sh` | Anteprima PNG della PCB |
