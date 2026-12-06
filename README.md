# Kafejnīca „Pupiņa”: pasūtījumu lietotne

Vienkārša tīmekļa lietotne kafejnīcai. Klients pārlūkā redz ēdienkarti, izvēlas ēdienus
un daudzumu, ievada vārdu un nosūta pasūtījumu, bet pēc pasūtījuma numura var pārbaudīt
tā statusu. Barista maina statusu ar REST API.

Visas prasības ir failā [`prasibas.md`](prasibas.md).

## Tehnoloģijas

| Slānis | Tehnoloģija |
|---|---|
| Saskarne | HTML, CSS, parasts JavaScript (`fetch`), bez bibliotēkām |
| Serveris un REST API | Python 3 + Flask |
| Datu bāze | SQLite (Python iebūvētais modulis `sqlite3`) |

## Uzstādīšana (Windows, PowerShell)

Komandas izpilda projekta mapē.

1. **Projekta Python vide.** Mapē `.venv` ir atsevišķa Python vide šim projektam.
   Ja mapes `.venv` nav, to izveido:

   ```
   python -m venv .venv
   ```

2. **Flask instalēšana** (tikai projekta vidē `.venv`, nevis visā datorā):

   ```
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

> **Svarīgi:** Flask ir instalēts tikai `.venv`. Tāpēc komandām, kurām vajag Flask
> (`app.py` un `testi.py`), raksta `.venv\Scripts\python.exe`, nevis vienkārši `python`.
> Cits variants: vienreiz terminālī izpildi `.venv\Scripts\Activate.ps1` (rindas sākumā
> parādās `(.venv)`), un pēc tam der arī `python`.

## Lietotnes palaišana

```
.venv\Scripts\python.exe app.py
```

Pēc tam pārlūkā atver **http://127.0.0.1:5000**. Serveri aptur ar `Ctrl+C`.

Pirmajā palaišanas reizē automātiski izveidojas datu bāzes fails `kafejnica.db`
(izpildot `shema.sql` un `sakuma_dati.sql`). Ja gribi sākt no jauna ar sākuma datiem,
aptur serveri un izdzēs `kafejnica.db`, nākamreiz tas izveidosies no jauna.
Šis fails netiek glabāts Git (skat. `.gitignore`).

## Testi

| Komanda | Ko pārbauda |
|---|---|
| `.venv\Scripts\python.exe testi.py` | Visi 26 testi |
| `.venv\Scripts\python.exe testi.py db` | Datu bāzes shēma (7) |
| `.venv\Scripts\python.exe testi.py sql` | SQL vaicājumi (3) |
| `.venv\Scripts\python.exe testi.py api` | REST API (13) |
| `.venv\Scripts\python.exe testi.py ui` | Saskarnes faili (3) |

Testi izmanto pagaidu datu bāzes un failu `kafejnica.db` neaiztiek.
Grupām `db` un `sql` Flask nav vajadzīgs, tās darbojas arī ar `python testi.py db`.

**SQL vaicājuma izpilde ar sākuma datiem** (der arī parastais `python`):

```
python palaist_sql.py vaicajumi/v1.sql
```

## Failu struktūra

```
mi-pd5-kafejnica/
├── app.py              Serveris: REST API un lapas failu atdošana (Flask)
├── shema.sql           Datu bāzes tabulas un ierobežojumi
├── sakuma_dati.sql     Sākuma dati: 8 ēdieni, 5 pasūtījumi, 10 rindas (nemaina)
├── vaicajumi/
│   ├── v1.sql          Pieejamie ēdieni pēc kategorijas un cenas
│   ├── v2.sql          Katra pasūtījuma kopsumma
│   └── v3.sql          Trīs visvairāk pārdotie ēdieni
├── static/
│   ├── index.html      Lapas saturs: ēdienkarte, pasūtījuma forma, statusa pārbaude
│   ├── style.css       Lapas izskats (arī telefonam)
│   └── app.js          Lapas darbības: ielādē ēdienkarti, sūta pasūtījumu, pārbauda statusu
├── testi.py            Automātiskie testi (nemaina)
├── palaist_sql.py      Palīgrīks SQL vaicājuma izpildei (nemaina)
├── requirements.txt    Vajadzīgā bibliotēka: Flask
├── prasibas.md         Lietotnes prasības
├── AGENTS.md           Norādījumi MI aģentam (nemaina)
└── kafejnica.db        Datu bāze (izveidojas automātiski, nav Git)
```

## REST API

Visi pieprasījumi un atbildes ir JSON formātā. Naudas summas ir **centos**.
Kļūdas gadījumā atbilde ir `{"kluda": "<paskaidrojums latviski>"}`.

| Metode | Adrese | Ko dara | Statusa kodi |
|---|---|---|---|
| GET | `/api/edieni` | Ēdienkarte: tikai pieejamie ēdieni, kārtoti pēc kategorijas un cenas | 200 |
| POST | `/api/pasutijumi` | Izveido pasūtījumu | 201 izveidots, 400 kļūda datos |
| GET | `/api/pasutijumi/<id>` | Viens pasūtījums ar rindām un kopsummu | 200, 404 nav atrasts |
| PATCH | `/api/pasutijumi/<id>` | Maina statusu tikai pa vienam solim: `jauns` → `gatavo` → `gatavs` → `izsniegts` | 200, 400 neatļauta maiņa, 404 nav atrasts |

**Pieprasījuma piemēri:**

```json
POST /api/pasutijumi
{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}, {"ediena_id": 7, "daudzums": 1}]}

→ 201
{"id": 6, "klients": "Marta", "statuss": "jauns", "kopsumma_centi": 1030}
```

```json
PATCH /api/pasutijumi/5
{"statuss": "gatavo"}
```

**POST noteikumi:** vārds nav tukšs un nav garāks par 40 rakstzīmēm (atstarpes malās
noņem); vismaz viens ēdiens; katrs ēdiens eksistē un ir pieejams; daudzums ir vesels
skaitlis 1–10. Ja viens ēdiens norādīts vairākās rindās, daudzumus saskaita (kopā ne vairāk
par 10). Kļūdas gadījumā nekas netiek saglabāts. Katrai rindai saglabā ēdiena cenu
pasūtīšanas brīdī.

Lapas faili: `GET /` atgriež `static/index.html`, `GET /style.css` un `GET /app.js`
atgriež attiecīgos failus.


### IZMAKSAS ##
Pēc sesijas žurnāla projekts līdz šim izmantoja ap 6,8 miljoniem tokenu. Pēc Opus 5.5 cenām tas ir ap $7,40 (aptuveni 6,8 €).

Tokeni un izmaksas

Saskaitīju visas 75 Claude atbildes šajā sesijā. Visas ir no modeļa claude-opus-5-5.

┌────────────────┬──────────────────────────────┬────────┬─────────┬──────────┐
│  Tokenu veids  │        Ko tas nozīmē         │ Tokeni │  Cena   │ Izmaksas │
│                │                              │        │ par 1 M │          │
├────────────────┼──────────────────────────────┼────────┼─────────┼──────────┤
│ Ievade         │ Jauns teksts, ko es izlasīju │ 184    │ $4,00   │ $0,00    │
├────────────────┼──────────────────────────────┼────────┼─────────┼──────────┤
│                │ Teksts, kas pirmo reizi      │        │         │          │
│ Kešatmiņas     │ saglabāts uz 5 min, lai to   │ 976    │ $5,00   │ $4,88    │
│ ierakstīšana   │ nebūtu jāmaksā pilnā cenā    │ 851    │         │          │
│                │ vēlreiz                      │        │         │          │
├────────────────┼──────────────────────────────┼────────┼─────────┼──────────┤
│ Kešatmiņas     │ Jau saglabātās sarunas       │ 5 782  │ $0,20   │ $1,16    │
│ nolasīšana     │ atkārtota lasīšana           │ 209    │         │          │
├────────────────┼──────────────────────────────┼────────┼─────────┼──────────┤
│ Izvade         │ Tas, ko es uzrakstīju:       │ 67 588 │ $20,00  │ $1,35    │
│                │ atbildes, kods, komandas     │        │         │          │
├────────────────┼──────────────────────────────┼────────┼─────────┼──────────┤
│ Kopā           │                              │ 6 826  │         │ ≈ $7,39  │
│                │                              │ 832    │         │          │
└────────────────┴──────────────────────────────┴────────┴─────────┴──────────┘

Kāpēc tik daudz tokenu: ar katru jaunu ziņu es izlasu visu iepriekšējo sarunu no jauna, ieskaitot failus un testu rezultātus. Lielākā daļa no tā ir kešatmiņas nolasīšana, kas ir 20 reizes lētāka par parastu ievadi. Bez kešatmiņas tas pats darbs maksātu vairāk nekā $25.