"""Datoen «Siden ble sist oppdatert …» nederst på hver side på okologiskitall.no.

Datoen skal endres når noe på siden endres – noe nytt er lagt til, noe er tatt bort, eller innholdet er
endret på annen måte – og stå stille ellers. Hvert skript som lager en side, kaller stemple() med sidens
HTML og de andre filene siden består av (tall, lister og skript). stemple() regner ut et avtrykk av
dette og sammenligner det med avtrykket fra forrige bygging, som står i data/sist_oppdatert.json:

  - Er avtrykket det samme, er siden ikke endret, og datoen blir stående.
  - Er avtrykket nytt, er siden endret. Datoen settes til dagens dato (norsk tid), og det nye avtrykket lagres.

Avtrykket regnes ut før datoen settes inn, så datoen selv teller ikke som en endring. Utseendet (CSS-filene)
teller heller ikke med. data/sist_oppdatert.json skal ligge i repoet og legges inn sammen med sidene: uten
den vet ikke neste bygging hva som sto der sist, og alle sidene får dagens dato.

I malene står plassholderen {{SIST_OPPDATERT}} i bunnteksten der linjen skal inn.

Sidene: statistikk, publikasjoner, nettverk, nyheter og sok. Hva som regnes med for hver side, står der
stemple() kalles (lag_nettside.py, lag_bibliotek.py, lag_nettverk_side.py, lag_nyheter.py og lag_sok.py).
"""
import datetime, hashlib, json, os

HER = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.abspath(os.path.join(HER, '..', '..'))
STATUS = os.path.join(ROT, 'data', 'sist_oppdatert.json')
PLASSHOLDER = '{{SIST_OPPDATERT}}'
MAANEDER = ['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober',
            'november', 'desember']


def idag():
    """Dagens dato i Norge. GitHub bygger i UTC; uten dette ville en endring sent på kvelden fått gårsdagens dato
    eller en endring like etter midnatt fått feil dag. Til testing kan datoen settes med miljøvariabelen
    SIST_OPPDATERT_IDAG (ÅÅÅÅ-MM-DD)."""
    if os.environ.get('SIST_OPPDATERT_IDAG'):
        return datetime.date.fromisoformat(os.environ['SIST_OPPDATERT_IDAG'])
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Oslo')).date()
    except Exception:  # tidssonedata mangler på maskinen
        return datetime.date.today()


def dato_tekst(d):
    return f'{d.day}. {MAANEDER[d.month - 1]} {d.year}'


def avtrykk(html, filer=()):
    """Avtrykk av siden: HTML-koden (med plassholderen, altså uten datoen) og de andre filene den består av.
    filer er en liste med (navn, innhold); innholdet er tekst eller bytes."""
    h = hashlib.sha256()
    h.update(html.encode('utf-8'))
    for navn, innhold in filer:
        if isinstance(innhold, str):
            innhold = innhold.encode('utf-8')
        h.update(b'\x00' + navn.encode('utf-8') + b'\x00')
        h.update(innhold)
    return h.hexdigest()[:20]


def les_status(sti=STATUS):
    try:
        with open(sti, encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def dato_for(side, html, filer=(), lagre=True, dagens=None, sti=STATUS):
    """Datoen siden sist ble endret. Med lagre=False endres ikke data/sist_oppdatert.json (brukes når en side
    bygges på prøve til en annen mappe)."""
    merke = avtrykk(html, filer)
    status = les_status(sti)
    forrige = status.get(side) if isinstance(status.get(side), dict) else {}
    if forrige.get('avtrykk') == merke:
        try:
            return datetime.date.fromisoformat(forrige.get('dato', ''))
        except ValueError:
            pass   # datoen i filen er ødelagt; sett den på nytt
    dato = dagens or idag()
    if lagre:
        status[side] = {'dato': dato.isoformat(), 'avtrykk': merke}
        os.makedirs(os.path.dirname(sti), exist_ok=True)
        with open(sti, 'w', encoding='utf-8') as f:
            json.dump(status, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write('\n')
    return dato


def linje_html(dato):
    return (f'<p class="oko-oppdatert">Siden ble sist oppdatert <time datetime="{dato.isoformat()}">'
            f'{dato_tekst(dato)}</time>.</p>')


def stemple(side, html, filer=(), lagre=True, dagens=None, sti=STATUS):
    """Setter linjen med datoen inn der plassholderen står, og holder data/sist_oppdatert.json ved like."""
    if PLASSHOLDER not in html:
        raise SystemExit(f'Siden «{side}» mangler plassholderen {PLASSHOLDER} i bunnteksten.')
    dato = dato_for(side, html, filer, lagre=lagre, dagens=dagens, sti=sti)
    return html.replace(PLASSHOLDER, linje_html(dato))


def uten_byggetid(verdi):
    """datasett.json uten tidspunktene for når datasettene ble bygget. De endres ved hver bygging og er ikke innhold."""
    if isinstance(verdi, dict):
        return {k: uten_byggetid(v) for k, v in verdi.items() if k != 'bygget'}
    if isinstance(verdi, list):
        return [uten_byggetid(v) for v in verdi]
    return verdi
