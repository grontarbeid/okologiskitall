"""Forslag til publikasjonsbiblioteket: listen redaktøren går gjennom, og flytting inn i biblioteket.

Publikasjonsagenten (se dashbord/PUBLIKASJONSAGENT.md) legger nye funn i data/publikasjoner_gjennomgang.json.
Ingenting kommer inn i biblioteket (data/publikasjoner.csv) før redaktøren har sagt ja.

Kommandoer (kjøres fra repoets rot):
  python3 dashbord/skript/publikasjonsforslag.py liste            nummerert liste over forslagene
  python3 dashbord/skript/publikasjonsforslag.py sjekk            kontrollerer forslagene; feil gir exit-kode 1
  python3 dashbord/skript/publikasjonsforslag.py finn TEKST       finnes tittelen, lenken eller DOI-en fra før?
  python3 dashbord/skript/publikasjonsforslag.py foreslaa FIL     legger forslagene i FIL (JSON) til listen
  python3 dashbord/skript/publikasjonsforslag.py legg-inn 1 3     flytter forslag 1 og 3 inn i biblioteket
  python3 dashbord/skript/publikasjonsforslag.py forkast 2 --grunn "..."   redaktøren sa nei til forslag 2
  python3 dashbord/skript/publikasjonsforslag.py endre 1 beskrivelse "..." endrer et felt i forslag 1
  python3 dashbord/skript/publikasjonsforslag.py rydd             forslag eldre enn tre uker går ut av listen
  python3 dashbord/skript/publikasjonsforslag.py sist-sett orgprints 58447   husker hvor langt agenten har
                                                                  kommet i en kilde (uten tall: vis alt)

Numrene er plassen i listen slik «liste» viser den. «legg-inn» og «forkast» tar også «alle».

Et forslag i FIL (ett objekt eller en liste med objekter) har feltene til biblioteket:
  tittel, beskrivelse, forfattere, utgiver, aar, kategori, underkategori, tema (liste med koder),
  spraak, tilgang, url – forklart øverst i lag_bibliotek.py – og i tillegg:
  funnet_hos   hvor agenten fant publikasjonen (for eksempel «Organic Eprints» eller «NORSØK»)
  publisert    datoen publikasjonen kom ut, hvis den står oppgitt (ÅÅÅÅ-MM-DD eller ÅÅÅÅ-MM), ellers tom
  hvorfor      kort: hvorfor den er relevant, og hva som er usikkert
  raad         agentens råd: «Legg inn», «Legg inn hvis …» eller «Bør ikke inn fordi …»
«lagt_inn» settes til dagens dato. Forslag med feil eller som finnes fra før, legges ikke inn.
Når et forslag flyttes inn i biblioteket, blir «lagt_til» dagens dato og «kontrollert» datoen lenken
ble åpnet (lagt_inn). Forslag der «raad» begynner med «Ikke åpnet», får tomt «kontrollert».
"""
import argparse, csv, datetime, io, json, os, re, sys, tempfile

HER = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.abspath(os.path.join(HER, '..', '..'))
sys.path.insert(0, HER)
import lag_bibliotek as lb  # noqa: E402  (samme regler som biblioteket)

BIBLIOTEK = os.path.join(ROT, 'data', 'publikasjoner.csv')
GJENNOMGANG = os.path.join(ROT, 'data', 'publikasjoner_gjennomgang.json')
UTLOPER_DAGER = 21
FORKLARING = ('Forslag til publikasjonsbiblioteket som venter på redaktørens vurdering. De vises ikke på nettsiden. '
              'Forslag som ikke er vurdert innen tre uker etter «lagt_inn», går ut av listen og føres opp under '
              '«forkastet». Lenkene under «forkastet» skal ikke foreslås igjen. Se dashbord/PUBLIKASJONSAGENT.md.')
FELT = ['lagt_inn', 'funnet_hos', 'publisert', 'tittel', 'beskrivelse', 'forfattere', 'utgiver', 'aar', 'kategori',
        'underkategori', 'tema', 'spraak', 'tilgang', 'url', 'hvorfor', 'raad']
I_DAG = datetime.date.today().isoformat()


# ---------------------------------------------------------------- lese og skrive
def les_gjennomgang():
    if not os.path.exists(GJENNOMGANG):
        return {'forklaring': FORKLARING, 'sist_sett': {}, 'forslag': [], 'forkastet': []}
    with open(GJENNOMGANG, encoding='utf-8') as f:
        d = json.load(f)
    d.setdefault('forklaring', FORKLARING)
    d.setdefault('sist_sett', {})
    d.setdefault('forslag', [])
    d.setdefault('forkastet', [])
    return d


def skriv_gjennomgang(d):
    d['forklaring'] = FORKLARING
    d['forslag'] = [{k: p.get(k, '') for k in FELT} for p in d['forslag']]
    with open(GJENNOMGANG, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'forklaring': d['forklaring'], 'sist_sett': d['sist_sett'], 'forslag': d['forslag'],
                   'forkastet': d['forkastet']}, f, ensure_ascii=False, indent=1)
        f.write('\n')


def les_bibliotek():
    with open(BIBLIOTEK, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- dubletter
def nokler(url='', tittel=''):
    """Kjennetegn som avslører samme publikasjon under ulike lenker: DOI, Organic Eprints-nummer,
    Handle (Brage), NVA-nummer, lenken uten «https://www.» og skråstrek, og tittelen uten tegn."""
    k = set()
    u = (url or '').strip()
    if u:
        m = re.search(r'(10\.\d{4,9}/[^\s?#]+)', u)
        if m:
            k.add('doi:' + m.group(1).rstrip('/.').lower())
        m = re.search(r'orgprints\.(?:org|dk)/(?:id/eprint/)?(\d+)', u, re.I)
        if m:
            k.add('orgprints:' + m.group(1))
        m = re.search(r'(?:handle\.net|/handle)/(\d+/\d+)', u, re.I)
        if m:
            k.add('handle:' + m.group(1))
        m = re.search(r'nva\.sikt\.no/registration/([0-9a-f-]+)', u, re.I)
        if m:
            k.add('nva:' + m.group(1).lower())
        k.add('url:' + re.sub(r'^https?://(www\.)?', '', u.lower()).split('#')[0].rstrip('/'))
    t = re.sub(r'[\W_]+', '', (tittel or '').casefold())
    if len(t) >= 12:
        k.add('tittel:' + t)
    return k


def finnes_fra_for(url, tittel, bibliotek, d, hopp_over=None):
    """Hvor publikasjonen finnes fra før: liste med (sted, tittel, url)."""
    mine = nokler(url, tittel)
    treff = []
    for r in bibliotek:
        if mine & nokler(r['url'], r['tittel']):
            treff.append(('biblioteket', r['tittel'], r['url']))
    for i, p in enumerate(d['forslag'], start=1):
        if p is hopp_over:
            continue
        if mine & nokler(p.get('url'), p.get('tittel')):
            treff.append((f'forslag {i}', p.get('tittel', ''), p.get('url', '')))
    for p in d['forkastet']:
        if mine & nokler(p.get('url'), p.get('tittel')):
            treff.append((f'forkastet {p.get("forkastet", "")}', p.get('tittel', ''), p.get('url', '')))
    return treff


# ---------------------------------------------------------------- kontroll
def som_rad(p, lagt_til=None, kontrollert=None):
    tema = p.get('tema', [])
    if isinstance(tema, str):
        tema = [t.strip() for t in tema.split(';') if t.strip()]
    return {'tittel': str(p.get('tittel', '')).strip(), 'beskrivelse': str(p.get('beskrivelse', '')).strip(),
            'forfattere': str(p.get('forfattere', '')).strip(), 'utgiver': str(p.get('utgiver', '')).strip(),
            'aar': str(p.get('aar', '')).strip(), 'kategori': str(p.get('kategori', '')).strip(),
            'underkategori': str(p.get('underkategori', '')).strip(), 'tema': ';'.join(tema),
            'spraak': str(p.get('spraak', '')).strip() or 'no', 'tilgang': str(p.get('tilgang', '')).strip() or 'ukjent',
            'url': str(p.get('url', '')).strip(), 'lagt_til': lagt_til or I_DAG,
            'kontrollert': kontrollert if kontrollert is not None else (str(p.get('lagt_inn', '')).strip() or I_DAG)}


def feil_i(p):
    """Samme kontroll som biblioteket gjør (lag_bibliotek.les_liste), pluss krav til forslagene."""
    feil = []
    with tempfile.TemporaryDirectory() as mappe:
        sti = os.path.join(mappe, 'en.csv')
        with open(sti, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=lb.KOLONNER, lineterminator='\r\n')
            w.writeheader()
            w.writerow(som_rad(p))
        _, adv = lb.les_liste(sti)
    for a in adv:
        feil.append(re.sub(r'^rad \d+ \([^)]*\): ', '', a).replace(' – hoppet over', ''))
    beskr = str(p.get('beskrivelse', '')).strip()
    if beskr and (len(beskr) > 320 or beskr.count('. ') > 1):
        feil.append('beskrivelsen skal være én setning')
    for k in ('funnet_hos', 'hvorfor', 'raad'):
        if not str(p.get(k, '')).strip():
            feil.append(f'{k} mangler')
    pub = str(p.get('publisert', '')).strip()
    if pub and not re.fullmatch(r'\d{4}(-\d{2}){0,2}', pub):
        feil.append(f'publisert «{pub}» er ikke en dato (ÅÅÅÅ-MM-DD eller ÅÅÅÅ-MM)')
    return feil


def merknader_i(p):
    """Ting som ikke stopper et forslag, men som bør sjekkes."""
    m = []
    if str(p.get('url', '')).lower().split('?')[0].endswith('.pdf'):
        m.append('lenken går til en PDF – bruk siden publikasjonen ligger på, hvis utgiveren har en slik side')
    return m


def utlopt(p):
    try:
        return (datetime.date.today() - datetime.date.fromisoformat(p['lagt_inn'])).days > UTLOPER_DAGER
    except (KeyError, ValueError):
        return False


def velg(d, nr):
    if nr == ['alle']:
        return list(range(len(d['forslag'])))
    valgt = []
    for n in nr:
        try:
            i = int(n) - 1
        except ValueError:
            sys.exit(f'«{n}» er ikke et nummer')
        if not 0 <= i < len(d['forslag']):
            sys.exit(f'Det finnes ikke noe forslag {n}. Listen har {len(d["forslag"])} forslag.')
        valgt.append(i)
    return sorted(set(valgt))


# ---------------------------------------------------------------- kommandoer
def cmd_sist_sett(a):
    d = les_gjennomgang()
    if a.nokkel and a.verdi is not None:
        d['sist_sett'][a.nokkel] = int(a.verdi) if re.fullmatch(r'\d+', a.verdi) else a.verdi
        d['sist_sett']['oppdatert'] = I_DAG
        skriv_gjennomgang(d)
    for k, v in d['sist_sett'].items():
        print(f'{k}: {v}')


def cmd_liste(a):
    d = les_gjennomgang()
    if d['sist_sett']:
        print('Sist sett: ' + ', '.join(f'{k} {v}' for k, v in d['sist_sett'].items()))
    if not d['forslag']:
        print('Ingen forslag venter på vurdering.')
        return
    for i, p in enumerate(d['forslag'], start=1):
        tema = ', '.join(lb.TEMA_NAVN.get(t, t) for t in (p.get('tema') or []))
        under = lb.UNDER_NAVN.get((p.get('kategori'), p.get('underkategori')), f'{p.get("kategori")}/{p.get("underkategori")}')
        hvem = ' · '.join(str(x) for x in (p.get('forfattere'), p.get('utgiver'), p.get('aar')) if x)
        print(f'{i}. {p.get("tittel")}')
        print(f'   {hvem} – {lb.KAT_NAVN.get(p.get("kategori"), p.get("kategori"))} › {under}' + (f' – {tema}' if tema else ''))
        print(f'   {p.get("beskrivelse")}')
        print(f'   {p.get("url")}')
        print(f'   Funnet hos {p.get("funnet_hos")}, foreslått {p.get("lagt_inn")}. Hvorfor: {p.get("hvorfor")} Råd: {p.get("raad")}')
        if utlopt(p):
            print('   (eldre enn tre uker – går ut ved neste rydding)')


def cmd_sjekk(a):
    d = les_gjennomgang()
    bib = les_bibliotek()
    feil = 0
    for i, p in enumerate(d['forslag'], start=1):
        for f in feil_i(p):
            print(f'forslag {i}: {f}')
            feil += 1
        for sted, t, u in finnes_fra_for(p.get('url'), p.get('tittel'), bib, d, hopp_over=p):
            print(f'forslag {i}: finnes fra før i {sted}: {t} ({u})')
            feil += 1
        for m in merknader_i(p):
            print(f'forslag {i}: merk: {m}')
        if utlopt(p):
            print(f'forslag {i}: eldre enn tre uker – kjør «rydd»')
    print(f'{len(d["forslag"])} forslag, {len(d["forkastet"])} forkastet, {feil} feil.')
    sys.exit(1 if feil else 0)


def cmd_finn(a):
    tekst = ' '.join(a.tekst)
    d = les_gjennomgang()
    url = tekst if re.match(r'https?://|10\.\d', tekst) else ''
    treff = finnes_fra_for(url, '' if url else tekst, les_bibliotek(), d)
    if not treff and not url:
        # Søk på deler av tittelen også.
        s = re.sub(r'[\W_]+', '', tekst.casefold())
        for r in les_bibliotek():
            if s and s in re.sub(r'[\W_]+', '', r['tittel'].casefold()):
                treff.append(('biblioteket', r['tittel'], r['url']))
    if not treff:
        print('Ikke funnet – verken i biblioteket, blant forslagene eller blant de forkastede.')
    for sted, t, u in treff:
        print(f'{sted}: {t} ({u})')


def cmd_foreslaa(a):
    with open(a.fil, encoding='utf-8') as f:
        nye = json.load(f)
    if isinstance(nye, dict):
        nye = [nye]
    d = les_gjennomgang()
    bib = les_bibliotek()
    lagt = 0
    for p in nye:
        p = {k: v for k, v in p.items() if k in FELT}
        p['lagt_inn'] = I_DAG
        if isinstance(p.get('tema'), str):
            p['tema'] = [t.strip() for t in p['tema'].split(';') if t.strip()]
        try:
            p['aar'] = int(p.get('aar'))
        except (TypeError, ValueError):
            pass
        navn = str(p.get('tittel', ''))[:70] or 'uten tittel'
        feil = feil_i(p)
        if feil:
            print(f'IKKE LAGT INN – {navn}: ' + '; '.join(feil))
            continue
        treff = finnes_fra_for(p.get('url'), p.get('tittel'), bib, d)
        if treff:
            print(f'IKKE LAGT INN – {navn}: finnes fra før i ' + ', '.join(s for s, _, _ in treff))
            continue
        d['forslag'].append(p)
        lagt += 1
        print(f'Lagt til som forslag {len(d["forslag"])}: {navn}')
        for m in merknader_i(p):
            print(f'   merk: {m}')
    skriv_gjennomgang(d)
    print(f'{lagt} av {len(nye)} forslag lagt til. Listen har nå {len(d["forslag"])} forslag.')


def cmd_legg_inn(a):
    d = les_gjennomgang()
    bib = les_bibliotek()
    valgt = velg(d, a.nr)
    rader = []
    for i in valgt:
        p = d['forslag'][i]
        feil = feil_i(p)
        andre = [t for t in finnes_fra_for(p.get('url'), p.get('tittel'), bib, d, hopp_over=p)]
        if feil or andre:
            sys.exit(f'Forslag {i + 1} ble ikke lagt inn: ' + '; '.join(feil + [f'finnes i {s}' for s, _, _ in andre])
                     + '. Ingenting er endret.')
        # «kontrollert» er datoen lenken ble åpnet. Forslag merket «Ikke åpnet» får tomt felt.
        ikke_aapnet = str(p.get('raad', '')).strip().lower().startswith('ikke åpnet')
        rader.append(som_rad(p, lagt_til=I_DAG, kontrollert='' if ikke_aapnet else (p.get('lagt_inn') or I_DAG)))
    with open(BIBLIOTEK, 'rb') as f:
        slutt = f.read()[-2:]
    with open(BIBLIOTEK, 'a', encoding='utf-8', newline='') as f:
        if slutt and slutt != b'\r\n':
            f.write('\r\n')
        w = csv.DictWriter(f, fieldnames=lb.KOLONNER, lineterminator='\r\n')
        for r in rader:
            w.writerow(r)
    for i in reversed(valgt):
        print(f'Lagt inn i biblioteket: {d["forslag"][i]["tittel"]}')
        del d['forslag'][i]
    skriv_gjennomgang(d)
    print(f'{len(rader)} publikasjoner lagt inn. Bygg siden med «python3 dashbord/skript/lag_nettside.py».')


def cmd_forkast(a):
    d = les_gjennomgang()
    valgt = velg(d, a.nr)
    for i in reversed(valgt):
        p = d['forslag'][i]
        d['forkastet'].append({'forkastet': I_DAG, 'tittel': p.get('tittel', ''), 'url': p.get('url', ''),
                               'grunn': a.grunn or 'Redaktøren sa nei.'})
        print(f'Forkastet: {p.get("tittel")}')
        del d['forslag'][i]
    skriv_gjennomgang(d)


def cmd_endre(a):
    d = les_gjennomgang()
    i = velg(d, [a.nr])[0]
    if a.felt not in FELT or a.felt == 'lagt_inn':
        sys.exit(f'Feltet «{a.felt}» kan ikke endres. Felt: {", ".join(f for f in FELT if f != "lagt_inn")}')
    verdi = a.verdi
    if a.felt == 'tema':
        verdi = [t.strip() for t in verdi.split(';') if t.strip()]
    elif a.felt == 'aar':
        verdi = int(verdi)
    ny = dict(d['forslag'][i], **{a.felt: verdi})
    feil = feil_i(ny)
    if feil:
        sys.exit('Ikke endret: ' + '; '.join(feil))
    d['forslag'][i] = ny
    skriv_gjennomgang(d)
    print(f'Forslag {i + 1}: {a.felt} endret.')


def cmd_rydd(a):
    d = les_gjennomgang()
    beholdt = []
    for p in d['forslag']:
        if utlopt(p):
            d['forkastet'].append({'forkastet': I_DAG, 'tittel': p.get('tittel', ''), 'url': p.get('url', ''),
                                   'grunn': 'Ikke vurdert innen tre uker.'})
            print(f'Gått ut av listen: {p.get("tittel")}')
        else:
            beholdt.append(p)
    d['forslag'] = beholdt
    skriv_gjennomgang(d)
    print(f'{len(beholdt)} forslag venter på vurdering.')


def main(argv=None):
    ap = argparse.ArgumentParser(description='Forslag til publikasjonsbiblioteket.')
    sub = ap.add_subparsers(dest='kommando', required=True)
    sub.add_parser('liste').set_defaults(fn=cmd_liste)
    sub.add_parser('sjekk').set_defaults(fn=cmd_sjekk)
    s = sub.add_parser('finn'); s.add_argument('tekst', nargs='+'); s.set_defaults(fn=cmd_finn)
    s = sub.add_parser('foreslaa'); s.add_argument('fil'); s.set_defaults(fn=cmd_foreslaa)
    s = sub.add_parser('legg-inn'); s.add_argument('nr', nargs='+'); s.set_defaults(fn=cmd_legg_inn)
    s = sub.add_parser('forkast'); s.add_argument('nr', nargs='+'); s.add_argument('--grunn', default='')
    s.set_defaults(fn=cmd_forkast)
    s = sub.add_parser('endre'); s.add_argument('nr'); s.add_argument('felt'); s.add_argument('verdi')
    s.set_defaults(fn=cmd_endre)
    sub.add_parser('rydd').set_defaults(fn=cmd_rydd)
    s = sub.add_parser('sist-sett'); s.add_argument('nokkel', nargs='?'); s.add_argument('verdi', nargs='?')
    s.set_defaults(fn=cmd_sist_sett)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == '__main__':
    main()
