# Editor campi TCaddy — Diritti, privacy e responsabilità

Obiettivo: far contribuire i golfisti alla mappatura dei campi **senza esporre Stefano a contestazioni** da parte di circoli, federazioni o titolari di banche dati, e senza violare la privacy di nessuno. Questo documento è una guida operativa per progettare le tutele; prima del lancio pubblico del crowdsourcing va fatto rivedere da un legale.

## 1. Che cosa si rischia davvero

### I fatti non sono opere protette, ma le banche dati sì
Coordinate di tee e green, par, stroke index e lunghezze delle buche sono **fatti**: in sé non sono protetti dal diritto d'autore. In Europa esiste però il **diritto sui generis sulle banche dati** (Direttiva 96/9/CE, recepita in Italia dalla L. 633/1941): chi ha investito in modo rilevante per costituire una banca dati può vietare l'estrazione di parti sostanziali. Rischio concreto: copiare in blocco i dati da una banca dati commerciale (Garmin, Golfshot, 18Birdies) o da raccolte federali/club senza permesso.

### Le condizioni delle fonti contano
- **Google Maps:** i contenuti sono soggetti ai termini Google; costruire una banca dati derivata tracciando su Google Maps e poi aprirla o usarla commercialmente è esposto a contestazioni. Per i dati aperti usare fonti libere: OpenStreetMap, immagini satellitari libere, punti GPS raccolti in campo.
- **OpenStreetMap (ODbL):** riutilizzo libero con obbligo di attribuzione; se si crea una banca dati derivata e la si distribuisce, va offerta con la stessa licenza. I «prodotti» (l'app che mostra le distanze) sono ammessi con attribuzione.
- **Scorecard dei circoli:** trascrivere i numeri (distanze, par, stroke index) è trascrizione di fatti, rischio basso; riprodurre grafiche, loghi o testi della scorecard è un'altra cosa. In questa prima fase: solo numeri, niente loghi né foto.

### La privacy riguarda le persone, non i campi
Le coordinate di un campo non sono dati personali. Lo sono invece:
- **le tracce GPS dei giocatori** (posizioni e orari dei colpi): dati personali, richiedono consenso, minimizzazione e conservazione limitata; le statistiche aggregate (es. landing area reali) vanno anonimizzate;
- **l'identità dei contributori:** nome pubblicato solo con consenso; di default pseudonimo.

### La responsabilità di chi ospita i contributi
In UE (Digital Services Act e regime italiano) chi ospita contenuti di terzi non risponde automaticamente di ciò che gli utenti caricano, **se** non ne ha conoscenza effettiva e, avvisato, rimuove tempestivamente. Le tutele pratiche sono quindi procedurali: termini chiari, revisione, canale di segnalazione, rimozione rapida, traccia di chi ha caricato cosa.

## 2. Le tutele da costruire nell'editor (prima dell'apertura al pubblico)

### A. Termini di contribuzione (da accettare al primo invio)
Clausole essenziali, in linguaggio semplice:
1. «Contribuisco solo dati che ho raccolto io (GPS in campo), dati OpenStreetMap, o numeri trascritti da scorecard pubbliche. Non carico estratti di banche dati commerciali né contenuti copiati da Google Maps o da altri servizi.»
2. «Dichiaro la fonte di ogni campo che invio.»
3. «Concedo a TCaddy una licenza gratuita e perpetua sui fatti contribuiti, con facoltà di pubblicarli con licenza aperta (CC0 per i fatti raccolti in proprio; ODbL per i derivati OSM).»
4. «TCaddy può modificare, correggere o rimuovere i miei contributi; resto responsabile di ciò che dichiaro.»

### B. Dichiarazione di fonte obbligatoria
Ogni invio richiede la fonte per buca o per campo: *GPS personale / OpenStreetMap / scorecard ufficiale del circolo / scorecard pubblica*. Senza fonte, l'invio non parte. La fonte resta registrata e visibile nella scheda del campo.

### C. Revisione prima della pubblicazione
- I contributi di un nuovo mappatore restano **bozza non pubblica** finché non sono validati: da un revisore TCaddy, da un secondo giocatore indipendente, o dal circolo.
- Le **distanze ufficiali** si pubblicano come «ufficiali» solo con fonte circolo/FIG o due conferme indipendenti coerenti; altrimenti si mostrano come «misurate» con l'indicazione della fonte.
- Validazione automatica già presente nell'editor (coerenza geometria/distanze) come primo filtro.

### D. Canale per circoli e titolari di diritti
- Pagina pubblica «Sei un circolo?»: rivendica il tuo campo, correggi i dati, richiedi la rimozione o la rettifica, ottieni il badge «dati validati dal circolo».
- Procedura di segnalazione (notice-and-takedown): contatto dedicato, rimozione o oscuramento entro pochi giorni lavorativi da una segnalazione fondata, registro delle segnalazioni.
- Politica per i contributori recidivi: sospensione dopo violazioni ripetute.

### E. Traccia e versionamento
Ogni modifica registra autore, data, fonte e valori precedenti; ogni campo è ripristinabile a una versione precedente. Se un dato viene contestato, si sa esattamente da dove viene e si può rimuovere solo quello.

### F. Privacy dei giocatori e dei contributori
- Tracce GPS dei colpi: consenso esplicito nel bot, conservazione limitata, uso aggregato anonimo per migliorare i campi (landing area reali) solo con dati aggregati di più giocatori.
- Nomi dei mappatori: pseudonimo di default; nome vero solo su scelta esplicita.
- Aggiornare informativa privacy e termini di TCaddy con le sezioni su contributi e dati di localizzazione prima dell'apertura.

### G. Divieti semplici per la prima fase
Niente foto caricate dagli utenti, niente loghi dei circoli, niente importazioni in blocco da servizi commerciali. I nomi dei campi si usano in modo descrittivo («Conero Golf Club») senza marchi grafici.

## 3. Gerarchia delle fonti (dalla più pulita)

1. **GPS raccolto in campo** dal contributore: fonte inattaccabile.
2. **OpenStreetMap:** libero, con attribuzione e obblighi ODbL sui derivati.
3. **Scorecard ufficiale fornita dal circolo** (o conferma del circolo): ideale per le distanze ufficiali, trasforma il rischio in partnership.
4. **Numeri trascritti da scorecard pubbliche:** fatti, rischio basso, con fonte dichiarata.
5. **Da evitare:** tracciamenti su Google Maps destinati a banca dati aperta; estrazioni da banche dati commerciali; dati FIG in blocco senza accordo.

## 4. Ordine di lavoro consigliato

1. Editor in uso privato (Stefano e pochi fidati): nessun rischio pubblico, si affina lo strumento.
2. Termini di contribuzione + dichiarazione di fonte + revisione pre-pubblicazione implementati nell'editor.
3. Revisione legale dei termini e dell'informativa (una tantum, prima dell'apertura).
4. Apertura graduale: prima i circoli «amici» come validatori ufficiali, poi la comunità.
5. Repository aperto dei campi solo con dati di fonte libera (GPS/OSM), separato dai dati interni TCaddy.

Con queste tutele, il rischio residuo è quello ordinario di qualsiasi piattaforma con contributi degli utenti: gestibile con rimozione tempestiva e traccia completa, senza che Stefano «ci vada di mezzo» per dati caricati da altri in violazione delle regole dichiarate.
