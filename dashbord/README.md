# Dashbordet «Økologisk landbruk i Norge»

Denne mappen inneholder alt dashbordet er laget av: datasettene det viser, sidekoden, skriptene som
henter og bygger tallene, og en ferdig nettsideversjon. Dashbordet finnes i to utgaver som bruker
nøyaktig samme sidekode og de samme datasettene:

- **Nettsiden okologiskitall.no** – publiseres fra GitHub-repoet
  [grontarbeid/okologiskitall](https://github.com/grontarbeid/okologiskitall).
- **Claude-dashbordet** – en privat utgave i Claude (lenken står i `claude-dashbord.json` i den lokale mappen).

Dashbordet har ni faner: Oversikt, Areal og gårder, Produksjon, Fylker (med kart, med eller uten karens), Vare for vare,
Marked, Europa, Mål og tilskudd, og Om tallene. Alle tall i teksten og alle figurer hentes fra
datasettene – ingen tall er skrevet inn i sidekoden – så siden oppdaterer seg selv når datasettene byttes.
Under hver figur ligger «Vis tallene» med en tabell og «Vis kildene» med lenke til kildens egen side.

Adressen `okologiskitall.no/2032` (mappen `nettside/2032/`) åpner fanen «Mål og tilskudd» direkte.
Kampanjeadressen økologisk2032.no peker dit.

Nettsiden har også et **publikasjonsbibliotek** på `okologiskitall.no/publikasjoner/` (mappen
`nettside/publikasjoner/`), med lenker til norske publikasjoner om økologisk landbruk. Menyen øverst
(«Statistikk | Publikasjoner | Nyheter») bytter mellom dashbordet, biblioteket og nyhetene. Under biblioteket
ligger nettverksanalysen av publikasjonene, `okologiskitall.no/publikasjoner/nettverk/`. En KI-agent (en planlagt
oppgave i Claude) ser etter nye publikasjoner på hverdager og foreslår dem for eieren etter reglene og kildelisten i
[`PUBLIKASJONSAGENT.md`](PUBLIKASJONSAGENT.md). Se «Publikasjonsbiblioteket» og «Nettverksanalysen av publikasjonene» under.

**Nyhetssiden** `okologiskitall.no/nyheter/` (mappen `nettside/nyheter/`) viser nyheter og arrangementer om
økologisk landbruk, med faner for de to, filter på område og tema, kildens tittel, en kort omtale på norsk og
lenke til kilden. Sakene står i `../data/nyheter.json`, og siden lages av `skript/lag_nyheter.py` fra malen
`side/nyheter.html`. En KI-agent (en planlagt oppgave i Claude) legger inn nye saker på hverdager etter reglene
og kildelisten i [`NYHETSAGENT.md`](NYHETSAGENT.md). Saker som eieren må vurdere først, ligger i
`../data/nyheter_gjennomgang.json` og vises ikke på nettsiden. Navnet i logoen er «Økologisk i tall og tekst».

**Søket** `okologiskitall.no/sok/` (mappen `nettside/sok/`) søker i statistikken, publikasjonene, nyhetene og
arrangementene på én gang. Søkefeltet står i menyen øverst på alle sidene. Søkeregisteret lages på nytt hver gang
nettsiden bygges, av `skript/lag_sok.py`. Se «Søket» under.

## Mappene

| Mappe / fil | Innhold |
|---|---|
| `side/` | Sidekoden: `index.html` (innhold og tekst), `oko.css` (utseende), `oko.js` (beregninger og figurer). Samme filer brukes i Claude-dashbordet. I tillegg malen `publikasjoner.html`, `bibliotek.css` og `bibliotek.js` for publikasjonsbiblioteket, og malen `nettverk.html`, `nettverk.css` og `nettverk.js` for nettverksanalysen, og malen `nyheter.html`, `nyheter.css` og `nyheter.js` for nyhetssiden (bare på nettsiden). |
| `nettside/` | Ferdig nettside: sidekoden + `dash-adapter.js`, `tema.css`, d3 (med lisensen i `d3-LICENSE.txt`), `2032/`, `publikasjoner/` (med `nettverk/`) og `datasett/`. Lages av `skript/lag_nettside.py`. |
| `nettside/datasett/` | De 24 datasettene dashbordet viser (CSV + `fylkeskart.json`), og `datasett.json` med tittel, kilde og periode for hvert. |
| `skript/oppdater_kilder.py` | Henter nye tall fra SSB (API-et PxWebApi v2) og Eurostat, og bygger datasett og nettside på nytt. |
| `skript/bygg_datasett.py` | Lager datasettene i `nettside/datasett/` fra kildefilene i `../data/`. |
| `skript/lag_nettside.py` | Pakker sidekoden inn i `nettside/index.html`, og kjører `lag_bibliotek.py`, `lag_nettverk_side.py`, `lag_nyheter.py` og `lag_sok.py`. |
| `skript/sist_oppdatert.py` | Datoen «Siden ble sist oppdatert …» nederst på hver side. Husker i `../data/sist_oppdatert.json` hvordan hver side så ut sist, og setter ny dato når noe er endret. |
| `skript/sosterlenke.py` | Lenken til søsternettstedet spisøkologisk.no i en smal stripe øverst på alle sidene. Utseendet står også der. |
| `skript/lag_sok.py` | Lager søkeregisteret `nettside/sok/sok.json` og søkesiden i `nettside/sok/` fra malen `side/sok.html` (med `sok.css` og `sok.js`), og søkefeltet i menyen på alle sidene. |
| `skript/lag_nettstedskart.py` | Lager `sitemap.xml` og `robots.txt` for Google og andre søkemotorer. **Kommer det en ny side, må den få en linje i `SIDER`** i skriptet. |
| `skript/lag_nyheter.py` | Lager nyhetssiden i `nettside/nyheter/` fra `../data/nyheter.json`. Feltene er forklart øverst i skriptet. |
| `NYHETSAGENT.md` | Reglene og kildelisten for KI-agenten som holder nyhetssiden oppdatert. |
| `PUBLIKASJONSAGENT.md` | Reglene og kildelisten for KI-agenten som foreslår nye publikasjoner til biblioteket. |
| `skript/lag_bibliotek.py` | Lager publikasjonsbiblioteket i `nettside/publikasjoner/` fra `../data/publikasjoner.csv`. |
| `skript/publikasjonsforslag.py` | Forslagene til biblioteket i `../data/publikasjoner_gjennomgang.json`: kontroll, dublettsjekk, og flytting inn i biblioteket når eieren har sagt ja. Kommandoene er forklart øverst i skriptet. |
| `skript/lag_nettverk_side.py` | Lager nettverkssiden i `nettside/publikasjoner/nettverk/` fra `../data/publikasjonsnettverk.json`. |
| `skript/lag_fylkeskart.sh` | Lager fylkeskartet på nytt (bare ved ny fylkesreform). |
| `kart/` | Fylkesgrensene (2024) i UTM sone 33. Kartverket, CC BY 4.0. |
| `nettside-oppsett/` | Kopi av arbeidsflyten som oppdaterer og publiserer nettsiden (bare i den lokale mappen; i repoet ligger den i `.github/workflows/oppdater.yml`). |
| `claude-dashbord.json` | Hvilke filer Claude-dashbordet bruker nå (bare i den lokale mappen). |

## Hvor ligger hva?

- **GitHub-repoet er hovedkopien av nettsiden.** Der oppdateres SSB- og Eurostat-tallene automatisk hver uke.
- **Den lokale mappen «Statistikk_Økologisk landbruk» er arkivet.** Den har i tillegg alle
  kildefilene som ikke skal ligge i et offentlig repo: rapportene (PDF), Debios regneark, FiBL-uttrekkene
  og FiBL/IFOAM-årboken (`kilder/` og de store `data/fibl_*`-filene).

Det offentlige repoet inneholder bare det som trengs for å bygge siden: `data/` med de tolv
kildefilene skriptene leser, listen over publikasjoner og nettverksanalysen av dem, og `dashbord/` uten `claude-dashbord.json` og
`nettside-oppsett/`.

## Årlig oppdatering

Tallene kommer én gang i året, de fleste i mars:

| Når | Kilde | Hvordan |
|---|---|---|
| Februar | FiBL/IFOAM (forbruk per innbygger) | For hånd: last ned nye tall fra statistics.fibl.org og be Claude oppdatere `data/fibl_*.csv`. Oppdater også hentedatoen i `KILDER.fibl` i `side/oko.js`. |
| Mars | SSB (areal, gårder, fylker, bruk, husdyr) | Automatisk: GitHub henter hver mandag. Lokalt: `python3 dashbord/skript/oppdater_kilder.py` |
| Mars | Landbruksdirektoratets rapport «Produksjon av økologiske jordbruksvarer» | For hånd: legg PDF-en i `kilder/landbruksdirektoratet/` og be Claude hente ut tallene etter samme mal som før og legge dem inn i `data/ldir_okologi_tidsserier.csv`. For frukt, grønt og poteter trengs andelen i teksten i kapittelet om poteter, grønnsaker og frukt, vedlegget med omsetning i alt, økologisk omsetning og andel per vare (i rapporten for 2025 heter det bare «Vedlegg») og pristabellene (økologisk, konvensjonell og differanse). |
| Mars | Debio (gårder inn og ut, vekster) | For hånd: last ned xlsx-filene fra debio.no/statistikk til `kilder/debio/` og be Claude gjøre dem om til `data/debio_*.csv`. |
| Høst | SSB (endelig jordbruksareal) og Eurostat (Europa og Norden) | Automatisk: samme som over. |

Etter en oppdatering for hånd:

1. Kjør `python3 dashbord/skript/oppdater_kilder.py` fra mappen «Statistikk_Økologisk landbruk» (eller
   fra roten av repoet). Skriptet henter SSB- og Eurostat-tallene, bygger datasettene og lager nettsiden
   på nytt. Har du bare oppdatert filer for hånd, holder det med `python3 dashbord/skript/bygg_datasett.py`
   og `python3 dashbord/skript/lag_nettside.py`.
2. Skriptet sjekker blant annet at fylkene summerer til landstallet, og stopper med en advarsel hvis noe ikke stemmer.
3. Nettsiden: be Claude legge de endrede filene i `data/` og `dashbord/` inn i GitHub-repoet. GitHub bygger
   og publiserer siden automatisk når endringene kommer inn.
4. Claude-dashbordet: be Claude om å «oppdatere dashbordet Økologisk landbruk i Norge med de nye
   datasettene i dashbord/nettside/datasett». Claude laster opp filene og bytter kildene; sidekoden
   trenger ikke endres.

Siste år, mål og nøkkeltall regnes ut på nytt automatisk. Målet (10 % av jordbruksarealet innen 2032,
fra Nasjonal strategi for økologisk jordbruk 2025–2032) står som en konstant øverst i `side/oko.js`.

## Publikasjonsbiblioteket

Biblioteket på `okologiskitall.no/publikasjoner/` lenker til norske publikasjoner om økologisk landbruk.
Publikasjonene ligger hos utgiverne. Biblioteket viser bare tittel, en kort beskrivelse med egne ord,
utgiver, år og lenken til utgiverens egen side.

- **Listen** står i `../data/publikasjoner.csv`, én rad per publikasjon. Kolonnene er forklart øverst i
  `skript/lag_bibliotek.py`: tittel, beskrivelse, forfattere, utgiver, år, kategori, underkategori, tema,
  språk, tilgang (gratis eller abonnement), lenke, datoen den ble lagt inn og datoen lenken sist ble kontrollert.
- **Menyen** sorterer etter hva slags dokument det er, ikke etter hvem som har gitt det ut:
  Politikk og styring, Regelverk og tilskudd, Rapporter fra forvaltningen, Forskning, Praktisk fagstoff,
  og Organisasjoner og næring, hver med underkategorier. En forskningsrapport som et direktorat har bestilt,
  er altså forskning. Kategoriene og de åtte temaene står i `KATEGORIER` og `TEMAER` i `skript/lag_bibliotek.py`.
  Underkategorier uten publikasjoner vises ikke i menyen.
- **Publikasjonsagenten** (en planlagt oppgave i Claude) ser etter nye publikasjoner på hverdager etter reglene og
  kildelisten i [`PUBLIKASJONSAGENT.md`](PUBLIKASJONSAGENT.md). Funnene legges som forslag i
  `../data/publikasjoner_gjennomgang.json`, som ikke vises på nettsiden. Ingenting kommer inn i biblioteket før eieren
  har sagt ja i samtalen kjøringen oppretter, for eksempel «legg inn 1 og 3, forkast 2». Forslag som ikke er vurdert
  innen tre uker, går ut av listen. Forslag eieren sier nei til, foreslås ikke igjen.
- **Ny publikasjon:** be Claude om å legge den inn (Claude kontrollerer lenken og skriver beskrivelsen),
  eller legg inn en rad selv. Bruk lenken til siden publikasjonen ligger på hos utgiveren heller enn en PDF,
  og skriv beskrivelsen med egne ord. Kjør så `python3 dashbord/skript/lag_nettside.py` og legg endringene
  inn i GitHub-repoet. Rader med feil hoppes over med en advarsel.
- **De nyeste** (etter datoen i `lagt_til`) vises under «Nytt i biblioteket» øverst på siden.
- Utvalg kan deles som lenke, for eksempel `okologiskitall.no/publikasjoner/?type=forskning&tema=husdyr`.
- Siden teller valg av type og tema, og åpnede publikasjoner, som hendelser `bib-…` i GoatCounter.

## Nettverksanalysen av publikasjonene

Siden `okologiskitall.no/publikasjoner/nettverk/` viser hvordan publikasjonene i biblioteket henger sammen:
hvem som siterer hvem, hvilke publikasjoner som bygger på de samme kildene, hvem som skriver sammen, og
forskningsmiljøene bak. Den har visningene Publikasjoner, Forskere, Forskningsmiljøer, Tabell og Om analysen,
og hver visning kan lenkes til direkte, for eksempel `okologiskitall.no/publikasjoner/nettverk/#forskere`.

- **Analysen er et øyeblikksbilde.** Claude laget den 31. oktober 2026 ut fra referanselistene i publikasjonene
  (fra Crossref, de åpne PDF-filene og Organic Eprints). Resultatet står i `../data/publikasjonsnettverk.json`:
  nøkkeltallene, hovedfunnene, tabellen «Hvem siterer hvem?» og dataene til figurene, med ferdig beregnet
  plassering av alle sirklene. Metoden er forklart under «Om analysen» på siden.
- **Siden lages av** `skript/lag_nettverk_side.py`, som fyller malen `side/nettverk.html` med innholdet i
  JSON-filen. `lag_nettside.py` kjører den, så siden bygges på nytt sammen med resten av nettsiden.
- **Nye publikasjoner i biblioteket kommer ikke med i nettverket av seg selv.** Når biblioteket har vokst, kan
  du be Claude om å «lage nettverksanalysen av publikasjonsbiblioteket på nytt». Skriptene og mellomresultatene
  fra analysen (blant annet alle referanselistene) ligger i den lokale mappen, i `kilder/nettverksanalyse/`.
- Siden teller bytte av visning som hendelser `nett-fane-…` i GoatCounter.

## Søket

Søket på `okologiskitall.no/sok/` dekker hele nettstedet. Søkefeltet i menyen øverst på hver side sender dit, og
treffene deles inn i Statistikk, Publikasjoner, Nyheter og Arrangementer.

- **Registeret** `nettside/sok/sok.json` lages av `skript/lag_sok.py`, som `lag_nettside.py` kjører til slutt.
  Det lages altså på nytt ved hver publisering, så nye publikasjoner, nyheter og arrangementer blir søkbare
  uten at noen trenger å gjøre noe. Registeret har ingen dato i seg og endres bare når innholdet endres.
- **Statistikken:** én post per fane, per rad med nøkkeltall og per kort (figur eller tekst) i `side/index.html`,
  med tittel, forklaring, utregning og kilder. I tillegg kan figurene søkes fram på navnene som finnes i tallene:
  fylker, land, vekster, varer, dyreslag, varegrupper og salgskanaler. Hvilke navn som hører til hvilken figur,
  står i `NAVN_I_FIGUR` øverst i `skript/lag_sok.py`. **Kommer det en ny figur, må den få en linje der** hvis den
  skal kunne søkes fram på navnene i tallene; tittel og forklaring kommer med av seg selv. Enkelttall er ikke med.
- **Publikasjonene, nyhetene og arrangementene** leses med de samme funksjonene som lager biblioteket og
  nyhetssiden, så søket har nøyaktig de samme postene. Det søkes i tittel, beskrivelse eller omtale, forfattere,
  utgiver, kilde, arrangør, sted, kategori og tema. Teksten i selve rapportene og artiklene er ikke med.
- **Selve søket** skjer i nettleseren (`side/sok.js`); det finnes ingen søketjeneste bak. Alle ordene må finnes i
  posten. Bokstavene brettes (ø → o, å → a, æ → ae), vanlige endelser tas med («poteter» finner «potet»), og
  treff i tittelen teller mer enn treff i omtalen. Reglene står øverst i `side/sok.js`.
- **Treff i statistikken** lenker rett til kortet, for eksempel `okologiskitall.no/#kort-melk`. Siden åpner da
  fanen kortet ligger i, ruller dit og setter en ramme rundt kortet (`aapneLenke` i `side/oko.js`).
- Et søk kan deles som lenke, for eksempel `okologiskitall.no/sok/?q=gulrot&vis=publikasjoner`.
- **Søkefeltet i menyen** lages av `sokefelt_html()` i `skript/lag_sok.py` og settes inn av skriptene som lager
  hver side (plassholderen `{{SOKEFELT}}` i malene). Det finnes bare på nettsiden, ikke i Claude-dashbordet.
  Utseendet står i `side/oko.css`.
- **Søkeordene telles ikke** i besøksstatistikken. Bare sidevisningen av `/sok/` telles (adressen i
  `<link rel="canonical">`), og siden har `<meta name="referrer" content="strict-origin">`, så søkeordene i
  adressen ikke følger med som henvisning når noen åpner et treff.

## Datoen nederst på sidene

Nederst på hver side står «Siden ble sist oppdatert» med en dato. Hver side har sin egen dato: statistikken,
biblioteket, nettverksanalysen, nyhetssiden og søket.

- Datoen settes av `skript/sist_oppdatert.py` når siden bygges. Skriptet regner ut et avtrykk av det siden
  består av og sammenligner med avtrykket fra forrige bygging, som står i `../data/sist_oppdatert.json`. Er
  avtrykket nytt, får siden dagens dato (norsk tid). Er det likt, står datoen stille.
- **Det som teller:** alt innhold på siden. Noe nytt er lagt til, noe er tatt bort, eller tall eller tekst er
  endret. For statistikken er det sidekoden, datasettene og skriptet som tegner figurene; for de andre sidene
  listen eller registeret, tekstene i malen og skriptet. Et arrangement som er holdt og faller ut, teller.
- **Det som ikke teller:** utseendet (CSS-filene), tidspunktene i `datasett.json`, og datoen kildene til
  nyhetene sist ble gjennomgått. Den siste står øverst på nyhetssiden («Kildene ble sist gjennomgått …») og
  endres hver gang nyhetsagenten har kjørt, også når den ikke fant noe.
- Søkesiden får ny dato når søkeregisteret endres, altså når noe av det søket dekker, er endret.
- `data/sist_oppdatert.json` skal legges inn sammen med sidene. Mangler filen, får alle sidene dagens dato.
- En prøvebygging til en annen mappe (`--ut`) endrer ikke filen.
- Plassholderen i malene heter `{{SIST_OPPDATERT}}` og står først i bunnteksten. Utseendet står i
  `nettside/tema.css` (`.oko-oppdatert`).

## Den automatiske oppdateringen på GitHub

Arbeidsflyten `.github/workflows/oppdater.yml` i repoet:

- **Hver mandag morgen** henter den nye tall fra SSB og Eurostat, bygger datasettene og nettsiden, lagrer
  endringene i repoet og publiserer siden. Er ingen tall endret, publiseres ingenting.
- **Når noe legges inn i repoet** bygger den siden fra filene og publiserer.
- **Feiler noe** i den ukentlige kjøringen, publiseres ingenting, og det opprettes en sak under Issues
  i repoet, slik at eieren får e-post. Siden viser da fortsatt de forrige tallene.
- **GitHub slår av planlagte kjøringer** i offentlige repo etter 60 dager uten aktivitet. Arbeidsflyten
  slår seg derfor på igjen selv hver uke.
- Den kan også startes for hånd: Actions → «Oppdater og publiser» → Run workflow.

Nettsiden publiseres med GitHub Pages (Settings → Pages → Source: GitHub Actions). Domenet
okologiskitall.no settes under Settings → Pages → Custom domain, og DNS-oppføringene legges inn hos Webhuset.

## Besøksstatistikk

Besøk på nettsiden telles med GoatCounter, uten informasjonskapsler: https://okologiskitall.goatcounter.com
(innlogging kreves). Telleren lastes bare på nettsiden, ikke i Claude-dashbordet (se slutten av
`skript/lag_nettside.py`). Sidevisninger telles automatisk. Når noen bytter fane, telles det som en
hendelse med navnet `fane-<fane>` (se `setLink` i `nettside/dash-adapter.js`). Besøk som kommer via
økologisk2032.no, vises med denne adressen som henvisning (referrer) og siden `/?fane=maal`.
Søkesiden telles som `/sok/`; søkeordene telles ikke (se «Søket»).

## Rettelser etter kontroll

Alle tall i dashbordet er kontrollert mot kildene: SSB- og Eurostat-tallene mot SSBs og Eurostats
API-er, og tallene fra Landbruksdirektoratet mot tabellene og sidene i rapportene. Kontrollen fant noen
feil og blandinger av rapportutgaver, som `skript/bygg_datasett.py` nå retter (se `RETTELSER` i skriptet):

- **Vinmonopolet:** I rapporten for 2025 (tabell 20) er Vinmonopolet-raden rapporten for 2024 sine tall
  forskjøvet ett år. Dashbordet bruker rapporten for 2024 (2023: 1 291,9 og 2024: 1 387,7 mill. kr) og
  har ikke noe 2025-tall for Vinmonopolet.
- **Dagligvare 2019:** Tallet på 2 588 mill. kr brukte gammel varegruppering. Dashbordet bruker anslaget
  på samme grunnlag som 2020–2021 (2,25 mrd. kr, rapporten for 2022, s. 47).
- **Dagligvare, andel 2024:** 2,1 % (revidert i rapporten for 2025, s. 48), på samme grunnlag som 2,3 % i 2025.
  Fra 2024 regnes andelen bare av varegrupper der det finnes økologiske varer; regnet av all mat er den lavere.
- **Melk:** Seriene gjelder økologisk melk levert til Tine Råvare (fra 2023 Norsk Melkeråvare) i alle år.
  Andelen for 2020 er 3,3 % av all innveid kumelk (rapporten for 2020, s. 18), ikke 3,5 % (bare Tine).
- **Varegrupper:** Andeler og omsetning hentes bare fra siste rapport, så de står på samme grunnlag.
- **Kornet:** Februaranslagene justeres ofte mye i neste rapport. Dashbordet viser anslagene slik de er trykt.
- **Fylkesendringer i prosentpoeng** med karens er regnet av SSBs avrundede andeler (én desimal).
- **Andel uten karens per fylke** er regnet ut her: godkjent økologisk areal (12661) delt på jordbruksarealet
  i drift (04496, endelige tall). SSBs andel med karens er regnet med jordbruksarealet slik det var da tallene
  ble publisert, så den kan avvike med 0,1 prosentpoeng fra en andel regnet med de endelige tallene.
- **Frukt, grønt og poteter, andel:** Andelen vises slik rapporten for hvert år oppgir den. Neste års rapport
  regner av og til fra et justert tall for året før: rapporten for 2024 oppgir 1,5 % for 2024, mens rapporten
  for 2025 skriver at andelen gikk ned 0,1 prosentpoeng til 1,6 %. Det samme skjer mellom 2021 (2,5 %) og 2022.
  Avvikene står som merknader på siden (`GRONT_ANDEL_MERKNAD` i `skript/bygg_datasett.py`).
- **Cherrytomater:** Rapporten for 2025 rettet en feil i omregningen av økologiske cherrytomater til tonn, også
  bakover i tid. Tallene fra de tidligere rapportene er merket som ikke sammenlignbare (`GRONT_BRUDD`), og
  cherrytomatene i 2025 sammenlignes ikke med året før.
- **Frukt og grønt per vare:** Alle tallene for en vare og et år hentes fra samme rapport, den nyeste som har dem.
  Varenavn som staves ulikt i rapportene, er slått sammen (isbergssalat/isbergsalat, ruccula/ruccola, gul løk/kepaløk
  og rød løk/rødløk). Tomatene er med fra 2019, da rapportene begynte å dele dem i tre typer.
- **Frukt, grønt og poteter er kontrollert** mot rapportene for 2017–2025 (november 2026). Samtidig ble omsetningen
  i alt per vare for 2024 (vedlegg 1) og seks økologiske priser fra pristabellene i rapporten for 2024 lagt inn
  i `data/ldir_okologi_tidsserier.csv`.
- **Sidetall:** Sidetallene i kildehenvisningene er sidene i PDF-filen. De trykte sidetallene er ofte noen sider lavere.

## Se nettsiden lokalt

Siden må vises via en webserver (http/https), ikke ved å dobbeltklikke på filen:
`cd dashbord/nettside && python3 -m http.server 8000` og åpne http://localhost:8000.

Siden kan også legges på et vanlig webhotell (last opp innholdet i `nettside/`) eller bygges inn i en
annen side med `<iframe src="https://okologiskitall.no/" style="width:100%;height:1400px;border:0" title="Økologisk landbruk i Norge"></iframe>`.

Farger, skrift og avstander justeres i `nettside/tema.css` (lyst og mørkt tema).

## Kilder og bruksvilkår

- SSB: tabell 12661, 12662, 12663 og 04496. Fri bruk med kildehenvisning (CC BY 4.0).
- Landbruksdirektoratet: årlige rapporter om økologiske jordbruksvarer. Åpne offentlige data (NLOD).
- Debio: årlig statistikk på debio.no.
- Eurostat: org_cropar og org_cropar_h2. Fri gjenbruk med kildehenvisning.
- FiBL: statistics.fibl.org. FiBL tillater enkelttall med kilde, lenke og hentedato, men ikke at større
  uttrekk (over 100 dataserier) spres videre uten skriftlig tillatelse. Dashbordet viser 29 tall
  (forbruk per innbygger 2024, hentet 24.–25.10.2026), og bare de ligger i repoet
  (`data/fibl_forbruk_per_innbygger.csv`). De store FiBL-uttrekkene og årboken ligger bare i den lokale mappen.
- Kart: Kartverket via robhop/fylker-og-kommuner (CC BY 4.0).
- Programvare: d3 versjon 7.9.0 (ISC-lisens, se `nettside/d3-LICENSE.txt`), lagt ved i `nettside/`.

Dashbordet er laget med Claude (Anthropic). Tallene fra Landbruksdirektoratets PDF-rapporter er lest
ut automatisk og kontrollert, men sjekk kilden før et enkelttall siteres.
