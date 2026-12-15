# TCaddy — Mappatura dei campi: da lavoro manuale a sistema scalabile

## 1. Come funziona oggi (il metodo di Stefano)

Per ogni campo, a mano su Google Maps:

1. Segnare le partenze **bianche, gialle e rosse** di ogni buca.
2. Costruire il database delle **distanze ufficiali** di ogni buca (da scorecard).
3. Selezionare il **centro del green** di ogni buca.
4. Tracciare la **playing line** dal tee al centro del green:
   - par 3: linea diretta tee → green;
   - par 4: la linea passa per una **landing area**;
   - par 5: la linea passa per **due landing area**.

Il metodo è solido e produce dati di qualità da caddy vero. Il problema è il costo: ore di lavoro per campo, per centinaia di campi. Così non scala, e un golfista che non trova il suo campo non si iscrive.

**La tesi di questo documento: il rimedio esiste, ed è lo stesso principio della sacca che si calibra giocando.** Non si mappa tutto prima: si genera una prima versione automatica, la si valida in pochi minuti, e i dati si raffinano con l'uso. Il lavoro umano passa da «creare» a «controllare», e la comunità dei golfisti diventa la forza lavoro.

---

## 2. Il modello dati (da formalizzare subito)

Ogni campo è un file GeoJSON con questa struttura. È il formato da usare nel database TCaddy, nell'editor di mappatura e nel repository aperto.

```json
{
  "course": {
    "id": "conero",
    "name": "Conero Golf Club",
    "city": "Sirolo (AN)",
    "country": "IT",
    "holes_count": 18,
    "source": "osm+manual-validation",
    "version": 3,
    "mapped_by": ["stefano"],
    "validated": true
  },
  "holes": [
    {
      "number": 1,
      "par": 4,
      "stroke_index": 7,
      "tees": {
        "white":  { "lat": 43.51210, "lon": 13.59120, "official_distance_m": 385 },
        "yellow": { "lat": 43.51205, "lon": 13.59105, "official_distance_m": 365 },
        "red":    { "lat": 43.51198, "lon": 13.59088, "official_distance_m": 320 }
      },
      "green_center": { "lat": 43.51480, "lon": 13.59410 },
      "playing_line": [[13.59105, 43.51205], [13.59260, 43.51310], [13.59410, 43.51480]],
      "landing_areas": [
        { "lat": 43.51310, "lon": 13.59260, "radius_m": 25 }
      ]
    }
  ]
}
```

Regole di validazione automatica (da eseguire a ogni contributo):
- 9 o 18 buche, numeri 1..N senza duplicati;
- par tra 3 e 6, stroke index una permutazione di 1..N;
- distanze ufficiali coerenti con la lunghezza della playing line (scarto massimo ~8%: la playing line approssima la misura ufficiale, non la sostituisce);
- landing area: 0 per i par 3, 1 per i par 4, 2 per i par 5, posizionate lungo la playing line;
- coordinate entro un raggio ragionevole dal centro del campo.

---

## 3. Rimedio 1 — Importare ciò che esiste già: OpenStreetMap

OpenStreetMap contiene già, per molti campi nel mondo, geometrie di golf tracciate dai volontari: `golf=tee`, `golf=green`, `golf=fairway`, `golf=hole` (con par, ref e handicap della buca), `golf=bunker`, `golf=water_hazard`. Tramite l'API Overpass si scaricano in blocco per un'area.

Cosa si ottiene gratis:
- posizioni di tee e green (il centro del green si calcola come centroide del poligono);
- poligoni dei fairway, da cui derivare la playing line (vedi §4);
- spesso par e stroke index per buca.

Cosa resta da fare: collegare tee/green/fairway alla buca giusta (il `golf=hole` aiuta), aggiungere le distanze ufficiali da scorecard, validare a vista. Da ore a decine di minuti.

**Copertura verificata il 9 dicembre 2026** (interrogazione Overpass su quattro campi noti, raggio 3 km):

| Campo | Elementi golf in OSM | Cosa manca |
|---|---|---|
| Marco Simone (Ryder Cup 2023) | 327: 102 tee, 29 green, 21 fairway, 27 buche con numero e par, 77 bunker | stroke index, distanze ufficiali, playing line |
| Argentario | 98: sentieri e bunker | tee, green, buche |
| Poggio dei Medici | 2 | quasi tutto |
| Conero | 1: solo il perimetro del campo | tutto il resto |

Conclusione onesta: in Italia la copertura OSM è **molto disomogenea** — eccellente sui campi famosi, assente su molti altri, Conero compreso. L'import OSM è quindi un acceleratore prezioso per i campi più noti (che coincidono con la strategia «prima i 30-50 campi più giocati», §7), ma non risolve da solo il problema: per gli altri campi servono l'editor e la mappatura in campo (§5, §6). Resta un'opportunità: i dati raccolti per TCaddy possono essere restituiti a OSM, così ogni campo mappato una volta serve a tutti e attira altri mappatori.

Nota sulle licenze: i dati OSM sono aperti (ODbL) e riutilizzabili con attribuzione. Le coordinate tracciate a mano su Google Maps, invece, derivano da materiale Google: per un database che si vuole aprire su GitHub è più pulito basarsi su OSM, su immagini satellitari libere (es. Esri World Imagery) o su punti GPS raccolti in campo. Da tenere presente prima di pubblicare il repository.

---

## 4. Rimedio 2 — Generare playing line e landing area in automatico

La parte «da caddy» del lavoro di Stefano si può automatizzare quasi tutta:

- **Par 3:** linea diretta dal tee (giallo come riferimento) al centro del green. Automatica al 100%.
- **Par 4 e 5 con fairway OSM:** la playing line è la **linea centrale del fairway** (scheletro del poligono, semplificato), raccordata tra tee e green. Le landing area si posizionano sulla linea a distanze standard dal tee: prima landing area a circa 210-230 m (zona di arrivo di un drive medio), seconda sui par 5 a circa 190-210 m oltre la prima o a 100-120 m dal green, secondo la lunghezza della buca.
- **Par 4 e 5 senza fairway OSM:** linea tee → green con un punto intermedio proposto in base alla forma del campo da satellite; l'umano sposta il punto sul dogleg con un clic. Un clic per buca, non un tracciamento completo.

Il validatore umano vede la proposta già disegnata sulla mappa satellitare e fa tre cose: sposta i punti fuori posto, conferma le distanze ufficiali, approva. Obiettivo: **15-30 minuti a campo** invece di ore.

Le distanze ufficiali si raccolgono dalle scorecard dei circoli (PDF sui siti dei club, dati FIG su course rating e lunghezze). L'estrazione semi-automatica da PDF/foto della scorecard con conferma umana è un'aggiunta successiva; all'inizio bastano 18 numeri trascritti, che un contributore locale fa in 3 minuti.

---

## 5. Rimedio 3 — L'editor di mappatura: il prerequisito del crowdsourcing

Su GitHub, da solo, un repository di file GeoJSON non basta: quasi nessun golfista sa cos'è un GeoJSON. Serve un **editor web semplice** che faccia il lavoro sporco:

1. Cerca il campo (nome o mappa) → si apre la vista satellitare centrata sul campo.
2. Se OSM ha dati, tee/green/fairway sono già pre-caricati e la playing line è già proposta.
3. Il contributore, buca per buca: trascina i tee (bianchi/gialli/rossi) al posto giusto, conferma il centro del green, sistema la landing area, inserisce par, stroke index e distanze ufficiali dalla scorecard.
4. Pulsante «Invia»: l'editor genera il file GeoJSON e apre la pull request sul repository (o invia a una coda di revisione TCaddy, per chi non ha un account GitHub).
5. Validazione automatica immediata (§2) + revisione umana leggera per i primi contributi di ogni autore.

Tempo per un golfista che conosce il suo campo: circa 20 minuti, una volta sola. È lo stesso modello che ha costruito OpenStreetMap: strumento semplice, compito piccolo, beneficio immediato (il suo campo entra in TCaddy).

**Incentivi che funzionano:**
- il campo mappato porta il nome del contributore («Mappato da Marco R., socio del circolo»);
- account PRO gratuito a chi mappa e valida un campo;
- classifica dei mappatori e badge nel bot («Sei il primo a mappare questo campo»);
- i circoli stessi: un campo presente e preciso in TCaddy è un servizio ai soci; segreterie e maestri sono i validatori naturali.

**Chi contribuirebbe davvero?** Non «il mondo open source» in astratto: i soci dei circoli (conoscono ogni buca), i maestri (il report PDF del Metodo del Maestro è il loro canale), e i golfisti-tech che già mappano su OSM. La richiesta va fatta a loro, con l'editor pronto e un campo alla volta («manca il tuo campo? 20 minuti e ci sei»).

---

## 6. Rimedio 4 — Il campo si affina giocando (il principio della sacca, applicato ai campi)

Come le distanze dei bastoni si calibrano dai colpi GPS, così i dati del campo si raffinano dall'uso:

- **Landing area reali:** i punti di arrivo dei drive dei giocatori si accumulano in nuvole di punti. La landing area «vera» di una buca è dove le palle arrivano davvero: il bot può proporre di spostare la landing area teorica sul centro della nuvola reale.
- **Mappatura in campo dal bot:** su un campo non mappato, il primo giocatore può marcare tee e green con un tocco GPS mentre gioca («Sono sul tee della 1» / «Sono al centro del green»). Tre giocatori che marcano gli stessi punti li confermano per consenso. Il campo nasce dall'uso, senza editor.
- **Correzioni proposte dai giocatori:** «Il tee giallo della 7 è spostato» → segnalazione con posizione GPS → revisione in un tocco.

Risultato: la qualità dei dati cresce con gli utenti invece di richiedere lavoro proporzionale ai campi. È il vantaggio strutturale che i database statici dei concorrenti non hanno.

---

## 7. Strategia di copertura: non serve mappare tutto

In Italia i campi affiliati FIG sono alcune centinaia, ma i golfisti si concentrano: i primi 30-50 campi per soci e presenze coprono la grande maggioranza dei giri giocati. Ordine di lavoro:

1. **I campi già mappati da Stefano** (fatti, sono la base e il modello di qualità).
2. **I campi vicini e «amici»:** circoli dove Stefano ha relazioni (le gare già fatte sono la prova sociale per chiedere la scorecard ufficiale e un validatore locale).
3. **I campi più giocati d'Italia** via pipeline OSM + validazione.
4. **Il resto via editor + comunità**, su richiesta dei giocatori («il tuo campo manca? mappalo in 20 minuti»).

Ogni campo aggiunto è anche un canale di acquisizione: i soci di quel circolo diventano utenti potenziali, e il circolo diventa un partner.

---

## 8. Ordine di realizzazione consigliato

1. **Formalizzare il modello dati** (§2) e convertire i campi già mappati nel formato GeoJSON. Subito, costo basso.
2. **Script di import OSM** (Overpass): per un campo dato, scarica tee/green/fairway/hole e genera la bozza GeoJSON con playing line e landing area proposte (§4).
3. **Editor web minimo**: mappa satellitare, trascina punti, campi per par/SI/distanze, esporta GeoJSON. È il pezzo che sblocca tutto il resto.
4. **Repository GitHub `tcaddy-courses`** con schema, validatore automatico, guida per contributori e licenza aperta sui dati (solo dati derivati da fonti aperte o GPS, §3).
5. **Mappatura dal bot e raffinamento dai colpi** (§6), una volta che gli utenti giocano su campi già presenti.

Criterio di successo: un campo nuovo entra in TCaddy in meno di 30 minuti di lavoro umano totale, e migliora da solo a ogni giro giocato.

---

*Documento preparato il 9 dicembre 2026. Copertura OpenStreetMap verificata lo stesso giorno su Conero, Marco Simone, Argentario e Poggio dei Medici (vedi §3): ricca sui campi famosi, assente su molti altri. L'editor di mappatura (§5) è quindi il pezzo centrale della strategia, con l'import OSM come acceleratore dove i dati esistono.*
