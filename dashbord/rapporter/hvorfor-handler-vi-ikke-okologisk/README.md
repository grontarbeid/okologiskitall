# Rapporten «Hvorfor handler vi (ikke) økologisk?»

Kildefilene til rapporten på
[okologiskitall.no/publikasjoner/hvorfor-handler-vi-ikke-okologisk.pdf](https://okologiskitall.no/publikasjoner/hvorfor-handler-vi-ikke-okologisk.pdf),
publisert 29.12.2026. Rapporten er laget med KI (Claude). Side 20 i rapporten forklarer hvordan.

Mappen er bare til bruk når rapporten skal rettes. Den vises ikke på nettstedet, og den vanlige byggingen av
nettstedet bruker den ikke.

| Fil | Innhold |
|---|---|
| `mal.html` | Teksten og utseendet, side for side |
| `figurer.py` | Figurene, med tallene de viser |
| `lag_rapport.py` | Kildelisten og tabellene på side 6 og 15. Setter alt sammen og lager PDF-en |
| `pdf.js` | Gjør siden om til PDF, og sier fra hvis teksten ikke får plass |

## Slik retter du noe

1. Rett teksten i `mal.html` eller tallet i `figurer.py`. **Det samme tallet kan stå flere steder**, for eksempel i
   sammendraget på side 3, i tabellen på side 5 og på siden om temaet. Søk etter det i alle filene.
2. Kilder skrives rett i teksten som `[[debio:9, 32; agri:12]]`: kilden og sidetallet som er trykt i rapporten.
   Nøklene står i `KILDER` i `lag_rapport.py`. Notene, innholdslisten og sidetallene lages av seg selv.
3. Kontroller rettelsen mot kilden. Skriv på side 20 at rapporten er rettet, og når.
4. Lag en prøveutgave, og se gjennom sidene som er endret:
   `python3 dashbord/rapporter/hvorfor-handler-vi-ikke-okologisk/lag_rapport.py --ut MAPPE`
5. Når eieren har sagt ja: kjør det samme med `--publiser` i stedet for `--ut MAPPE`, og legg endringen inn i `main`.
   PDF-en får samme adresse som før.

Skriptet trenger Python 3 med pikepdf, Node med Playwright (Chromium) og skriftene Inter og Inter Display. Det stopper
uten å lage noe hvis skriftene mangler, eller hvis en side har for mye tekst. Kort da ned teksten i stedet for å gjøre
skriften mindre. Får notene ikke plass på side 21, kan færre legges der: endre `DELT` i `lag_rapport.py`.

## Kildene

De 20 rapportene som ligger til grunn, er ikke lagret her, fordi andre har opphavsretten til dem. Lenkene står på side 23
i rapporten og i `KILDER` i `lag_rapport.py`.
