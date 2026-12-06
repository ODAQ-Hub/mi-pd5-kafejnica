# Uzvedņu veidnes darbam ar MI aģentu

Trīs atkārtoti izmantojamas veidnes. Nokopē vajadzīgo veidni, aizstāj laukus `<...>`
ar saviem vārdiem un izdzēs rindas, kas nav vajadzīgas.

**Aizpildāmie lauki:**

| Lauks | Ko tur rakstīt | Piemērs |
|---|---|---|
| `<uzdevums>` | Ko vajag izdarīt, vienā teikumā | Pievienot statusa maiņas lapu baristam |
| `<prasību sadaļas>` | Kuras `prasibas.md` sadaļas izlasīt | „REST API”, „Precizējumi” |
| `<faili>` | Kurus failus drīkst mainīt vai izveidot | `app.py` |
| `<aizliegtie faili>` | Kurus failus nedrīkst aiztikt | `testi.py`, `shema.sql` |
| `<ierobežojumi>` | Ko nedrīkst darīt vai kas jāievēro | Bez ārējām bibliotēkām |
| `<testa komanda>` | Ar ko pārbaudīt rezultātu | `.venv\Scripts\python.exe testi.py api` |
| `<pārbaude pārlūkā>` | Ko pārbaudīt ar rokām | Atvērt `http://127.0.0.1:5000` un pasūtīt |

---

## 1. Plāns pirms koda

**Kad lietot:** pirms lielāka darba, kad gribi saprast, ko aģents darīs, pirms viņš kaut ko
maina. Pēc plāna apstiprināšanas izmanto 2. veidni.

```
Izlasi prasibas.md sadaļas <prasību sadaļas> un failus <faili>.
NERAKSTI KODU un nemaini failus.

Uzdevums: <uzdevums>.

Uzraksti plānu:
1) kurus failus mainīsi vai izveidosi un ko katrs darīs;
2) kādas funkcijas vai daļas būs katrā failā;
3) kā tiks ievērotas prasības un precizējumi: <prasības, piemēram, P1–P4>;
4) kuri testi to pārbaudīs (<testa komanda>) un ko testi nepārbauda;
5) kas prasībās nav skaidrs – uzdod līdz <skaits> jautājumiem.

Raksti vienkāršā valodā cilvēkam bez programmēšanas pieredzes.
```

---

## 2. Jauna funkcionalitāte ar ierobežojumiem un testiem

**Kad lietot:** kad plāns ir apstiprināts un jāuzraksta jauns kods.

```
Plāns apstiprināts. <uzdevums>.

Prasības: prasibas.md sadaļa <prasību sadaļas>.
Maini vai izveido TIKAI: <faili>.
Nemaini: <aizliegtie faili>.
Ierobežojumi: <ierobežojumi>.
Ja bez cita faila maiņas nevar, vispirms paskaidro, kāpēc, un pajautā.

Kad pabeidz, palaid: <testa komanda>.
Ja tests neizdodas, labo <faili>, nevis testus.

Beigās uzraksti:
- kurus failus mainīji un ko tie dara;
- kura koda daļa atbilst kuram testam;
- ko testi nepārbauda un kā to pārbaudīt ar rokām: <pārbaude pārlūkā>.
```

---

## 3. Precīza izmaiņa vienā failā

**Kad lietot:** neliels, skaidri aprakstīts labojums, piemēram, krāsa, teksts vai viena
pārbaude.

```
Maini TIKAI failu <fails>.
Prasība: <precīzi, kas jāmaina, piemēram, „pogas krāsa #6f4e37, zem peles tumšāka”>.
Nemaini <ko nedrīkst mainīt, piemēram, HTML, JavaScript un klašu nosaukumus>.

Ja kaut kas no prasības jau ir izpildīts, nemaini to, tikai pasaki.
Pēc izmaiņas palaid: <testa komanda>.
Parādi, kuras rindas mainīji (pirms un pēc), un paskaidro, ko tās dara.
```

---

## Padomi

- Viena uzvedne – viens uzdevums. Lielu darbu sadali: vispirms 1. veidne, tad 2.
- Vienmēr nosauc failus. Ja failu nenosauc, aģents pirms maiņas jautās.
- Testu komandām vajag Flask, tāpēc raksti `.venv\Scripts\python.exe`, nevis `python`
  (skat. `README.md`).
- Pēc katra soļa pārbaudi pats: palaid testus un apskati lapu pārlūkā.
