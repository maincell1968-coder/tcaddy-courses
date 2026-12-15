# TCaddy Courses — editor e dati dei campi da golf

Strumenti e dati per mappare i campi da golf nel formato TCaddy: tee bianchi/gialli/rossi, centro del green, playing line con landing area, distanze ufficiali.

## L'editor

Apri `index.html` nel browser (nessuna installazione): mappa satellitare, punti trascinabili, playing line automatica, controlli live, export/import JSON.

- **Nuovo campo:** cerca il campo, «Nuovo campo vuoto», poi «Aggiungi buca (2 clic)»: tee giallo, centro green. Il par è stimato dalla distanza; tee bianco/rosso e landing area si trascinano sulle posizioni vere.
- **Landing area:** proposte automatiche dal par (par 4: 1, par 5: 2), aggiungibili e rimovibili a mano con «+ Landing» (clic sulla mappa), «− Ultima landing» e Maiusc+clic su una landing. Il numero può differire dal par: l'editor avvisa senza bloccare.
- **Riferimento OSM:** il pulsante «Riferimento OSM golf» carica tee, green e fairway di OpenStreetMap entro 3 km come guida visiva.
- **Distanze ufficiali:** si inseriscono dalla scorecard; se si scostano dalla playing line oltre l'8% l'editor avvisa.

Con GitHub Pages attivo su questo repository, l'editor è raggiungibile anche online all'indirizzo del sito Pages.

## Strumenti

- `tools/osm_import.py` — scarica da OpenStreetMap (Overpass) buche, tee e green di un campo e genera la bozza nel modello dati TCaddy (playing line dalla way `golf=hole`, centro green dal poligono, tee assegnati per lunghezza, landing area automatiche).
- `tools/validate_course.py` — valida un file campo: errori strutturali separati dagli avvisi, scarti di distanza per tee. Uso: `python3 tools/validate_course.py courses/<campo>.json`

## Modello dati

Un file JSON per campo in `courses/`: oggetto `course` (id, nome, città, fonte, versione) e `holes` con numero, par, stroke index, tee (coordinate e distanza ufficiale), centro green, `playing_line` e `landing_areas` (coordinate e raggio). Schema completo e regole di validazione in `docs/mappatura-campi-scalabile.md`.

## Fonti e licenze

- Codice (editor e strumenti): licenza MIT, vedi `LICENSE`.
- Geometrie derivate da OpenStreetMap: © OpenStreetMap contributors, licenza ODbL. Ogni file campo dichiara la propria fonte nel campo `source`.
- Fatti raccolti in proprio dai contributori (GPS in campo, numeri da scorecard): contribuiti con licenza CC0 secondo le regole in `CONTRIBUTING.md`.

## Contribuire

Accettiamo campi solo nei paesi compatibili con le Regole del Golf su cui si basa TCaddy (R&A/USGA, WHS). *Courses are accepted only in countries compatible with the Rules of Golf TCaddy is built on (R&A/USGA Rules and the WHS handicap system).* Leggi `CONTRIBUTING.md`: dichiarazione di fonte obbligatoria, niente estratti di banche dati commerciali, revisione prima della pubblicazione. Le tutele su diritti e privacy sono in `docs/editor-campi-diritti-privacy.md`.
