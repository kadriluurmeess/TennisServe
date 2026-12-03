# TennisServe

**Project E7: Serve Performance and Match Outcomes in Tennis: A Focus on Kanepi and Kontaveit**

Meeskond: Kadri Luurmees ja Triin Aabreldaal.

Projekt uurib esimese servi õnnestumisprotsendi ning esimeselt ja teiselt servilt võidetud punktide seost mängu võitmisega. Lisaks võrdleme Kaia Kanepi ja Anett Kontaveidi servi- ja tõrjenäitajaid ning võiduprotsente sarnase edetabelikohaga mängijatega, arvestades väljakukatet ja vastaste tugevust.

Tahtsime näha, millised servi- ja tõrjenäitajad erinevad võitjatel ja kaotajatel kõige rohkem. Selleks võrdleme ka oma servil ja vastase servil võidetud punktide osakaalu savil, murul ja kõvakattel. Tulemused aitavad treeneril otsustada, mida mängu järel lähemalt vaadata.

## Andmed

Allikas: [TennisMyLife – Tennis Match Database](https://stats.tennismylife.org/tennis-match-database).

Kasutame kuut WTA üksikmängude aastafaili: `2018_wta.csv` kuni `2023_wta.csv`. Üks algandmestiku rida kirjeldab ühte mängu ning sisaldab nii võitja kui ka kaotaja andmeid.

2026-11-08 algallikast alla laaditud failides kontrollitud maht: **14 776 rida ja 50 veergu** enne puhastamist. Kõigil kuuel failil on samad veerud samas järjekorras.

| Aasta | Ridade arv | Veergude arv |
| --- | ---: | ---: |
| 2018 | 2756 | 50 |
| 2019 | 2743 | 50 |
| 2020 | 1276 | 50 |
| 2021 | 2597 | 50 |
| 2022 | 2594 | 50 |
| 2023 | 2810 | 50 |
| Kokku | 14776 | 50 |

TennisMyLife'i avalikud kasutustingimused lubavad isiklikku, õppe- ja mitteärilist uurimiskasutust, kuid ei luba CSV-toorfailide edasijagamist. Seetõttu laadib skript andmed otse algallikast kasutaja arvuti `data/raw/` kausta. See kaust on `.gitignore` failis ja algandmeid repositooriumis ei avaldata.

## Failid

- [Projektijoonised.ipynb](Projektijoonised.ipynb) – postri tabelid ja joonised.
- `andmete_ulevaade.ipynb` – esmane ülevaade andmetest.
- `download_data.py` – laadib algandmed kausta `data/raw/`.
- `requirements.txt` – projekti Pythoni paketid.
- `IDS2026_HW10.ipynb` – andmete puhastamine, servi ja tõrje võrdlus,
  2023. aasta kontroll ning graafikud.

## Kuidas analüüsi korrata

Klooni repo ja käivita selle kaustas järgmised käsud.

```bash
python -m pip install -r requirements.txt
jupyter lab
```

Ava `IDS2026_HW10.ipynb` ja käivita kõik lahtrid ülalt alla.
Notebook loeb andmed otse TennisMyLife’ist, seega on vaja internetiühendust.

## Lõppanalüüs

`final_analysis.py` loob tabelid ja kolm vektorgraafikut kausta `results/`.

```bash
python -m pip install -r requirements.txt
python final_analysis.py
```

Skript kasutab varem alla laaditud faile kaustast `data/raw/` ja laadib puuduvad
failid algallikast. Osakaalud arvutatakse igas kohtumises eraldi ja keskmistatakse
mängude lõikes. Tõrjel võidetud punktide osakaal on 100% miinus vastase
servipunktide võiduprotsent. Puhastus järgib HW10 filtreid.

Mõlema Eesti mängija võrdlusrühm koosneb teiste WTA mängijate kohtumistest.
Võrdluskihid moodustame aasta ja mängija WTA edetabelivahemiku põhjal
(1–10, 11–25, 26–50, 51–100, 101–150, 151–200, 201+). Lisame kas väljaku
katte, vastase edetabelivahemiku või mõlemad. Võrdluskihi keskmine saab sama
kaalu kui Eesti mängija vastava kihi mängude osakaal. Kõigi nelja variandi
puhul kasutame samu Eesti mängija kohtumisi. Kaasame täiskihid, kus on vähemalt
viis võrdlusrühma mängijavaatlust. Võrdlusrühmast jätame välja mõlemad Eesti
mängijad ja konkreetse sihtmängija vastased tema enda kohtumistes.

- `results/general.csv` – võitjate ja kaotajate keskmised ning vahed katte kaupa.
- `results/comparison.csv` – mõlema mängija keskmised, kaalutud võrdlusrühma
  keskmised ja vahed protsendipunktides. `peer_player_matches` loendab
  võrdlusrühma mängijavaatlusi, seega üks kohtumine võib anda kaks vaatlust.
- `results/coverage.csv` – puhastatud, täielike tunnustega ja võrdluses
  kasutatud kohtumiste arv mängija kaupa.
- `results/*.pdf` – lõppanalüüsi vektorgraafikud.

Täiskohandusega võrdluses oli Kanepi võiduprotsent 47,7% vs võrdlusrühma
45,9% (128 mängu), Kontaveidil 62,4% vs 57,4% (234 mängu). Need erinevused
kirjeldavad valimit ning sõltuvad edetabelivahemikest ja andmete katvusest.

