# Økologisk landbruk i Norge – statistikk

Dashbordet bak **[okologiskitall.no](https://okologiskitall.no)**. Det samler statistikk om økologisk
landbruk i Norge på ett sted: areal og gårder, produksjon, fylker (med kart), vare for vare, marked,
Europa og målet om 10 % økologisk jordbruksareal innen 2032. Dashbordet er laget for alle som er
interessert i økologisk landbruk, men mest for produsenter og fagpersoner.

På **[okologiskitall.no/publikasjoner](https://okologiskitall.no/publikasjoner/)** ligger i tillegg et bibliotek
med lenker til norske publikasjoner om økologisk landbruk, sortert etter type og tema. Listen står i
`data/publikasjoner.csv`. På **[okologiskitall.no/publikasjoner/nettverk](https://okologiskitall.no/publikasjoner/nettverk/)**
viser en nettverksanalyse hvordan publikasjonene henger sammen: hvem som siterer hvem, hvilke som bygger på
de samme kildene, og hvem som skriver sammen. Analysen står i `data/publikasjonsnettverk.json`.

På **[okologiskitall.no/nyheter](https://okologiskitall.no/nyheter/)** ligger nyheter og arrangementer om
økologisk landbruk i Norge, Norden, Europa og resten av verden: kildens tittel, en kort omtale på norsk og
lenke til kilden. Sakene står i `data/nyheter.json` og hentes av en KI-agent etter reglene i
[`dashbord/NYHETSAGENT.md`](dashbord/NYHETSAGENT.md).

På **[okologiskitall.no/sok](https://okologiskitall.no/sok/)** kan du søke i statistikken, publikasjonene,
nyhetene og arrangementene på én gang. Søkefeltet står i menyen øverst på alle sidene. Søket skjer i
nettleseren, og søkeregisteret lages på nytt hver gang siden publiseres.

Under hver figur kan du åpne «Vis tallene» og «Vis kildene». Kildene lenker til siden hos kilden der
tallene ligger, så du kan sjekke dem selv. Tallene dashbordet bygger på, ligger i `data/`, og de ferdige
datasettene i `dashbord/nettside/datasett/`.

## Kilder og vilkår

| Kilde | Hva dashbordet bruker | Vilkår |
|---|---|---|
| [Statistisk sentralbyrå](https://www.ssb.no/statbank/list/stjord), tabell 12661, 12662, 12663 og 04496 | Økologisk areal, gårder og jordbruksareal (landet og fylker), areal etter vekst, husdyr | CC BY 4.0 |
| [Landbruksdirektoratet](https://www.landbruksdirektoratet.no/nb/jordbruk/miljo-og-klima/okologisk-landbruk), årsrapportene om økologiske jordbruksvarer | Melk, kjøtt, egg, korn, frukt, grønnsaker og poteter, salg, salgskanaler og tilskudd | NLOD |
| [Debio](https://debio.no/statistikk/), årlig statistikk | Gårder inn og ut av ordningen, vekster | Publisert åpent på debio.no |
| [Eurostat](https://ec.europa.eu/eurostat/databrowser/view/org_cropar/default/table?lang=en), org_cropar og org_cropar_h2 | Økologisk andel i Europa og Norden | Fri gjenbruk med kildehenvisning |
| [FiBL](https://statistics.fibl.org/europe/retail-sales-europe.html) | Forbruk av økologisk mat per innbygger i europeiske land (29 tall for 2024, hentet 24.–25.10.2026) | Enkelttall med kilde, lenke og hentedato. Større uttrekk krever skriftlig tillatelse fra FiBL og ligger derfor ikke her. |
| [Kartverket](https://data.norge.no/en/datasets/cffde12f-3530-4406-9aa0-d6d4519ef077/administrative-enheter-fylker) via [robhop/fylker-og-kommuner](https://github.com/robhop/fylker-og-kommuner) | Fylkesgrenser | CC BY 4.0 |
| [Regjeringen](https://www.regjeringen.no/no/dokumenter/nasjonal-strategi-for-okologisk-jordbruk-2025-2032/id3097100/) | Målet om 10 % innen 2032 (Nasjonal strategi for økologisk jordbruk 2025–2032) | – |
| [d3](https://d3js.org) 7.9.0 | Figurene | ISC, se `dashbord/nettside/d3-LICENSE.txt` |

## Slik holdes tallene oppdatert

- **Hver mandag** henter GitHub nye tall fra SSB og Eurostat, bygger datasettene på nytt og publiserer
  siden hvis noe er endret (`.github/workflows/oppdater.yml`).
- **Én gang i året** (mars) legges tallene fra Landbruksdirektoratets rapport, Debio og FiBL inn for hånd.
- **Publikasjonsbiblioteket** (`data/publikasjoner.csv`) får forslag på hverdager fra en KI-agent (en planlagt
  oppgave i Claude) etter reglene i [`dashbord/PUBLIKASJONSAGENT.md`](dashbord/PUBLIKASJONSAGENT.md). Forslagene
  ligger i `data/publikasjoner_gjennomgang.json`, og ingenting legges inn før eieren har sagt ja.
- **Nettverksanalysen** av publikasjonene er et øyeblikksbilde fra 31. oktober 2026 og lages på nytt ved behov.
- **Nyhetene** oppdateres på hverdager av en KI-agent (en planlagt oppgave i Claude). Saker fra en fast
  kildeliste legges rett ut; andre saker legges i `data/nyheter_gjennomgang.json` til eieren har vurdert dem.

Mer om oppdateringen, mappene og kontrollen av tallene står i [`dashbord/README.md`](dashbord/README.md).

## Mappene

| Mappe | Innhold |
|---|---|
| `data/` | Kildetallene dashbordet bygges fra (CSV), listen over publikasjonene i biblioteket (`publikasjoner.csv`) med forslagene som venter på vurdering (`publikasjoner_gjennomgang.json`), nettverksanalysen av dem (`publikasjonsnettverk.json`), og nyhetene (`nyheter.json`) med listen over saker som venter på vurdering (`nyheter_gjennomgang.json`) |
| `dashbord/skript/` | Skriptene som henter tall og bygger datasettene og nettsiden (bare Python 3, ingen ekstra pakker) |
| `dashbord/side/` | Sidekoden: HTML, CSS og JavaScript |
| `dashbord/nettside/` | Den ferdige nettsiden som publiseres, med datasettene i `datasett/` |
| `dashbord/kart/` | Fylkesgrensene |

## Om dashbordet

Ansvarlig: Grønt arbeid Nordvik, org.nr. [936 885 403](https://virksomhet.brreg.no/nb/oppslag/enheter/936885403).
Kontaktadressen står nederst på nettsiden.

Dashbordet er laget med KI (Claude fra Anthropic). Tallene er hentet med skript og kontrollert mot
kildene, men sjekk kilden før du siterer et enkelttall.
