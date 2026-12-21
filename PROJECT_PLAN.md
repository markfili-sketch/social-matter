# SOCIAL MATTER — Piano di progetto

**Gruppo di ricerca** · 15 persone  
**Consegne** · Simulatore, esperimenti riproducibili, interfaccia interattiva, guida divulgativa e articolo scientifico  
**Stato** · Piano proposto. Le caselle indicano lavoro da svolgere. Nessun risultato è presupposto.

## 1. La domanda che guida il progetto

> A parità di persone, numero di contatti e messaggio iniziale, come cambia la diffusione di una narrativa quando le relazioni si concentrano dentro gruppi separati?

Immaginate due scuole con lo stesso numero di studenti. Nella prima gli amici appartengono soprattutto alla stessa classe. Nella seconda le amicizie attraversano molte classi. Una voce parte da un piccolo gruppo di studenti. In quale scuola raggiunge più persone? E se per ripeterla fosse necessario sentirla da due amici diversi?

Questo confronto è il primo esperimento di SOCIAL MATTER. L’analogia con i materiali suggerisce di cambiare la struttura interna mantenendo costanti altre proprietà. Le persone del modello seguono regole artificiali esplicite. I risultati riguardano quelle regole.

**Obiettivo minimo pubblicabile da valutare** — Un confronto riproducibile fra reti, con un controllo semplice, una misura dell’incertezza, una replica indipendente e una discussione di ciò che il modello lascia fuori. Anche l’assenza di una differenza può essere un risultato utile se misurata con sufficiente precisione.

**Confine scientifico** — Il primo modello studia la circolazione di una narrativa sintetica. Osservare una condivisione non dimostra adesione, intenzione persuasiva o falsità del contenuto. Nel titolo dell’articolo usare “diffusione di narrative” finché il gruppo non abbia definito e validato ciò che distingue la propaganda da altre comunicazioni.

## 2. Come avviare il gruppo

1. Il coordinatore raccoglie da ciascuno competenze, preferenze, account GitHub e una seconda area in cui può svolgere revisioni. Assegna un nome a ogni codice nella tabella.
2. Ogni partecipante legge la sezione 4 e spiega al proprio revisore cosa produrrà, quale input gli serve e quale errore vuole evitare.
3. P02 apre la bacheca, copia le attività della sezione 5 nelle issue e collega ogni codice al relativo account. P10 prepara l’ambiente tecnico.
4. P03, P04 e P05 svolgono a mano l’esempio della sezione 4. P11 ne calcola l’esito separatamente. Se emergono due interpretazioni, P05 riscrive la regola prima di approvarla.
5. Il gruppo sceglie una prima dimostrazione completa su una rete minuscola. Solo quando simulatore, grafico e calcolo manuale coincidono si passa agli esperimenti su reti più grandi.

## 3. Squadra e responsabilità individuali

La colonna finale identifica chi controlla la prima consegna. L’autore resta responsabile delle correzioni. P01 coordina le decisioni scientifiche, P02 gestisce il lavoro condiviso. Nessuno approva da solo il proprio contributo.

| ID e nome | Ruolo | Compito e prima consegna verificabile | Revisore |
|---|---|---|---|
| P01 · ___ | Direzione scientifica | Scrive in `docs/charter.md` domanda, ambito, esclusioni e criteri di successo. Decide quali conclusioni sono sostenute dai dati. | P03 |
| P02 · ___ | Coordinamento operativo | Organizza bacheca, dipendenze e registro decisioni. Verifica che ogni issue abbia titolare, revisore e prova di completamento. Gestisce il check-in e i tempi di revisione. | P12 |
| P03 · ___ | Scienze sociali e comunicazione | Definisce esposizione, condivisione, adesione e propaganda. Produce un glossario con esempi e controesempi e una tabella delle assunzioni sociali. | P13 |
| P04 · ___ | Sociofisica e letteratura | Confronta percolazione, contagio semplice e a soglia. Documenta in quali condizioni l’analogia con i materiali fallisce. Consegna bibliografia commentata e modello di confronto. Decide con P01 il posizionamento del progetto (SM05). | P06 |
| P05 · ___ | Modellazione matematica | Formalizza stati, transizioni, condizioni iniziali e arresto. Dimostra i limiti del processo e prepara casi risolvibili a mano. | P09 |
| P06 · ___ | Reti complesse | Genera coppie di reti con gli stessi gradi. Misura struttura, connessione e legami fra gruppi. Fornisce grafi di prova e controlli automatici. | P11 |
| P07 · ___ | Motore di simulazione | Implementa l’aggiornamento simultaneo, il salvataggio degli stati e l’esecuzione da configurazione. Consegna una simulazione ripetibile senza interfaccia. | P05 |
| P08 · ___ | Ingegneria dei dati | Definisce schemi, identificativi, controlli di integrità e provenienza. Consegna il lettore dei risultati e un esempio valido e uno volutamente errato. | P10 |
| P09 · ___ | Statistica e disegno sperimentale | Definisce confronto principale, repliche, incertezza e analisi di sensibilità. Consegna protocollo e script di analisi prima di leggere i risultati principali. | P11 |
| P10 · ___ | GitHub e infrastruttura | Prepara ambiente Python, dipendenze bloccate, controlli automatici e procedura di rilascio. Verifica l’installazione su ambiente pulito. | P07 |
| P11 · ___ | Verifica indipendente | Scrive una seconda implementazione minima dalla specifica, verifica i grafi e riproduce le figure senza usare il codice del motore come guida. Registra discrepanze e correzioni. | P01 |
| P12 · ___ | Visualizzazione e interfaccia | Mostra le due reti affiancate e i risultati aggregati. Collega ogni grafico alla configurazione. Consegna una vista leggibile anche senza distinguere i colori. | P08 |
| P13 · ___ | Etica e gestione dei dati | Verifica provenienza, rischi di interpretazione e limiti di pubblicazione. Consegna `docs/ethics.md` e una lista di controlli per dati e schermate. | P03 |
| P14 · ___ | Linguistica computazionale | Costruisce esempi sintetici di citazione, smentita e adesione. Documenta i limiti dell’analisi automatica e prepara il collaudo facoltativo di spaCy. Cura la revisione linguistica di glossario, guida, dashboard e didascalie (SM04, SM13, SM20, SM21). | P03 |
| P15 · ___ | Redazione scientifica e divulgazione | Prepara articolo, guida per principianti e tabella che collega ogni affermazione a una fonte o a un esperimento. Cura citazioni, contributi e coerenza delle figure. | P04 |

**Carico delle revisioni** — P01, P05 e P11 restano revisori solo sugli snodi critici. Le altre revisioni vanno a chi ha indicato quell'ambito come seconda area.

**Cadenza** — P02 tiene un check-in ogni due settimane su blocchi, revisioni aperte e prossime chiusure. Una pull request riceve un primo commento entro 72 ore. Trascorso il termine, P02 riassegna il revisore dalla seconda area. Non sono scadenze per i risultati scientifici.

**Fase con una sola persona** — Finché tutti i ruoli sono svolti da una persona, ogni controllo è un'autoverifica e va indicato come tale. Il termine di 72 ore si applica quando entra un secondo revisore.

### Quando due persone non concordano

- **Regola matematica ambigua** — P05 prepara un esempio che separa le interpretazioni. P03 valuta il significato sociale. P01 registra la scelta e le alternative.
- **Discrepanza nel codice** — P11 apre un caso minimo riproducibile. P07 e P06 isolano il problema. I risultati coinvolti rimangono esclusi finché P11 non riesce a riprodurli.
- **Rischio per persone o dati** — P13 sospende l’uso del materiale interessato e propone un’alternativa sintetica. Il lavoro sulle parti indipendenti prosegue.
- **Nuova idea scientifica** — P02 apre un’attività esplorativa separata. Se la proposta modifica il confronto principale già fissato, si conserva il protocollo originale e si documenta la variante.

## 4. Specifica del primo simulatore

### 4.1 Cosa rappresenta ogni elemento

| Elemento | Significato | Controllo |
|---|---|---|
| Nodo | Individuo artificiale identificato da un numero | Nessun profilo reale |
| Arco | Canale di comunicazione reciproca | Nessun arco duplicato o verso sé stessi |
| Gruppo | Appartenenza sintetica fissata prima delle prove | Stesse etichette nelle reti confrontate |
| Esposizione | Almeno un vicino ha condiviso il messaggio | Contare fonti distinte |
| Condivisione | La soglia del modello è raggiunta | Non dedurre convinzioni personali |
| Passo | Aggiornamento simultaneo dei nodi | Nessuna equivalenza con ore o giorni reali |

### 4.2 Regola verificabile

Si usa un grafo semplice, connesso e non orientato. Al passo zero condividono solo i nodi iniziali. Indichiamo con A(t) l’insieme di chi ha già condiviso e con N(i) i vicini del nodo i.

```text
A(t+1) = A(t) ∪ { i : |N(i) ∩ A(t)| ≥ k }
```

Leggere sempre lo stato precedente, calcolare tutte le nuove condivisioni e solo allora aggiornare la rete. Una persona che ha condiviso rimane nel conteggio. Il messaggio resta visibile ai vicini. Ogni fonte conta una sola volta. Il processo termina quando nessun nuovo nodo condivide. Poiché il numero di nodi attivi cresce a ogni passo con cambiamenti, ci sono al massimo N − |A(0)| passi con nuove condivisioni.

**Esempio da usare come test.** Quattro nodi A, B, C, D. Archi AC, BC, CD. A e B condividono all’inizio.

| Soglia | Stato iniziale | Dopo un aggiornamento | Dopo due aggiornamenti | Quota finale |
|---|---|---|---|---|
| Un vicino | A, B | A, B, C | A, B, C, D | 100% |
| Due vicini | A, B | A, B, C | A, B, C | 75% |

Nel secondo caso D è esposto e non condivide. Se D si attiva già al primo aggiornamento con soglia uno, il programma sta probabilmente aggiornando i nodi in sequenza.

### 4.3 Prima coppia di reti

Configurazione pilota proposta, modificabile prima di fissare il protocollo.

- 200 nodi, quattro gruppi di 50, otto vicini per nodo. Prima rete con più collegamenti interni al gruppo. Seconda rete ottenuta scambiando estremi degli archi per aumentare i collegamenti fra gruppi.
- Come costruzione iniziale, in ciascun gruppo disporre i nodi in cerchio e collegare ciascuno ai quattro precedenti e ai quattro successivi. Collegare i gruppi con scambi di archi che conservano i gradi. Rifiutare cappi, duplicati e reti finali disconnesse.
- **Arresto dello scambio** — Al massimo 100 tentativi per arco (80.000 nel pilota) per ogni rete. Se la quota non è raggiunta o la rete è disconnessa, ripartire con un nuovo seme registrato, fino a 20 volte. Se fallisce ancora, registrare la coppia come fallita. Non allargare la tolleranza caso per caso. Se nel pilota fallisce più del 5% delle coppie, abbassare l'obiettivo per tutte le coppie e fissarlo in SM16.
- Misurare la quota di archi fra gruppi. Obiettivi pilota del 10% e del 50%, tolleranza di 2 punti percentuali. Verificare che siano raggiungibili. Registrare errori e tentativi falliti.
- Estrarre cinque nodi iniziali nello stesso gruppo e usare gli stessi identificativi su entrambe le reti. Variare il gruppo di origine tra le repliche. Salvare separatamente i semi casuali per rete e selezione iniziale.
- Registrare anche triangoli, distanze medie e distribuzione dei gradi. Lo scambio di archi può cambiare più proprietà insieme. Attribuire l’effetto al confronto tra le due costruzioni, evitando di isolare una singola causa senza ulteriori controlli.

### 4.4 Esito e analisi

**Misura principale** — Percentuale dei nodi esterni al gruppo di origine che hanno condiviso all’arresto. Il denominatore è il numero totale dei nodi esterni. Nel pilota sono 150.

**Confronto principale** — Per ogni coppia calcolare la percentuale nella rete con più legami esterni meno quella nella rete con meno legami esterni, con soglia due. Riportare la differenza media in punti percentuali, i risultati per coppia e un intervallo di incertezza al 95% ricampionando coppie indipendenti. Se si riusa la stessa coppia con più selezioni iniziali, aggregare per coppia prima del ricampionamento.

**Intervallo di incertezza** — Bootstrap sulle differenze per coppia con 10.000 ricampionamenti, seme registrato e intervallo BCa al 95%. Se BCa non è definito, usare l'intervallo percentile e dichiararlo. Se tutte le differenze sono uguali, l'intervallo ha ampiezza zero: segnalarlo come caso degenere, non come precisione. SM16 conferma il metodo prima di vedere i dati principali.

**Misure secondarie** — Quota esposta, quota complessiva che ha condiviso, numero di gruppi raggiunti e passi fino all’arresto. Presentare separatamente le prove in cui la diffusione si arresta subito.

**Decisione sulle repliche** — P09 usa un pilota separato per stimare la variabilità. Il gruppo fissa la precisione utile, ad esempio un margine di 3 punti percentuali, e sceglie il numero di coppie prima della prova principale. Se il pilota produce quasi sempre zero, controllare casi manuali e soglia, documentare eventuali varianti e usare nuovi semi per l’analisi principale. Non ripetere una prova solo perché il risultato è poco interessante.

## 5. Attività da aprire su GitHub

Ogni riga è una issue da creare. I codici SM sono riferimenti del piano, indipendenti dai numeri assegnati da GitHub. Le dipendenze vincolano la chiusura dell’attività. Si può preparare una bozza prima che siano soddisfatte.

**SM05 è il bivio iniziale.** Prima di chiudere M1, P01 e P04 registrano in `docs/decisions.md` una scelta: contributo originale, indicando la variante o il regime non coperto dagli studi trovati, oppure replica didattica aperta. La scelta orienta l'articolo ed EXP-04.

| ID | Titolo | Titolare → revisore | Dipende da | Si chiude quando |
|---|---|---|---|---|
| SM01 | Assegnare ruoli e aprire la bacheca | P02 → P12 | — | I 15 nomi sono associati ad account, incarichi e revisori. |
| SM02 | Definire domanda e confini | P01 → P03 | — | Il gruppo può spiegare cosa misura e cosa esclude. |
| SM03 | Preparare il repository | P10 → P07 | SM01 | Un’installazione pulita esegue il primo test. |
| SM04 | Definire il lessico sociale | P03 → P13, lingua P14 | SM02 | Ogni termine ha un esempio osservabile e un controesempio. |
| SM05 | Confrontare modelli precedenti | P04 → P06 | SM02 | La tabella fonti indica meccanismo, risultato, limiti e differenza rispetto a SOCIAL MATTER. P01 e P04 hanno registrato la scelta fra contributo originale e replica didattica. |
| SM06 | Approvare il perimetro dei dati | P13 → P03 | SM04 | Tutte le fonti del primo modello sono sintetiche e documentate. |
| SM07 | Fissare regole e casi manuali | P05 → P09 | SM04, SM05 | Due lettori ricavano gli stessi stati intermedi. |
| SM08 | Definire i formati di scambio | P08 → P10 | SM03, SM07 | Il validatore accetta un esempio corretto e respinge un record incoerente. |
| SM09 | Costruire coppie di grafi | P06 → P11 | SM08 | I grafi rispettano gradi, connessione e quote dichiarate. Il criterio di arresto della sezione 4.3 è implementato e provato. |
| SM10 | Implementare il simulatore | P07 → P05 | SM08 | I test manuali coincidono passo per passo. |
| SM11 | Costruire il controllo indipendente | P11 → P01 | SM07 | Il secondo calcolo concorda con i casi manuali senza importare il motore. |
| SM12 | Preparare esempi linguistici | P14 → P03 | SM04, SM06 | La stessa frase appare come citazione, smentita e adesione con etichette motivate. |
| SM13 | Progettare la guida illustrata | P15 → P14 | SM07, SM12 | Un lettore sa spiegare perché una condivisione può essere una smentita. |
| SM14 | Mostrare due reti affiancate | P12 → P08 | SM08, SM10 | I valori della schermata coincidono con il file di esempio. |
| SM15 | Eseguire il pilota e i controlli | P09 → P11 | SM06, SM09, SM10, SM11 | Il resoconto include variabilità, casi degeneri, costi e anomalie. |
| SM16 | Fissare il protocollo principale | P09 → P01 | SM15 | Un commit identificato congela ipotesi, configurazioni, repliche, esclusioni e analisi, compresi numero di ricampionamenti e tipo di intervallo. |
| SM17 | Eseguire gli esperimenti principali | P07 → P08 | SM16 | Ogni prova prevista ha un risultato o un errore esplicito, con dati di provenienza. |
| SM18 | Analizzare differenze e sensibilità | P09 → P05 | SM17 | Tabelle e figure derivano dai risultati salvati e riportano incertezza e denominatori. |
| SM19 | Riprodurre il risultato da zero | P11 → P10 | SM18 | Un ambiente pulito rigenera la tabella e la figura principali entro le tolleranze dichiarate. |
| SM20 | Completare la dimostrazione interattiva | P12 → P13, lingua P14 | SM14, SM18 | La vista distingue pilota, risultati ufficiali e prove libere. |
| SM21 | Scrivere il manoscritto e la guida | P15 → P03, lingua P14 | SM05, SM13, SM18 | Ogni conclusione rimanda a dati o fonti e ogni figura a uno script. |
| SM22 | Revisionare le conclusioni | P01 → P11 | SM19, SM20, SM21 | Obiezioni, limiti ed eventuali correzioni sono registrati nel rapporto di revisione. |
| SM23 | Preparare il pacchetto di rilascio | P10 → P02 | SM22 | Versione, licenze, crediti, istruzioni e file sono verificati. La pubblicazione resta una decisione separata. |

### Traguardi senza calendario

| Traguardo | Evidenza da presentare | Chi decide il passaggio |
|---|---|---|
| M1 · Disegno approvato | SM01–SM07 chiuse, regole comprensibili e posizionamento deciso in SM05 | P01 con P03, P04 e P05 |
| M2 · Prototipo verificabile | SM08–SM14 chiuse, esempio a quattro nodi riprodotto | P11 con P08 |
| M3 · Protocollo fissato | SM15–SM16 chiuse, pilota separato dalle prove principali | P01 con P09 |
| M4 · Risultati replicati | SM17–SM19 chiuse, tabella e figura riprodotte | P11 con P10 |
| M5 · Pacchetto pronto | SM20–SM23 chiuse, controllo dei limiti e dei crediti completato | P01 con P02 e P13 |

## 6. Esperimenti e criteri di interpretazione

| ID | Variazione | Esito da controllare | Uso |
|---|---|---|---|
| EXP-00 | Quattro nodi, soglia uno e due | Quote finali 100% e 75% | Collaudo |
| EXP-01 | Soglia uno, rete connessa, almeno un nodo iniziale | Tutti condividono. Una differenza finale fra reti segnala un errore. | Controllo positivo |
| EXP-02 | Nessun nodo iniziale con soglia positiva | Nessuna esposizione e nessuna condivisione | Controllo negativo |
| EXP-03 | Due strutture, soglia due, stessi nodi iniziali | Differenza nella quota esterna e incertezza | Analisi principale |
| EXP-04 | Cambiare separatamente numero di nodi iniziali, soglia e dimensione della rete | Dove il risultato cambia segno o scompare | Sensibilità |
| EXP-05 | Generare reti con un secondo procedimento a gradi controllati | Dipendenza dal metodo usato per costruire la rete | Robustezza |
| EXP-06 | Distribuire i nodi iniziali tra più gruppi | Quota finale tra i nodi inizialmente inattivi, dato che manca un gruppo di origine unico | Esplorazione |

**Se il risultato è inatteso** — P08 controlla i dati, P11 replica il caso minimo e P09 esamina la distribuzione completa. Se i controlli passano, il risultato si conserva. Se il codice era errato, annotare il difetto, aggiungere un test e rieseguire tutte le prove interessate.

**Se il risultato è nullo** — Distinguere fra effetto piccolo stimato con precisione, intervallo troppo ampio e saturazione del modello. Non concludere che la struttura delle reti sia irrilevante in generale.

## 7. Repository e lavoro quotidiano sul codice

**Scelta tecnica proposta** — Un repository GitHub inizialmente privato, denominato `social-matter`. Python con NetworkX per le reti, NumPy per la casualità, pandas per i dati, pytest per i test e Streamlit con Plotly per l’interfaccia. Il motore deve funzionare anche senza dashboard. P10 verifica le versioni compatibili e registra le dipendenze. Introdurre ulteriori strumenti solo per uno specifico problema misurato.

| Percorso proposto | Contenuto | Referente |
|---|---|---|
| `README.md`, `PROJECT_PLAN.md`, `CONTRIBUTING.md` | Avvio, piano e regole | P02 |
| `docs/` | Glossario, etica, modello, registro decisioni e guida | P03 |
| `literature/` | Bibliografia e confronto fra articoli | P04 |
| `src/social_matter/` | Generazione reti, aggiornamenti, misure e comandi | P07 |
| `configs/` | Parametri distinti per test, pilota e analisi principale | P09 |
| `data/synthetic/`, `schemas/` | Esempi e formati | P08 |
| `tests/`, `replication/` | Test automatici e controllo indipendente | P11 |
| `analysis/`, `results/` | Elaborazione, manifesti e risultati sintetici | P09 |
| `dashboard/` | Interfaccia e guida alla lettura | P12 |
| `paper/`, `figures/` | Articolo, tabelle, didascalie e grafici generati | P15 |
| `.github/`, `CITATION.cff` | Controlli, modelli di issue, citazione | P10 |

### Contratto fra simulatore, analisi e interfaccia

- Una riga per esecuzione in `runs.csv` con `run_id, pair_id, experiment_id, graph_id, seed_graph, seed_initial, n, k, cross_edge_share, origin_group, final_external_share, status, commit`. Usare frazioni da 0 a 1 nei file e percentuali a schermo. Usare un valore mancante spiegato quando la misura è indefinita.
- Una riga per passo in `steps.csv` con `run_id, step, exposed_count, shared_count, new_shared_count`. Al passo zero registrare i condivisori iniziali. Contare come esposto chi ha almeno un vicino attivo nello stato registrato.
- Conservare archi, appartenenze ai gruppi, nodi iniziali e configurazione per ogni coppia. Il manifesto collega gli identificativi ai file, alle versioni e ai parametri del generatore.
- P08 respinge identificativi duplicati, conteggi oltre N, quote impossibili e coppie incomplete. Conservare traccia delle prove fallite. Il lettore della dashboard non elimina silenziosamente righe.
- P10 definisce un comando documentato per ciascuna azione, per esempio `make test`, `make demo`, `make reproduce` e `make paper`. Sono interfacce da implementare. Il README descriverà anche i comandi Python sottostanti.

### Procedura GitHub

1. **Bacheca** — Da definire → Pronta → In corso → In revisione → Verificata. Contrassegnare le attività bloccate con un’etichetta e indicare la dipendenza precisa.
2. **Presa in carico** — L’assegnatario scrive nella issue cosa consegnerà e come intende verificarlo. Usa un ramo dedicato, ad esempio `sm10/simulatore`.
3. **Revisione** — La pull request collega la issue, mostra un esempio prima e dopo, elenca test e limiti. Chi verifica esegue il controllo, riporta l’esito e richiede correzioni se necessario.
4. **Integrazione** — Integrare sul ramo principale dopo revisione indipendente e controlli superati. Una modifica alle regole scientifiche richiede anche il parere di P05 e P09.
5. **Chiusura** — Collegare file, commit ed evidenza di verifica. P02 aggiorna dipendenze e decisioni. Per un blocco, indicare persona chiamata a risolverlo e attività indipendente che può proseguire.

### Modelli per le issue

Il modello completo vale per le attività scientifiche, di codice e di analisi (SM02, SM04–SM22). Per la preparazione e il rilascio (SM01, SM03, SM23) basta il modello leggero.

**Modello completo**

```markdown
## SMxx — Titolo
- Responsabile e revisore
- Domanda o problema
- Dipendenze e dati in ingresso
- File o risultato da consegnare
- Procedura di verifica e valore atteso
- Rischi e limiti
- [ ] Prova allegata
- [ ] Revisione registrata
- [ ] Documentazione aggiornata
```

**Modello leggero**

```markdown
## SMxx — Titolo
- Responsabile e revisore
- Dipendenze
- [ ] Risultato consegnato e verificato
- [ ] Documentazione aggiornata
```

**Uso degli agenti AI** — Possono proporre codice, prove, test o sintesi. La persona assegnata verifica fonti e risultati, registra gli usi rilevanti e risponde del contenuto. Nessuna credenziale, dato personale o manoscritto riservato va inserito in strumenti esterni senza autorizzazione. P11 mantiene indipendente la propria implementazione.

## 8. Come spiegare il progetto al pubblico

P12 e P15 costruiscono un percorso in tre viste.

1. **Capire la regola.** Mostrare l’esempio A–D. Il visitatore sceglie la soglia e prova a prevedere il passo successivo. Evidenziare le fonti che hanno determinato ogni cambiamento.
2. **Confrontare le reti.** Usare le stesse posizioni dei nodi su entrambi i lati. Offrire avanzamento, pausa, ripristino e selezione di una configurazione. Distinguere con simboli e testo chi è iniziale, chi è esposto e chi ha condiviso.
3. **Leggere i risultati.** Mostrare le differenze per coppia insieme alla media e all’incertezza. Consentire il download della configurazione e dei dati sintetici. Una singola animazione non rappresenta l’intero esperimento.

**Prova di comprensione** — Chiedere a un lettore esterno al gruppo tecnico di spiegare perché D può ricevere la voce senza ripeterla, cosa cambia fra le due reti e perché un grafico non rivela le convinzioni delle persone. Se la risposta è ambigua, correggere la vista o la didascalia.

## 9. Articolo scientifico

**Titolo di lavoro** — *Community Structure and Narrative Sharing in Synthetic Social Networks: A Paired Threshold Simulation.*

| Sezione | Chi prepara la bozza | Materiale da includere |
|---|---|---|
| Sintesi e introduzione | P15, P01 | Domanda, risultato effettivo, incertezza e limite principale. Scrivere la sintesi dopo la verifica. |
| Studi precedenti | P04, P03 | Confronto con cascate, rinforzo sociale e analogia fisica. Specificare il contributo rispetto agli studi più vicini. |
| Modello | P05, P06 | Equazioni, generazione dei grafi, assunzioni e caso manuale. |
| Metodo sperimentale | P07, P08, P09 | Configurazioni, repliche, semi, criteri di esclusione e analisi. |
| Risultati | P09, P12 | Tabella dei controlli, confronto per coppie, analisi di sensibilità e prove fallite. |
| Verifica | P10, P11 | Ambiente, istruzioni di replica, discrepanze e correzioni. |
| Discussione ed etica | P03, P13, P14 | Differenza tra visibilità, condivisione, linguaggio e persuasione. Limiti di generalizzazione. |
| Disponibilità e contributi | P02, P15 | Versione del codice, accesso ai dati, contributi effettivi e uso di strumenti AI. |

P15 mantiene `paper/claims.csv` con una riga per affermazione centrale e colonne per fonte, ID esperimento, file, figura, revisore e limitazione. P01 verifica che il testo non estenda un risultato sulle reti simulate a popolazioni reali.

**Prime letture da discutere**

- Duncan J. Watts, [A simple model of global cascades on random networks](https://pubmed.ncbi.nlm.nih.gov/16578874/). P04 identifica la regola di soglia e annota le differenze rispetto alla soglia in numero assoluto del nostro modello.
- Damon Centola, [The spread of behavior in an online social network experiment](https://pubmed.ncbi.nlm.nih.gov/20813952/). P03 distingue comportamento osservato, rinforzo sociale e diffusione di contenuti.

Queste due letture sono un punto di partenza. Prima di rivendicare originalità, P04 documenta le ricerche bibliografiche, i lavori più simili e le differenze verificabili. Se il contributo consiste in una replica didattica, presentarlo come tale.

## 10. Estensioni da valutare separatamente

**Congelate fino a M4** — Nessun ramo o esperimento sulle estensioni di questa sezione può partire prima che M4 (risultati replicati) sia chiuso. Le idee si annotano in una issue con etichetta `extension`, senza lavoro collegato.

| Proposta | Responsabili | Condizione per procedere |
|---|---|---|
| Propaganda e linguaggio con spaCy | P14, P03, P13 | Definizione operativa, esempi annotati da due persone e valutazione su testi separati. Distinguere una citazione critica da un’adesione. |
| Memoria e isteresi | P04, P05, P09 | Aggiungere una regola reversibile e confrontare percorsi crescenti e decrescenti a parità di condizioni. La permanenza imposta dal primo modello sarebbe una prova circolare. |
| Topologia e K-teoria | P05, P06, P11 | Definire spazio, oggetti matematici e proprietà da misurare. Confrontare l’informazione ottenuta con semplici misure di rete. Se manca un vantaggio chiaro, documentare il limite. |
| Confronto empirico | P13, P03, P08 | Definire una misura osservabile compatibile, provenienza e permessi dei dati, protezioni e revisione etica pertinente prima della raccolta. |

## 11. Verifica finale prima di qualsiasi pubblicazione

- [ ] P01 conferma che il contributo dichiarato corrisponde ai risultati.
- [ ] P02 registra il consenso del gruppo sulla versione da diffondere e i contributi effettivi.
- [ ] P03 e P04 controllano terminologia, fonti e limiti dell’analogia.
- [ ] P05 e P06 verificano che equazioni e grafi corrispondano al codice.
- [ ] P07 e P08 consegnano configurazioni, manifesto e registro delle prove fallite.
- [ ] P09 controlla differenze, intervalli e separazione tra pilota e risultati principali.
- [ ] P10 e P11 riproducono il pacchetto in un ambiente pulito e archiviano l’esito.
- [ ] P12 verifica la corrispondenza tra dashboard, dati e articolo.
- [ ] P13 e P14 controllano che gli esempi siano sintetici e che la comunicazione non attribuisca convinzioni alle persone.
- [ ] P15 consegna articolo, guida, bibliografia e dichiarazione dei contributi per approvazione degli autori.
- [ ] Il gruppo approva separatamente licenze per codice, testi e dati, eventuale apertura del repository, archiviazione con DOI e invio a una rivista.

**Criterio conclusivo** — Una persona esterna deve poter ricostruire il confronto principale, spiegare il significato della differenza osservata e indicare almeno una conclusione che il modello non consente di trarre.
