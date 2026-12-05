# 04 · Pannello comandi e case

Pannello comandi fatto solo con parti da catalogo, tutte su Amazon, e un case in alluminio già pronto, così non serve la stampa 3D. Si fora con trapano e punta a gradini usando le dime 1:1 in [`fab/pannello/`](../fab/pannello).

![Pannello superiore](img/pannello-superiore.png)

Il layout è a righe orizzontali, con il selettore degli effetti a destra (scelta di Enrico del 5 dicembre 2026):

- **riga alta:** display, LED CLIP e BEAT, MIX e TAP;
- **riga centrale:** tre manopole grandi per gli effetti principali, **FILTER** (LPF a sinistra, HPF a destra, spento al centro, come sui mixer Pioneer), **FLANGER** e **CRUSH** (bitcrusher: riduce bit e frequenza di campionamento, a zero, tutto a sinistra, è spento);
- **riga bassa, davanti a te:** i pad ROLL, KICK, CLAP e HAT, la manopola RELEASE e il pad RELEASE FX;
- **colonna destra, dentro una cornice:** l'encoder SCENE FX che sceglie l'effetto, con sotto DEPTH e BEAT che lo regolano.

## Case: scatola in alluminio da Amazon, 25 × 19 × 11 cm

Scatola per elettronica blu **"Scatola Elettrica Blu in Alluminio 25x19x11 CM"** ([Amazon B0HJWBLZPZ](https://www.amazon.it/dp/B0HJWBLZPZ)), **36,49 € IVA inclusa con spedizione gratuita** (prezzo del 4 dicembre 2026). È il modello più economico trovato con un piano largo abbastanza per i comandi: costa circa 30 € meno dello chassis Hammond 1444-24 con il suo fondo, comprati su Mouser.

Com'è fatta, secondo la scheda prodotto: coperchio superiore a U in lamiera di ferro verniciata con fessure di aerazione sui fianchi, frontale e retro in alluminio, fondo separato, tutto avvitato. Si apre togliendo le viti del coperchio, che diventa il pannello comandi; il retro in alluminio porta le prese.

- **Piano comandi 250 × 190 mm**, un po' più stretto dei 32 cm della RMX-1000 ma con la stessa disposizione. **Altezza 110 mm**: sotto il pannello restano circa 106 mm, quindi c'è posto per pulsanti, display e scheda senza problemi.
- **Ferro, non alluminio**, sul coperchio: si fora lo stesso con la punta a gradini, ma va piano, con poche gocce d'olio e senza premere troppo. Si può verniciare o coprire con il pannello in PCB descritto in fondo.
- **Fessure laterali**: tienile libere da cavi audio e dal cavo flat, non servono altro.

### Misure da controllare prima di forare

Il venditore non dà un disegno quotato, solo le misure esterne 25 × 19 × 11 cm. Lo script assume che il piano sia **250 mm di larghezza per 190 mm di profondità** e che il retro sia **250 × 110 mm**. Quando arriva la scatola, misura con il calibro il piano del coperchio, il retro e lo spessore della lamiera; poi correggi `PANEL_W`, `PANEL_L`, `REAR_W` e `REAR_H` in [`tools/panel.py`](../tools/panel.py) e rigenera (vedi in fondo). I fori restano centrati. Lo script tiene tutti i fori ad almeno 12 mm dai bordi, perché sotto il bordo ci sono le pieghe del coperchio e le viti. Se le fessure di aerazione o le viti cadono vicino a un foro, dimmelo e sposto la tabella.

## Comandi

| Comando | Parte consigliata | Foro | Q.tà | Dove |
|---|---|---|---|---|
| Pad ROLL, KICK, CLAP, HAT, RELEASE FX | Sanwa **OBSF-30** a scatto (arancione, 3 azzurri, rosso) | Ø 30 mm | 5 | Amazon ("Sanwa OBSF-30"), negozi arcade |
| TAP | Sanwa **OBSF-24** (nel carrello giallo) | Ø 24 mm | 1 | Amazon ("Sanwa OBSF-24") |
| Scene FX (ruota + premi) | Encoder **EC11** con pulsante, 20 scatti, albero zigrinato 6 mm lungo 20 mm, filetto M7 (confezione da 10, gli altri sono di scorta) | Ø 7,5 mm | 1 | Amazon ("encoder EC11 20mm pulsante") |
| DEPTH, BEAT, MIX, RELEASE | Potenziometro 16 mm **B10K lineare**, albero 6 mm, filetto M7 | Ø 7,5 mm | 4 | Amazon ("potenziometro B10K 16mm") |
| FILTER, FLANGER, CRUSH | Stesso potenziometro B10K lineare (la confezione da 10 basta per tutti e 7) | Ø 7,5 mm | 3 | già nel carrello |
| Manopole FILTER, FLANGER, CRUSH e SCENE FX | **QUARKZMAN** Ø 26 × 15,5 mm, foro 6 mm con grano (confezione da 5); per le FX l'anello colorato è stampato sul pannello (azzurro, viola, arancione) | | 4 | Amazon, nel carrello |
| Manopole piccole | Manopola Ø 20 mm per albero 6 mm, con indice | | 4 | Amazon |
| LED CLIP e BEAT | LED 5 mm rosso e verde con portaLED cromato | Ø 8 mm | 2 | Amazon ("portaled 5mm cromato") |
| Display | OLED **2,42"** SSD1309 128×64, I2C/SPI, 7 pin (nel carrello il modello Hosyond giallo) | finestra 57 × 29 mm | 1 | Amazon, AliExpress, Waveshare ("OLED 2.42 SSD1309") |

Note sui comandi:

- **Sanwa invece dei pulsanti arcade generici.** Gli OBSF hanno corsa corta e sono silenziosi, vicini ai pad delle effettiere. Quelli generici da 30 mm hanno il microinterruttore più lungo (fino a 40 mm sotto il pannello), mentre gli OBSF-30 stanno sui 30–33 mm. Nella scatola alta 110 mm lo spazio non è un problema.
- **Spessore pannello.** Gli OBSF a scatto si agganciano a pannelli **da 2 a 4 mm** ([Core Electronics](https://core-electronics.com.au/sanwa-obsf-30-grey-arcade-button.html)). Il coperchio in lamiera sarà probabilmente sui 1–1,2 mm (da misurare): così i pad ballano. La soluzione pulita è il pannello in PCB da 1,6 mm appoggiato sopra (vedi in fondo), che porta lo spessore a circa 2,6–2,8 mm; in alternativa una rondella in gomma da 1 mm da dietro o una goccia di colla a caldo.
- **Potenziometri:** il dentino antirotazione si spezza con una pinza, oppure fai un foro da 3 mm a 7,8 mm dal centro.
- **Pad illuminati** (come sulla RMX): possibili più avanti con i pulsanti arcade a LED. Servono 5 uscite: senza la microSD sul connettore sono liberi D1–D6 (pin 33–38), più D14, D31 e D32. Un ULN2003 sulla scheda di smistamento li pilota. Per la prima versione meglio quelli normali: i fori sono gli stessi.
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
| 12 V | presa DC 5,5 × 2,1 mm da pannello **DC-022B**, corpo in plastica, collegata a J901 con due fili | Ø 8 mm | 1 |
| USB | prolunga USB da pannello con spina adatta al modulo Daisy | 13 × 7 mm (dipende dal modello) | 1 |

- **RCA isolate**: la massa audio non deve toccare il case in quattro punti diversi, altrimenti rischi un anello di massa con il mixer. Il case va a massa **in un solo punto**: un capocorda sotto il distanziale della scheda più vicino a J901. La DC-022B ha il corpo in plastica, quindi non tocca il case.
- **Presa 12 V**: è da pannello, quindi il foro ha una posizione fissa sulla dima e non dipende da dove monti la scheda. Due fili (rosso al centrale, nero alla massa) vanno al connettore XH J901 della scheda: rosso sul pin 1, quello con la piazzola quadrata. Prima di chiudere, controlla con il tester che il centrale della presa arrivi al pin 1.
- **USB**: controlla che connettore ha il tuo modulo prima di comprare la prolunga. Se preferisci, si può anche lasciare dentro e aprire il coperchio per caricare il firmware.

## Dentro il case

- **Scheda base** fissata al fondo nell'angolo dietro a destra, su 4 distanziali M3 da 10 mm, con il bordo destro della scheda (USB del Daisy e J901) verso il retro. Tra scheda e pannello restano circa 70 mm, sotto il TAP e la manopola RELEASE.
- **Comandi sul coperchio, elettronica sul fondo.** Pulsanti, manopole e display restano fissati al coperchio; la scheda base e quella di smistamento stanno sul fondo. Lascia i fili lunghi abbastanza (15–20 cm) da poter appoggiare il coperchio di fianco alla scatola quando la apri.
- **Scheda di smistamento comandi** su millefori, fissata alla base sul lato sinistro: un pin header maschio 2x20 a passo 2,54 mm collegato a J101 con il cavo flat femmina-femmina, le due resistenze dei LED da 220 Ω e i fili verso i comandi, tutto su una millefori 7 × 9 cm. Il pin header non ha la guida come il connettore della scheda: segna il pin 1 con un pennarello sulla millefori e infila il cavo con il filo colorato (pin 1) da quel lato. Se nella confezione arrivano barrette a una fila, due barrette da 20 affiancate fanno lo stesso 2x20.
- **Cavo flat**: sotto i 15 cm, come detto in [03-scheda-base.md](03-scheda-base.md). La microSD non c'è più (i campioni stanno nella memoria del Daisy), quindi il cavo porta solo segnali lenti.
- **Cavi audio** dai connettori JST XH J201/J301 della scheda alle RCA: cavetto schermato, schermo collegato solo dal lato scheda.

### Collegamenti dal connettore J101

Pulsanti ed encoder chiudono verso massa (il firmware attiva i pull-up interni). Dei pulsanti Sanwa usa i contatti COM e NO. I potenziometri hanno un estremo a +3.3VA, l'altro a massa e il centrale all'ingresso.

| Pin J101 | Segnale | Va a |
|---|---|---|
| 1 | +3.3VA | Estremo destro dei 7 potenziometri |
| 2 | +3V3 | VCC del display OLED |
| 3 · 4 · 5 · 6 | A0 · A1 · A2 · A3 | Centrale di DEPTH · BEAT · MIX · RELEASE |
| 7 · 8 · 9 · 10 | A4 · A5 · A6 · A7 | Pad ROLL · KICK · CLAP · HAT |
| 13 | A8 | Pad RELEASE FX |
| 14 · 15 · 16 | A9 · A10 · A11 | Centrale di FILTER · FLANGER · CRUSH |
| 17 · 18 | D7 · D8 | Encoder A · B |
| 19 | D9 | Pulsante dell'encoder |
| 20 | D10 | TAP |
| 23 · 24 | D11 · D12 | OLED SCL · SDA |
| 11, 12, 21, 22, 31, 32, 40 | GND | Estremo sinistro dei potenziometri, comune di encoder e pulsanti, catodi dei LED, GND del display |
| 25 | D13 | RES del display OLED |
| 27 | D0 | LED CLIP (anodo, tramite 220 Ω) |
| 28 | D27 | LED BEAT (anodo, tramite 220 Ω) |
| 26, 29, 30 | D14, D31, D32 | Liberi: comandi futuri |

## Lista della spesa

Tutto è su Amazon Italia, nel carrello descritto in [`fab/pannello/amazon-pannello.md`](../fab/pannello/amazon-pannello.md): **192,46 €** IVA inclusa, 15 articoli (prezzi del 5 dicembre 2026), scatola compresa, esclusi scheda base e alimentatore. Non serve più un ordine Mouser per il pannello.

| Cosa | Per | Prezzo |
|---|---|---|
| Scatola in alluminio 25 × 19 × 11 cm | Case | 36,49 € |
| 6 Sanwa OBSF-30 blu | 5 pad + 1 di scorta | 25,95 € |
| Sanwa OBSF-24 giallo | TAP | 2,60 € |
| 10 encoder EC11 con pulsante | Scene FX | 11,99 € |
| 10 potenziometri B10K con manopole | DEPTH, BEAT, MIX, RELEASE | 9,99 € |
| 5 manopole QUARKZMAN 26 mm | FILTER, FLANGER, CRUSH, SCENE FX + 1 di scorta | 8,99 € |
| OLED 2,42" SSD1309 I2C | Display | 15,99 € |
| 10 portaLED cromati 5 mm | CLIP, BEAT | 5,72 € |
| 120 resistenze 220 Ω 1% | LED CLIP e BEAT | 8,99 € |
| 10 RCA da pannello isolate | SEND/RETURN | 9,19 € |
| Cavo flat 40 poli femmina-femmina, 10 cm | J101 → smistamento | 8,99 € |
| Pin header 2x20 maschio | Scheda di smistamento | 9,80 € |
| Kit distanziali M3 in ottone | Scheda base e smistamento | 11,99 € |
| 10 prese DC 5,5 × 2,1 mm da pannello (tipo DC-022B) | 12 V sul retro, foro 8 mm | 6,79 € |
| Kit JST XH con cavi pre-aggraffati | J901 (12 V) e cavi audio J201/J301 | 18,99 € |

Non più nel carrello: i 50 faston femmina isolati da 4,8 mm per i contatti dei Sanwa (6,49 €). Servono ancora, se non li hai già.

Non nel carrello, probabilmente li hai già: LED 5 mm rosso e verde, millefori 7 × 9 cm, cavetto schermato, guaina, punta a gradini 4–32 mm (circa 15 € se ti manca). La prolunga USB da pannello (circa 8 €) va scelta dopo aver visto il connettore del Daisy.

Le confezioni sono più grandi del necessario perché su Amazon i pezzi singoli costano quasi uguale: restano encoder, potenziometri e resistenze di scorta per il pannello definitivo.

## Come forare

1. Stampa le dime [`dima-superiore.pdf`](../fab/pannello/dima-superiore.pdf) e [`dima-posteriore.pdf`](../fab/pannello/dima-posteriore.pdf) al **100%** e controlla la riga da 100 mm con un righello.
2. La dima superiore è su **due fogli A4**: ritagliali e sovrapponili lungo la riga azzurra tratteggiata, controllando che i fori nella striscia comune coincidano. Quella del retro sta su un solo A4 orizzontale. Proteggi il piano con nastro di carta e incolla la dima allineando il rettangolo tratteggiato agli spigoli.
3. Segna i centri con il bulino, fai un foro pilota da 3 mm, poi allarga con la punta a gradini. Per i 30 mm la punta a gradini di solito si ferma a 32: va benissimo, oppure usa una fresa a tazza da 30.
4. Sbava con una punta più grande girata a mano o una lima tonda.

Se preferisci non forare: i file DXF in [`fab/pannello/`](../fab/pannello) (fori e contorno, in mm) vanno bene per un servizio di taglio laser o CNC dell'alluminio. In quel caso si possono anche far incidere le scritte.

## Prossimo passo possibile: pannello in PCB

Le scritte si possono avere senza stampa né serigrafia fatta in casa ordinando il pannello come **PCB nera da 1,6 mm con scritte bianche** (JLCPCB, PCBWay): costa pochi euro, ha i fori precisi e si appoggia sul coperchio, fissato dagli stessi dadi di manopole e prese. Il pannello da 250 × 190 mm sta sotto i limiti di JLCPCB e PCBWay. Copre anche la vernice blu.

## Modello 3D

[`docs/3d/effettiera-3d.html`](3d/effettiera-3d.html) è un modello 3D da ruotare nel browser (three.js): scatola, pannello in PCB con le scritte, pad, manopole, display e prese del retro. Posizioni e misure vengono da `tools/panel.py`, le stesse delle dime. Il pulsante *Apri* alza il coperchio e mostra la scheda base, la scheda di smistamento e il cavo flat; l'interno è indicativo, non quotato.

![Modello 3D](img/effettiera-3d.png)

![Modello 3D, coperchio alzato](img/effettiera-3d-aperta.png)

## Rigenerare i file

```bash
python3 tools/panel.py        # SVG, DXF e controllo di distanze, margini e spazio sotto il pannello
node tools/panel_render.js    # anteprime PNG e dime PDF 1:1 (serve Playwright)
python3 tools/panel_3d.py     # modello 3D docs/3d/effettiera-3d.html
node tools/panel_3d_render.js # anteprime PNG del modello 3D
```

Le posizioni dei fori sono nella tabella `TOP` (pannello superiore) e `REAR` (retro) in cima a `tools/panel.py`.

## Fonti

- Scatola 25 × 19 × 11 cm: [Amazon B0HJWBLZPZ](https://www.amazon.it/dp/B0HJWBLZPZ) (scheda prodotto, prezzo del 4 dicembre 2026)
- Alternativa scartata per il prezzo, chassis Hammond 1444-24 con fondo 1434-22 (56,35 € + IVA su Mouser): [hammfg.com](https://www.hammfg.com/electronics/small-case/chassis/1444)
- OLED 2,42": [Waveshare](https://www.waveshare.com/2.42inch-oled-module.htm), [OpenELAB](https://openelab.io/it/products/openelab-2-42-inch-oled)
- Sanwa OBSF-30: [Paradise Arcade](https://paradisearcadeshop.com/collections/sanwa/products/sanwa-obsf-30-snap-in-button-blue), [The Pi Hut](https://thepihut.com/collections/raspberry-pi-arcade/products/official-sanwa-arcade-button)
