# Contribuire alla mappatura dei campi

Grazie per voler mappare un campo. Queste regole proteggono te, il progetto e i circoli: leggile prima del primo invio.

## Le regole in breve

0. **Paesi compatibili.** Accettiamo campi solo nei paesi compatibili con le Regole del Golf su cui si basa TCaddy (regole R&A/USGA e sistema handicap WHS). Campi in paesi con regole o sistemi di handicap non compatibili non vengono pubblicati finché TCaddy non li supporta. *Courses are accepted only in countries compatible with the Rules of Golf TCaddy is built on (R&A/USGA Rules and the WHS handicap system).*
1. **Dichiara la fonte.** Ogni campo inviato indica da dove vengono i dati: GPS raccolto da te in campo, OpenStreetMap, scorecard ufficiale del circolo, o numeri trascritti da una scorecard pubblica. Senza fonte dichiarata, il contributo non viene pubblicato.
2. **Solo dati che hai il diritto di contribuire.** Non caricare estratti di banche dati commerciali (Garmin, Golfshot, 18Birdies e simili), né contenuti copiati da Google Maps o da altri servizi con termini restrittivi. Coordinate tracciate su immagini satellitari libere o raccolte con il tuo GPS sono benvenute.
3. **Solo fatti, niente materiali protetti.** Numeri, coordinate, par e stroke index sì; loghi, grafiche, foto e testi di scorecard no.
4. **Licenza.** Contribuendo concedi i fatti raccolti in proprio con licenza CC0; i derivati OpenStreetMap restano sotto ODbL con attribuzione. TCaddy può modificare, correggere o rimuovere i contributi.
5. **Revisione prima della pubblicazione.** I contributi di un nuovo mappatore restano bozza finché non sono validati (revisore, secondo giocatore indipendente o circolo). Le distanze sono marcate «ufficiali» solo con fonte circolo/federazione o due conferme indipendenti coerenti.
6. **Privacy.** Non inserire dati personali di altre persone. Il tuo nome da mappatore è uno pseudonimo, salvo tua scelta esplicita diversa.

## Come inviare un campo

1. Apri l'editor (`index.html`), mappa il campo e usa «Esporta JSON del campo».
2. Valida il file: `python3 tools/validate_course.py <file>.json` — zero errori richiesti.
3. Apri una pull request aggiungendo il file in `courses/` e indicando nel messaggio la fonte dei dati e come hai verificato le posizioni.

## Circoli e titolari di diritti

Sei un circolo e vuoi correggere, rivendicare o far rimuovere i dati del tuo campo? Apri una issue con oggetto «Circolo: <nome campo>» oppure scrivi a info@tcaddy.com. Le segnalazioni fondate vengono gestite con rimozione o rettifica tempestiva.

## Violazioni

Contributi che violano queste regole vengono rimossi; violazioni ripetute portano alla sospensione dal progetto.
