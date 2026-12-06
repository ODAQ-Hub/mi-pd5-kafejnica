"""Kafejnīcas „Pupiņa” serveris: REST API un lapas faili.

Palaišana: python app.py, pēc tam pārlūkā http://127.0.0.1:5000
"""
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

# Mape, kurā atrodas šis fails (un shema.sql, sakuma_dati.sql, static/).
MAPE = Path(__file__).resolve().parent
STATIKA = MAPE / "static"

# Statiskos failus atdodam paši (skat. zemāk), tāpēc Flask iebūvēto static mapi izslēdzam.
app = Flask(__name__, static_folder=None)
app.config["KAFEJNICA_DB"] = "kafejnica.db"
# JSON atbildēs latviešu burtus rāda kā burtus, nevis kā \u kodus.
app.json.ensure_ascii = False

# Maksimālais klienta vārda garums (skaita kopā ar atstarpēm).
MAX_VARDS = 40
# Kurš statuss drīkst sekot kuram (P1: tikai pa vienam solim uz priekšu).
NAKAMAIS_STATUSS = {"jauns": "gatavo", "gatavo": "gatavs", "gatavs": "izsniegts"}
VISI_STATUSI = ("jauns", "gatavo", "gatavs", "izsniegts")


# ---------- Datu bāze ----------

def db_cels():
    """Datu bāzes faila ceļš. Nolasa katru reizi no jauna (testi to maina)."""
    cels = Path(app.config["KAFEJNICA_DB"])
    if not cels.is_absolute():
        cels = MAPE / cels
    return cels


def izveidot_db(cels):
    """Izveido jaunu datu bāzi: vispirms tabulas, tad sākuma dati."""
    db = sqlite3.connect(cels)
    try:
        db.executescript((MAPE / "shema.sql").read_text(encoding="utf-8"))
        db.executescript((MAPE / "sakuma_dati.sql").read_text(encoding="utf-8"))
        db.close()
    except Exception:
        # Ja neizdevās, izdzēšam pusgatavo failu, lai nākamreiz sāktu no jauna.
        db.close()
        cels.unlink(missing_ok=True)
        raise


def savienojums():
    """Atver savienojumu ar datu bāzi; ja faila vēl nav, to vispirms izveido."""
    cels = db_cels()
    # Pārbaudām PIRMS connect, jo connect neesošu failu izveidotu tukšu.
    if not cels.exists():
        izveidot_db(cels)
    db = sqlite3.connect(cels)
    # Rindas varēs lasīt pēc kolonnu nosaukumiem, piemēram, rinda["klients"].
    db.row_factory = sqlite3.Row
    # Ieslēdzam ārējo atslēgu pārbaudi (SQLite to katram savienojumam dara atsevišķi).
    db.execute("PRAGMA foreign_keys = ON")
    return db


# ---------- Palīgfunkcijas ----------

def kluda(teksts, kods):
    """Kļūdas atbilde formātā {"kluda": "..."} ar norādīto statusa kodu."""
    return jsonify({"kluda": teksts}), kods


def ir_vesels_skaitlis(vertiba):
    """True, ja vērtība ir vesels skaitlis (2.5, "2" un true neder)."""
    return isinstance(vertiba, int) and not isinstance(vertiba, bool)


def nolasit_pasutijumu(db, pasutijuma_id):
    """Nolasa pasūtījumu ar rindām un kopsummu. Ja tāda nav, atgriež None."""
    p = db.execute(
        "SELECT id, klients, statuss, izveidots FROM pasutijumi WHERE id = ?",
        (pasutijuma_id,),
    ).fetchone()
    if p is None:
        return None
    # Cenu ņemam no pasūtījuma rindas (cena pasūtīšanas brīdī), nevis no ēdienkartes.
    rindas = db.execute(
        "SELECT e.nosaukums, r.daudzums, r.cena_centi "
        "FROM pasutijuma_rindas AS r JOIN edieni AS e ON e.id = r.ediena_id "
        "WHERE r.pasutijuma_id = ? ORDER BY r.id",
        (pasutijuma_id,),
    ).fetchall()
    rindas = [dict(r) for r in rindas]
    return {
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "izveidots": p["izveidots"],
        "rindas": rindas,
        "kopsumma_centi": sum(r["daudzums"] * r["cena_centi"] for r in rindas),
    }


def parbaudit_pasutijumu(dati):
    """Pārbauda POST datus (bez datu bāzes).

    Atgriež (kluda, klients, rindas). Ja viss kārtībā, kluda ir None,
    klients ir vārds bez malu atstarpēm, rindas ir vārdnīca {ediena_id: daudzums}.
    """
    if not isinstance(dati, dict):
        return "Pieprasījumam jābūt JSON objektam.", None, None

    klients = dati.get("klients")
    if not isinstance(klients, str):
        return "Nav norādīts klienta vārds.", None, None
    if len(klients) > MAX_VARDS:
        return f"Klienta vārds nedrīkst būt garāks par {MAX_VARDS} rakstzīmēm.", None, None
    klients = klients.strip()
    if not klients:
        return "Klienta vārds nedrīkst būt tukšs.", None, None

    saraksts = dati.get("rindas")
    if not isinstance(saraksts, list) or not saraksts:
        return "Pasūtījumā jābūt vismaz vienam ēdienam.", None, None

    # P2: viena ēdiena daudzumus saskaitām vienā rindā.
    rindas = {}
    for rinda in saraksts:
        if not isinstance(rinda, dict):
            return "Katrai pasūtījuma rindai jābūt JSON objektam.", None, None
        ediena_id = rinda.get("ediena_id")
        daudzums = rinda.get("daudzums")
        if not ir_vesels_skaitlis(ediena_id):
            return "Ēdiena numuram jābūt veselam skaitlim.", None, None
        if not ir_vesels_skaitlis(daudzums) or not 1 <= daudzums <= 10:
            return "Daudzumam jābūt veselam skaitlim no 1 līdz 10.", None, None
        rindas[ediena_id] = rindas.get(ediena_id, 0) + daudzums

    for daudzums in rindas.values():
        if daudzums > 10:
            return "Viena ēdiena kopējais daudzums nedrīkst pārsniegt 10.", None, None

    return None, klients, rindas


# ---------- Lapas faili ----------

@app.get("/")
def sakums():
    return send_from_directory(STATIKA, "index.html")


@app.get("/style.css")
def stils():
    return send_from_directory(STATIKA, "style.css")


@app.get("/app.js")
def skripts():
    return send_from_directory(STATIKA, "app.js")


@app.get("/galvene.jpg")
def galvenes_attels():
    """Attēls lapas galvenē (izmanto style.css)."""
    return send_from_directory(STATIKA, "galvene.jpg")


# ---------- REST API ----------

@app.get("/api/edieni")
def edienkarte():
    """Ēdienkarte: tikai pieejamie ēdieni (P3), pēc kategorijas un cenas."""
    db = savienojums()
    try:
        edieni = db.execute(
            "SELECT id, nosaukums, kategorija, cena_centi FROM edieni "
            "WHERE pieejams = 1 ORDER BY kategorija, cena_centi"
        ).fetchall()
    finally:
        db.close()
    return jsonify([dict(e) for e in edieni]), 200


@app.post("/api/pasutijumi")
def izveidot_pasutijumu():
    """Izveido jaunu pasūtījumu."""
    teksts, klients, rindas = parbaudit_pasutijumu(request.get_json(silent=True))
    if teksts:
        return kluda(teksts, 400)

    db = savienojums()
    try:
        # Pārbaudām, vai katrs ēdiens eksistē un ir pieejams; atceramies tā cenu.
        cenas = {}
        for ediena_id in rindas:
            e = db.execute(
                "SELECT nosaukums, cena_centi, pieejams FROM edieni WHERE id = ?",
                (ediena_id,),
            ).fetchone()
            if e is None:
                return kluda(f"Ēdiens ar numuru {ediena_id} neeksistē.", 400)
            if e["pieejams"] != 1:
                return kluda(f"Ēdiens „{e['nosaukums']}” šobrīd nav pieejams.", 400)
            cenas[ediena_id] = e["cena_centi"]

        # P4: pasūtījumu un rindas saglabājam vienā transakcijā ("viss vai nekas").
        # Ja kaut kas neizdodas, "with db" atceļ visas izmaiņas.
        with db:
            kursors = db.execute("INSERT INTO pasutijumi (klients) VALUES (?)", (klients,))
            pasutijuma_id = kursors.lastrowid
            for ediena_id, daudzums in rindas.items():
                db.execute(
                    "INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
                    "VALUES (?, ?, ?, ?)",
                    (pasutijuma_id, ediena_id, daudzums, cenas[ediena_id]),
                )
    finally:
        db.close()

    kopsumma = sum(daudzums * cenas[ediena_id] for ediena_id, daudzums in rindas.items())
    return jsonify({
        "id": pasutijuma_id,
        "klients": klients,
        "statuss": "jauns",
        "kopsumma_centi": kopsumma,
    }), 201


@app.get("/api/pasutijumi/<int:pasutijuma_id>")
def skatit_pasutijumu(pasutijuma_id):
    """Atgriež vienu pasūtījumu."""
    db = savienojums()
    try:
        pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()
    if pasutijums is None:
        return kluda(f"Pasūtījums Nr. {pasutijuma_id} nav atrasts.", 404)
    return jsonify(pasutijums), 200


@app.patch("/api/pasutijumi/<int:pasutijuma_id>")
def mainit_statusu(pasutijuma_id):
    """Maina pasūtījuma statusu tikai pa vienam solim uz priekšu (P1)."""
    dati = request.get_json(silent=True)
    jaunais = dati.get("statuss") if isinstance(dati, dict) else None

    db = savienojums()
    try:
        p = db.execute(
            "SELECT statuss FROM pasutijumi WHERE id = ?", (pasutijuma_id,)
        ).fetchone()
        if p is None:
            return kluda(f"Pasūtījums Nr. {pasutijuma_id} nav atrasts.", 404)
        if jaunais not in VISI_STATUSI:
            return kluda("Nezināms statuss. Atļauti: " + ", ".join(VISI_STATUSI) + ".", 400)
        pasreizejais = p["statuss"]
        if NAKAMAIS_STATUSS.get(pasreizejais) != jaunais:
            return kluda(f"Statusu nevar mainīt no „{pasreizejais}” uz „{jaunais}”.", 400)

        with db:
            db.execute(
                "UPDATE pasutijumi SET statuss = ? WHERE id = ?", (jaunais, pasutijuma_id)
            )
        pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()
    return jsonify(pasutijums), 200


@app.errorhandler(404)
def nav_atrasts(e):
    """API adresēm (/api/...) kļūdu atgriež JSON formātā, citām – parasto lapu."""
    if request.path.startswith("/api/"):
        return kluda("Nav atrasts.", 404)
    return e


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
