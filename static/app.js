// Kafejnīcas „Pupiņa” lapas darbības: ēdienkarte, pasūtīšana, statusa pārbaude.
"use strict";

// Kategoriju virsraksti un secība ēdienkartē.
const KATEGORIJAS = {
  "dzēriens": "Dzērieni",
  "ēdiens": "Ēdieni",
  "deserts": "Deserti",
};

// Statusi saprotamā tekstā (precizējums: statusu rāda cilvēkam saprotami).
const STATUSI = {
  "jauns": "Pieņemts, gaida rindā",
  "gatavo": "Tiek gatavots",
  "gatavs": "Gatavs, vari saņemt",
  "izsniegts": "Izsniegts",
};

// Lapas elementi, ar kuriem strādājam.
const edienkarteZinojums = document.getElementById("edienkarte-zinojums");
const edienkarteSaraksts = document.getElementById("edienkarte-saraksts");
const pasutijumaForma = document.getElementById("pasutijuma-forma");
const klientsLauks = document.getElementById("klients");
const kopsummaTeksts = document.getElementById("kopsumma");
const pasutitPoga = document.getElementById("pasutit-poga");
const pasutijumaZinojums = document.getElementById("pasutijuma-zinojums");
const statusaForma = document.getElementById("statusa-forma");
const pasutijumaNrLauks = document.getElementById("pasutijuma-nr");
const statusaRezultats = document.getElementById("statusa-rezultats");

// Centus pārvērš tekstā "12,34 €".
function formatetCenu(centi) {
  return (centi / 100).toFixed(2).replace(".", ",") + " €";
}

// Parāda paziņojumu; veids ir "kluda" (sarkans) vai "veiksme" (zaļš).
function radit(elements, teksts, veids) {
  elements.textContent = teksts;
  elements.className = veids || "";
}

// Visi ēdienkartes daudzuma lauki.
function daudzumaLauki() {
  return edienkarteSaraksts.querySelectorAll("input[data-id]");
}

// ---------- Ēdienkarte ----------

// Izveido vienu ēdienkartes rindu: nosaukums, cena, daudzuma lauks.
function izveidotEdienaRindu(ediens) {
  const rinda = document.createElement("div");
  rinda.className = "ediens";

  const laukaId = "daudzums-" + ediens.id;

  const etikete = document.createElement("label");
  etikete.htmlFor = laukaId;
  const nosaukums = document.createElement("span");
  nosaukums.textContent = ediens.nosaukums;
  const cena = document.createElement("span");
  cena.className = "cena";
  cena.textContent = formatetCenu(ediens.cena_centi);
  etikete.append(nosaukums, cena);

  const lauks = document.createElement("input");
  lauks.type = "number";
  lauks.id = laukaId;
  lauks.min = "0";
  lauks.max = "10";
  lauks.step = "1";
  lauks.value = "0";
  lauks.inputMode = "numeric";
  // Ēdiena numuru un cenu glabājam pie lauka, lai vēlāk varētu tos nolasīt.
  lauks.dataset.id = ediens.id;
  lauks.dataset.cena = ediens.cena_centi;
  // Mainot daudzumu, uzreiz pārrēķina kopsummu.
  lauks.addEventListener("input", atjaunotKopsummu);

  rinda.append(etikete, lauks);
  return rinda;
}

// Ielādē ēdienkarti no servera un parāda to, sagrupētu pa kategorijām.
async function ieladetEdienkarti() {
  let edieni;
  try {
    const atbilde = await fetch("/api/edieni");
    if (!atbilde.ok) {
      throw new Error("Servera kļūda");
    }
    edieni = await atbilde.json();
  } catch (e) {
    radit(edienkarteZinojums, "Neizdevās ielādēt ēdienkarti. Pamēģini pārlādēt lapu.", "kluda");
    return;
  }

  edienkarteSaraksts.textContent = "";
  for (const kategorija of Object.keys(KATEGORIJAS)) {
    const sajaKategorija = edieni.filter((e) => e.kategorija === kategorija);
    if (sajaKategorija.length === 0) {
      continue;
    }
    const virsraksts = document.createElement("h3");
    virsraksts.textContent = KATEGORIJAS[kategorija];
    edienkarteSaraksts.append(virsraksts);
    for (const ediens of sajaKategorija) {
      edienkarteSaraksts.append(izveidotEdienaRindu(ediens));
    }
  }

  if (edienkarteSaraksts.children.length === 0) {
    radit(edienkarteZinojums, "Šobrīd ēdienkartē nav neviena ēdiena.");
  } else {
    edienkarteZinojums.hidden = true;
  }
}

// ---------- Pasūtīšana ----------

// Pārrēķina un parāda tekstu "Kopā: ...".
function atjaunotKopsummu() {
  let kopa = 0;
  for (const lauks of daudzumaLauki()) {
    const daudzums = Number(lauks.value);
    if (Number.isFinite(daudzums) && daudzums > 0) {
      kopa += daudzums * Number(lauks.dataset.cena);
    }
  }
  kopsummaTeksts.textContent = "Kopā: " + formatetCenu(kopa);
}

// Notīra formu pēc veiksmīga pasūtījuma.
function notiritFormu() {
  klientsLauks.value = "";
  for (const lauks of daudzumaLauki()) {
    lauks.value = "0";
  }
  atjaunotKopsummu();
}

// Nospiežot "Pasūtīt", nosūta pasūtījumu serverim.
async function pasutit(notikums) {
  // Neļaujam pārlūkam pārlādēt lapu (formas noklusējuma uzvedība).
  notikums.preventDefault();

  // Ņemam tikai tos ēdienus, kuru daudzums nav 0.
  // Nederīgus daudzumus (piemēram, 15) sūtām tāpat – serveris paskaidros kļūdu.
  const rindas = [];
  for (const lauks of daudzumaLauki()) {
    if (lauks.value === "" || Number(lauks.value) === 0) {
      continue;
    }
    rindas.push({ ediena_id: Number(lauks.dataset.id), daudzums: Number(lauks.value) });
  }

  // Kamēr gaidām atbildi, poga nav spiežama (lai nenosūtītu divreiz).
  pasutitPoga.disabled = true;
  radit(pasutijumaZinojums, "Sūta pasūtījumu…");
  try {
    const atbilde = await fetch("/api/pasutijumi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ klients: klientsLauks.value, rindas: rindas }),
    });
    const dati = await atbilde.json();
    if (atbilde.ok) {
      radit(
        pasutijumaZinojums,
        "Pasūtījums Nr. " + dati.id + " pieņemts. Kopā " + formatetCenu(dati.kopsumma_centi) + ".",
        "veiksme"
      );
      notiritFormu();
      // Ērtībai ieliekam numuru statusa pārbaudes laukā.
      pasutijumaNrLauks.value = dati.id;
    } else {
      radit(pasutijumaZinojums, dati.kluda || "Pasūtījumu neizdevās nosūtīt.", "kluda");
    }
  } catch (e) {
    radit(pasutijumaZinojums, "Neizdevās sazināties ar serveri.", "kluda");
  } finally {
    pasutitPoga.disabled = false;
  }
}

// ---------- Statusa pārbaude ----------

// Parāda pasūtījuma statusu, rindas ar cenām un kopsummu.
function raditPasutijumu(p) {
  statusaRezultats.textContent = "";

  const virsraksts = document.createElement("p");
  virsraksts.textContent = "Pasūtījums Nr. " + p.id + " (" + p.klients + ")";

  const statuss = document.createElement("p");
  const statusaTeksts = document.createElement("strong");
  statusaTeksts.textContent = STATUSI[p.statuss] || p.statuss;
  statuss.append("Statuss: ", statusaTeksts);

  const saraksts = document.createElement("ul");
  saraksts.className = "rindas";
  for (const r of p.rindas) {
    const li = document.createElement("li");
    const kreisa = document.createElement("span");
    kreisa.textContent = r.nosaukums + " × " + r.daudzums;
    const laba = document.createElement("span");
    laba.className = "cena";
    laba.textContent = formatetCenu(r.cena_centi) + " gab. = " + formatetCenu(r.daudzums * r.cena_centi);
    li.append(kreisa, laba);
    saraksts.append(li);
  }

  const kopa = document.createElement("p");
  kopa.className = "kopsumma";
  kopa.textContent = "Kopā: " + formatetCenu(p.kopsumma_centi);

  statusaRezultats.append(virsraksts, statuss, saraksts, kopa);
}

// Nospiežot "Pārbaudīt", ielādē pasūtījumu pēc numura.
async function parbauditStatusu(notikums) {
  notikums.preventDefault();
  const numurs = pasutijumaNrLauks.value.trim();
  const zinojums = document.createElement("p");
  statusaRezultats.textContent = "";
  statusaRezultats.append(zinojums);

  if (numurs === "") {
    radit(zinojums, "Ievadi pasūtījuma numuru.", "kluda");
    return;
  }

  radit(zinojums, "Meklē pasūtījumu…");
  try {
    const atbilde = await fetch("/api/pasutijumi/" + encodeURIComponent(numurs));
    if (atbilde.status === 404) {
      radit(zinojums, "Pasūtījums nav atrasts", "kluda");
      return;
    }
    const dati = await atbilde.json();
    if (!atbilde.ok) {
      radit(zinojums, dati.kluda || "Neizdevās pārbaudīt pasūtījumu.", "kluda");
      return;
    }
    raditPasutijumu(dati);
  } catch (e) {
    radit(zinojums, "Neizdevās sazināties ar serveri.", "kluda");
  }
}

// ---------- Palaišana ----------

pasutijumaForma.addEventListener("submit", pasutit);
statusaForma.addEventListener("submit", parbauditStatusu);
ieladetEdienkarti();
