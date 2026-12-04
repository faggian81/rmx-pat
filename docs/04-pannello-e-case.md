# 04 · Pannello comandi e case

Pannello comandi fatto solo con parti da catalogo (Amazon, Mouser) e un case in alluminio già pronto, così non serve la stampa 3D. Si fora con trapano e punta a gradini usando le dime 1:1 in [`fab/pannello/`](../fab/pannello).

![Pannello superiore](img/pannello-superiore.png)

La disposizione è quella del simulatore: display, encoder Scene FX e TAP in alto, le quattro manopole al centro, i pad X-Pad e Release FX davanti a te.

## Case: chassis Hammond 1444-24 con fondo 1434-22

Scatola piatta in alluminio naturale, **305 × 203 mm, alta 76 mm**. Il piano superiore e i quattro fianchi sono un pezzo unico (lamiera piegata e saldata a punti), il fondo è aperto e si chiude con la piastra **1434-22** avvitata da sotto. Si lavora comodi: il piano si fora da fuori con lo chassis capovolto sul tavolo e tutto si monta dal fondo.

| Pezzo | Codice | Prezzo indicativo (dicembre 2026) |
|---|---|---|
| Chassis 305 × 203 × 76 mm, alluminio 1,3 mm | Hammond **1444-24** (Mouser 546-1444-24) | 39,69 € + IVA |
| Piastra di fondo in alluminio | Hammond **1434-22** (Mouser 546-1434-22) | 16,66 € + IVA |
| 4 viti autofilettanti per la piastra (non incluse) | n. 6 o 3,5 mm, lunghe 6–10 mm, da ferramenta | 1–2 € |

Costa circa 8 € più del case inclinato (56,35 € contro 48,06 €, prezzi Mouser senza IVA del 4 dicembre 2026), ma è più largo (305 mm, quasi come i 32 cm della RMX-1000) e alto ovunque 76 mm, quindi sotto il pannello c'è posto per tutto. È di alluminio grezzo: si può lasciare così, verniciare a spruzzo prima di forare, oppure coprire con il pannello in PCB nera descritto in fondo.

Esiste anche in versione più bassa, **1444-22** (alta 51 mm, stessa piastra 1434-22): entra lo stesso, ma la scheda base va messa sotto la fila alta dei comandi e non sotto i pad.

### Misure da controllare prima di forare

Le misure vengono dal catalogo Hammond (12 × 8 × 3 pollici). Quando arriva lo chassis, misura il piano con il calibro e, se serve, correggi `PANEL_W` e `PANEL_L` in [`tools/panel.py`](../tools/panel.py) e rigenera (vedi in fondo): i fori restano centrati. Lo script tiene tutti i fori ad almeno 12 mm dai bordi, perché sotto il bordo ci sono i fianchi piegati.

## Comandi

| Comando | Parte consigliata | Foro | Q.tà | Dove |
|---|---|---|---|---|
| Pad ROLL, KICK, CLAP, HAT, RELEASE FX | Sanwa **OBSF-30** a scatto (arancione, 3 azzurri, rosso) | Ø 30 mm | 5 | Amazon ("Sanwa OBSF-30"), negozi arcade |
| TAP | Sanwa **OBSF-24** bianco | Ø 24 mm | 1 | Amazon ("Sanwa OBSF-24") |
| Scene FX (ruota + premi) | Encoder con pulsante, 24 scatti, albero 6 mm a D lungo 20 mm, filetto M7: Bourns **PEC11R-4220F-S0024** o EC11 da pannello | Ø 7,5 mm | 1 | Mouser (codice produttore), Amazon ("encoder EC11 20mm pulsante") |
| DEPTH, BEAT, MIX, RELEASE | Potenziometro 16 mm **B10K lineare**, albero 6 mm, filetto M7 | Ø 7,5 mm | 4 | Amazon ("potenziometro B10K 16mm") |
| Manopola Scene FX | Manopola alluminio Ø 35–40 mm per albero 6 mm | | 1 | Amazon |
| Manopole piccole | Manopola Ø 20 mm per albero 6 mm, con indice | | 4 | Amazon |
| LED CLIP e BEAT | LED 5 mm rosso e verde con portaLED cromato | Ø 8 mm | 2 | Amazon ("portaled 5mm cromato") |
| Display | OLED **2,42"** SSD1309 128×64, I2C/SPI, 7 pin, bianco | finestra 57 × 29 mm | 1 | Amazon, AliExpress, Waveshare ("OLED 2.42 SSD1309") |

Note sui comandi:

- **Sanwa invece dei pulsanti arcade generici.** Gli OBSF hanno corsa corta e sono silenziosi, vicini ai pad delle effettiere. Quelli generici da 30 mm hanno il microinterruttore più lungo (fino a 40 mm sotto il pannello), mentre gli OBSF-30 stanno sui 30–33 mm. Nello chassis alto 76 mm lo spazio non è un problema.
- **Spessore pannello.** Gli OBSF a scatto sono dichiarati per pannelli da 2 a 5 mm: sul piano da 1,3 mm entrano ma possono avere un po' di gioco. Se ballano, una goccia di colla a caldo o una rondella in gomma da dietro risolve.
- **Potenziometri:** il dentino antirotazione si spezza con una pinza, oppure fai un foro da 3 mm a 7,8 mm dal centro.
- **Pad illuminati** (come sulla RMX): possibili più avanti con i pulsanti arcade a LED. Servono 5 uscite (sul connettore ne restano esattamente 5 libere) e un ULN2003 per pilotarli. Per la prima versione meglio quelli normali: i fori sono gli stessi.
- **Display da 2,42".** Stessi 128 × 64 punti del modello da 0,96", ma con una superficie circa 6 volte più grande (55 × 27,5 mm): BPM e nome dell'effetto si leggono da lontano, come sulla RMX. Costa circa 10–15 € contro i 5–6 € del piccolo. Il controller SSD1309 accetta gli stessi comandi dell'SSD1306, quindi il firmware cambia poco. Da sapere:
  - Quasi tutti arrivano impostati in **SPI**: per l'I2C si spostano una o due resistenze da 0 Ω sul retro del modulo, come indicato dal venditore (le serigrafie cambiano da modello a modello). L'SPI non si può usare perché i suoi pin sono occupati dall'encoder.
  - Ha il pin **RES** da pilotare all'accensione: va su D13 (pin 25 di J101).
  - La scheda del modulo misura 61,5 × 39,5 mm (Waveshare) o fino a 71 × 43,5 mm (modelli generici): dietro al pannello c'è posto in entrambi i casi.
- **Finestra del display:** fai 4 fori da 3 mm negli angoli, unisci con il seghetto da traforo e rifinisci con la lima. Il modulo si fissa da dietro con biadesivo spesso e una goccia di colla a caldo sui bordi (non sul vetro), centrando la parte attiva nella finestra.

## Retro

![Retro visto da fuori](img/pannello-posteriore.png)

| Presa | Parte | Foro | Q.tà |
|---|---|---|---|
| SEND IN L/R, RETURN OUT L/R | RCA femmina da pannello **isolata** (con rondelle in plastica), dorata, filetto 3/8" | Ø 10 mm | 4 |
| MIDI IN | DIN 5 poli femmina da pannello | Ø 15,5 mm + 2 viti | 1 |
| 12 V | è la presa J901 della scheda, che sporge dal bordo | Ø 8 mm | – |
| USB | prolunga USB da pannello con spina adatta al modulo Daisy | 13 × 7 mm (dipende dal modello) | 1 |

- **RCA isolate**: la massa audio non deve toccare il case in quattro punti diversi, altrimenti rischi un anello di massa con il mixer. Il case va a massa **in un solo punto**: un capocorda sotto il distanziale della scheda più vicino alla presa 12 V.
- **Foro 12 V**: dipende da dove monti la scheda e dai distanziali, quindi la dima ne indica solo la posizione di massima. Monta la scheda, appoggiala al retro e segna il centro della presa.
- **USB**: controlla che connettore ha il tuo modulo prima di comprare la prolunga. Se preferisci, si può anche lasciare dentro e togliere il fondo per caricare il firmware.

## Dentro il case

- **Scheda base** fissata alla piastra di fondo nell'angolo dietro a destra, su 4 distanziali M3 da 10 mm, con il lato della presa 12 V (bordo destro della scheda) contro il retro. Tra scheda e pannello restano circa 40 mm, sotto il TAP e la manopola RELEASE.
- **Comandi sul piano, elettronica sul fondo.** Pulsanti, manopole e display restano fissati al piano; la scheda base e quella di smistamento stanno sulla piastra di fondo. Lascia i fili lunghi abbastanza (15–20 cm) da poter appoggiare il fondo di fianco allo chassis quando lo apri.
- **Scheda di smistamento comandi** su millefori, fissata alla base sul lato sinistro: un connettore box IDC 2x20 (lo stesso della scheda) collegato a J101 con il cavo flat, le due resistenze dei LED, il circuito MIDI IN con il 6N138 e i fili verso i comandi. Il modo più comodo è un **kit "T-Cobbler" GPIO 40 pin con cavo flat** (Amazon, per Raspberry Pi) saldato su una millefori 7 × 9 cm: la numerazione dei pin del Pi è la stessa di J101, ignora solo le scritte GPIO stampate.
- **Cavo flat**: sotto i 15 cm, come detto in [03-scheda-base.md](03-scheda-base.md), perché ci passano anche le linee della microSD.
- **Cavi audio** dai connettori JST XH J201/J301 della scheda alle RCA: cavetto schermato, schermo collegato solo dal lato scheda.

### Collegamenti dal connettore J101

Pulsanti ed encoder chiudono verso massa (il firmware attiva i pull-up interni). Dei pulsanti Sanwa usa i contatti COM e NO. I potenziometri hanno un estremo a +3.3VA, l'altro a massa e il centrale all'ingresso.

| Pin J101 | Segnale | Va a |
|---|---|---|
| 1 | +3.3VA | Estremo destro dei 4 potenziometri |
| 2 | +3V3 | VCC del display OLED, pull-up del 6N138 |
| 3 · 4 · 5 · 6 | A0 · A1 · A2 · A3 | Centrale di DEPTH · BEAT · MIX · RELEASE |
| 7 · 8 · 9 · 10 | A4 · A5 · A6 · A7 | Pad ROLL · KICK · CLAP · HAT |
| 13 | A8 | Pad RELEASE FX |
| 14 | A9 | LED CLIP (anodo, tramite 220 Ω) |
| 15 | A10 | LED BEAT (anodo, tramite 220 Ω) |
| 17 · 18 | D7 · D8 | Encoder A · B |
| 19 | D9 | Pulsante dell'encoder |
| 20 | D10 | TAP |
| 23 · 24 | D11 · D12 | OLED SCL · SDA |
| 26 | D14 | Uscita del 6N138 (MIDI IN) |
| 11, 12, 21, 22, 31, 32, 40 | GND | Estremo sinistro dei potenziometri, comune di encoder e pulsanti, catodi dei LED, GND del display |
| 25 | D13 | RES del display OLED |
| 16, 27–30 | A11, D0, D27, D31, D32 | Liberi: pad illuminati o comandi futuri |

## Lista della spesa

Prezzi indicativi Amazon Italia e Mouser, da verificare al momento dell'ordine.

| Cosa | Q.tà | Circa |
|---|---|---|
| Chassis Hammond 1444-24 + fondo 1434-22 (Mouser, IVA inclusa) | 1 | 69 € |
| Sanwa OBSF-30 (1 arancione, 3 azzurri, 1 rosso) | 5 | 15–20 € |
| Sanwa OBSF-24 bianco | 1 | 3 € |
| Encoder con pulsante PEC11R o EC11 | 1 | 3 € |
| Potenziometri B10K lineari 16 mm (confezione) | 4 | 8 € |
| Manopole (1 grande, 4 piccole) | 5 | 12 € |
| LED 5 mm con portaLED cromati | 2 | 5 € |
| OLED 2,42" SSD1309 | 1 | 10–15 € |
| RCA da pannello isolate (confezione da 4) | 1 | 8 € |
| DIN 5 poli da pannello | 1 | 3 € |
| Prolunga USB da pannello | 1 | 8 € |
| Kit T-Cobbler 40 pin con cavo flat, millefori | 1 | 10 € |
| Distanziali M3 in ottone (kit) | 1 | 10 € |
| Cavetto schermato, capicorda faston 4,8 mm per i Sanwa, guaina | 1 set | 10 € |
| Punta a gradini 4–32 mm (se non ce l'hai) | 1 | 15 € |

Totale circa **200 €** IVA inclusa (Amazon 120 €, Mouser 77 €), esclusi scheda base e alimentatore. Ordinando Mouser insieme alla scheda base la spedizione è gratuita.

## Carrelli pronti

- **Mouser:** [`fab/pannello/mouser-pannello.csv`](../fab/pannello/mouser-pannello.csv). Su mouser.it, *BOM Tool > Carica*, come per la scheda base: case, encoder, connettore box 2x20 e componenti del MIDI IN. Conviene unirlo al carrello della scheda per una sola spedizione.
- **Amazon:** [`fab/pannello/amazon-pannello.md`](../fab/pannello/amazon-pannello.md), i prodotti scelti con i prezzi. Il cavo flat femmina-femmina da 40 poli su Amazon si trova solo da 20 cm circa: va bene, ma se la microSD dà errori si abbassa il clock SD nel firmware.

## Come forare

1. Stampa le dime [`dima-superiore.pdf`](../fab/pannello/dima-superiore.pdf) e [`dima-posteriore.pdf`](../fab/pannello/dima-posteriore.pdf) al **100%** e controlla la riga da 100 mm con un righello.
2. Ogni dima è su **due fogli A4**: ritagliali e sovrapponili lungo la riga azzurra tratteggiata, controllando che i fori nella striscia comune coincidano. Proteggi il piano con nastro di carta e incolla la dima allineando il rettangolo tratteggiato agli spigoli.
3. Segna i centri con il bulino, fai un foro pilota da 3 mm, poi allarga con la punta a gradini. Per i 30 mm la punta a gradini di solito si ferma a 32: va benissimo, oppure usa una fresa a tazza da 30.
4. Sbava con una punta più grande girata a mano o una lima tonda.

Se preferisci non forare: i file DXF in [`fab/pannello/`](../fab/pannello) (fori e contorno, in mm) vanno bene per un servizio di taglio laser o CNC dell'alluminio. In quel caso si possono anche far incidere le scritte.

## Prossimo passo possibile: pannello in PCB

Le scritte si possono avere senza stampa né serigrafia fatta in casa ordinando il pannello come **PCB nera da 1,6 mm con scritte bianche** (JLCPCB, PCBWay): costa pochi euro, ha i fori precisi e si appoggia sul piano dello chassis, fissato dagli stessi dadi di manopole e prese. Il pannello da 305 × 203 mm sta sotto i limiti di JLCPCB e PCBWay. Copre anche l'alluminio grezzo.

## Rigenerare i file

```bash
python3 tools/panel.py        # SVG, DXF e controllo di distanze, margini e spazio sotto il pannello
node tools/panel_render.js    # anteprime PNG e dime PDF 1:1 (serve Playwright)
```

Le posizioni dei fori sono nella tabella `TOP` (pannello superiore) e `REAR` (retro) in cima a `tools/panel.py`.

## Fonti

- Hammond serie 1444 e piastre 1434 (misure, spessori; le viti Hammond 1421J6 costano 7,53 € su Mouser, meglio quelle da ferramenta): [hammfg.com](https://www.hammfg.com/electronics/small-case/chassis/1444)
- Prezzi: [Octopart 1444-24](https://octopart.com/part/hammond/1444-24), [Octopart 1434-22](https://octopart.com/part/hammond/1434-22)
- OLED 2,42": [Waveshare](https://www.waveshare.com/2.42inch-oled-module.htm), [OpenELAB](https://openelab.io/it/products/openelab-2-42-inch-oled)
- Sanwa OBSF-30: [Paradise Arcade](https://paradisearcadeshop.com/collections/sanwa/products/sanwa-obsf-30-snap-in-button-blue), [The Pi Hut](https://thepihut.com/collections/raspberry-pi-arcade/products/official-sanwa-arcade-button)
