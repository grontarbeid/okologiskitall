"""Lager søket på okologiskitall.no/sok/.

Søket dekker hele nettstedet: statistikken (fanene, figurene og navnene i tallene), publikasjonsbiblioteket,
nyhetene og arrangementene. Skriptet lager søkeregisteret dashbord/nettside/sok/sok.json og søkesiden
dashbord/nettside/sok/index.html fra malen dashbord/side/sok.html, og kopierer sok.css og sok.js. Selve
søket skjer i nettleseren (sok.js); det finnes ingen søketjeneste bak.

Registeret lages på nytt hver gang nettsiden bygges (lag_nettside.py kjører dette skriptet til slutt), så
det som legges inn i data/publikasjoner.csv og data/nyheter.json, blir søkbart ved neste publisering.

Kjør alene:  python3 dashbord/skript/lag_sok.py      (etter bygg_datasett.py – navnene hentes fra datasettene)

Hva som er med i registeret:
  statistikk     én post per fane, per rad med nøkkeltall og per kort (figur eller tekst) i
                 dashbord/side/index.html: tittel, forklaring, hvordan tallene er regnet ut, kildene, og
                 navnene som finnes i tallene (fylker, land, vekster, varer, dyreslag – se NAVN_I_FIGUR).
                 Enkelttall er ikke med; treffet fører til figuren der tallene står.
  publikasjoner  radene i data/publikasjoner.csv, lest og kontrollert av lag_bibliotek.py
  nyheter og arrangementer   postene i data/nyheter.json, lest og kontrollert av lag_nyheter.py

Søkefeltet i menyen øverst på alle sidene lages av sokefelt_html() her, og settes inn av skriptene som lager
hver side (plassholderen {{SOKEFELT}} i malene; lag_nettside.py setter det inn på statistikksiden).
"""
import argparse, csv, datetime, html, json, os, re, shutil, sys
from html.parser import HTMLParser

HER = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.abspath(os.path.join(HER, '..'))
ROT = os.path.abspath(os.path.join(DASH, '..'))
SIDE = os.path.join(DASH, 'side')
sys.path.insert(0, HER)
import lag_bibliotek  # noqa: E402  (publikasjonene leses og kontrolleres på samme måte som i biblioteket)
import lag_nyheter    # noqa: E402  (og nyhetene på samme måte som på nyhetssiden)

# Navnene som kan søkes fram for hver figur: (datasett, kolonne) i dashbord/nettside/datasett/.
# Figurene er tegnet for hånd i side/oko.js, så listen må holdes ved like for hånd. En ny figur uten
# linje her blir fortsatt funnet på tittel og forklaring, men ikke på navnene i tallene.
NAVN_I_FIGUR = {
    'graf-bruk': [('ssb_bruk', 'bruk')],
    'graf-bruk-utvikling': [('ssb_bruk', 'gruppe')],
    'graf-husdyr': [('ssb_husdyr', 'husdyrslag')],
    'graf-vekster': [('debio_vekster', 'kultur')],
    'graf-kart': [('ssb_fylker', 'fylke')],
    'graf-fylker': [('ssb_fylker', 'fylke')],
    'graf-fylker-endring': [('ssb_fylker', 'fylke')],
    'graf-anvendelse': [('ldir_anvendelse', 'vare')],
    'graf-kjott': [('ldir_kjott', 'dyreslag')],
    'graf-gront-pris': [('ldir_gront_pris', 'vare')],
    'graf-gront-varer': [('ldir_gront_varer', 'vare')],
    'graf-gront-utvikling': [('ldir_gront_varer', 'vare')],   # bare de åtte største, se storste_varer()
    'graf-kanaler-siste': [('ldir_kanaler', 'kanal')],
    'graf-varegrupper': [('ldir_varegrupper', 'varegruppe')],
    'graf-kanaler': [('ldir_kanaler', 'kanal')],
    'graf-europa': [('eurostat_europa', 'land')],
    'graf-norden': [('norden_andel', 'land')],
    'graf-forbruk': [('fibl_forbruk', 'land')],
}

IKON_SOK = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'aria-hidden="true" focusable="false"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>')


def sokefelt_html(til_rot):
    """Søkefeltet i menyen øverst. til_rot er veien fra siden til roten av nettstedet: '', '../' eller '../../'."""
    return (f'<form class="oko-sokefelt" role="search" action="{til_rot}sok/" method="get">'
            f'<label class="oko-skjult" for="oko-sok">Søk i statistikk, publikasjoner og nyheter</label>{IKON_SOK}'
            '<input type="search" id="oko-sok" name="q" placeholder="Søk" maxlength="100" autocomplete="off" '
            'enterkeyhint="search" title="Søk i statistikk, publikasjoner og nyheter"></form>')


# ---------------------------------------------------------------------------------------------------
# Statistikken: fanene, nøkkeltallene og kortene leses ut av sidekoden (dashbord/side/index.html).

class _Node:
    __slots__ = ('tag', 'attrs', 'barn', 'forelder')

    def __init__(self, tag, attrs, forelder):
        self.tag, self.attrs, self.barn, self.forelder = tag, attrs, [], forelder

    def har(self, klasse):
        return klasse in (self.attrs.get('class') or '').split()

    def alle(self):
        for b in self.barn:
            if isinstance(b, _Node):
                yield b
                yield from b.alle()

    def finn(self, test):
        return [n for n in self.alle() if test(n)]

    def tekst(self, uten=None):
        """Teksten i elementet, uten elementer som «uten» slår til på."""
        biter = []

        def gaa(n):
            for b in n.barn:
                if isinstance(b, str):
                    biter.append(b)
                elif not (uten and uten(b)):
                    gaa(b)
                    if b.tag in ('p', 'li', 'h3', 'div'):
                        biter.append(' ')
        gaa(self)
        return ' '.join(''.join(biter).replace('\xa0', ' ').split())


class _Tre(HTMLParser):
    TOMME = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rot = _Node('rot', {}, None)
        self.naa = self.rot

    def handle_starttag(self, tag, attrs):
        n = _Node(tag, dict(attrs), self.naa)
        self.naa.barn.append(n)
        if tag not in self.TOMME:
            self.naa = n

    def handle_startendtag(self, tag, attrs):
        self.naa.barn.append(_Node(tag, dict(attrs), self.naa))

    def handle_endtag(self, tag):
        n = self.naa
        while n is not self.rot and n.tag != tag:
            n = n.forelder
        if n is not self.rot:
            self.naa = n.forelder

    def handle_data(self, data):
        self.naa.barn.append(data)


def _fylles_av_skript(n):
    """Tall og ord som settes inn i nettleseren («—» i sidekoden), og tabellene under «Vis tallene»."""
    return 'data-source' in n.attrs or n.tag in ('details', 'script', 'svg')


def les_kildenavn():
    """Navnene på kildene («Vis kildene») står i KILDER i side/oko.js."""
    with open(os.path.join(SIDE, 'oko.js'), encoding='utf-8') as f:
        js = f.read()
    blokk = re.search(r'\nconst KILDER = \{\n(.*?)\n\};', js, re.S)
    if not blokk:
        return {}
    return dict(re.findall(r"^  (\w+): \{\s*navn: '([^']+)'", blokk.group(1), re.M))


def les_datasett(mappe):
    """Leser datasettene én gang; returnerer en funksjon som gir radene i et datasett."""
    lager = {}

    def rader(navn):
        if navn not in lager:
            sti = os.path.join(mappe, navn + '.csv')
            if not os.path.exists(sti):
                lager[navn] = None
            else:
                with open(sti, encoding='utf-8-sig', newline='') as f:
                    lager[navn] = list(csv.DictReader(f))
        return lager[navn]
    return rader


def storste_varer(rader, antall=8):
    """De åtte varene figuren «Økologisk omsetning av de største varene» viser (samme utvalg som i oko.js)."""
    def tall(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    med = [r for r in rader if r.get('ikke_sammenlignbar') != 'ja' and tall(r.get('okologisk_tonn')) is not None]
    if not med:
        return []
    siste = max(int(r['aar']) for r in med)
    iaar = sorted((r for r in med if int(r['aar']) == siste), key=lambda r: -tall(r['okologisk_tonn']))
    return [r['vare'] for r in iaar[:antall]]


def navn_i_figur(graf_id, rader, advarsler):
    navn = []
    for datasett, kolonne in NAVN_I_FIGUR.get(graf_id, []):
        r = rader(datasett)
        if r is None:
            advarsler.append(f'{graf_id}: fant ikke datasettet {datasett}.csv – navnene i tallene er ikke med i søket')
            continue
        if r and kolonne not in r[0]:
            advarsler.append(f'{graf_id}: datasettet {datasett} har ingen kolonne «{kolonne}»')
            continue
        verdier = storste_varer(r) if graf_id == 'graf-gront-utvikling' else [x[kolonne] for x in r]
        for v in verdier:
            v = (v or '').strip()
            if v and v not in navn:
                navn.append(v)
    return sorted(navn, key=lag_bibliotek.sorteringsnokkel)


def les_statistikk(datasettmappe):
    """Én post per fane, per rad med nøkkeltall og per kort på statistikksiden."""
    with open(os.path.join(SIDE, 'index.html'), encoding='utf-8') as f:
        tre = _Tre()
        tre.feed(f.read())
    rot = tre.rot
    kildenavn = les_kildenavn()
    rader = les_datasett(datasettmappe)
    advarsler, poster, grafer = [], [], set()
    if not kildenavn:
        advarsler.append('fant ikke KILDER i side/oko.js – kildene er ikke med i søket i statistikken')

    faner = [(n.attrs.get('data-page'), n.tekst()) for n in rot.finn(lambda n: n.tag == 'button' and n.har('oko-tab'))]
    sider = {n.attrs.get('id'): n for n in rot.finn(lambda n: n.tag == 'section' and n.har('oko-page'))}

    for fane_id, fane in faner:
        side = sider.get(fane_id)
        if side is None:
            advarsler.append(f'fanen «{fane}» har ingen side i sidekoden')
            continue
        kort = side.finn(lambda n: n.tag == 'article' and n.har('oko-card'))
        titler = []
        kortposter = []
        for k in kort:
            h = next(iter(k.finn(lambda n: n.tag == 'h3')), None)
            if h is None or not k.attrs.get('id'):
                continue
            tittel = h.tekst()
            titler.append(tittel)
            note = next(iter(k.finn(lambda n: n.har('oko-card-note'))), None)
            graf = next(iter(k.finn(lambda n: n.har('oko-chart'))), None)
            beregning = ' '.join(n.tekst() for n in k.finn(lambda n: n.har('oko-beregning')))
            kilder = []
            for boks in k.finn(lambda n: 'data-kilder' in n.attrs):
                for kid in boks.attrs['data-kilder'].split():
                    if kildenavn.get(kid) and kildenavn[kid] not in kilder:
                        kilder.append(kildenavn[kid])
            if note is not None and not note.finn(lambda n: 'data-source' in n.attrs):
                tekst = note.tekst()            # forklaringen under tittelen
            elif note is None and graf is None:
                tekst = k.tekst(uten=lambda n: n.tag == 'h3' or _fylles_av_skript(n))   # tekstkort
            else:
                tekst = ''                      # forklaringen settes sammen i nettleseren; bruk utregningen
            post = {'gruppe': 'statistikk', 'slag': 'figur' if graf is not None else 'tekst', 'tittel': tittel,
                    'url': '#' + k.attrs['id'], 'fane': fane}
            if tekst:
                post['tekst'] = tekst
            if beregning:
                post['mer'] = beregning
            if graf is not None:
                grafer.add(graf.attrs.get('id'))
                navn = navn_i_figur(graf.attrs.get('id'), rader, advarsler)
                if navn:
                    post['navn'] = navn
            if kilder:
                post['kilder'] = kilder
            kortposter.append(post)

        poster.append({'gruppe': 'statistikk', 'slag': 'fane', 'tittel': fane,
                       'url': '' if fane_id == 'oversikt' else '#' + fane_id, 'fane': fane,
                       'tekst': 'Fane i statistikken: ' + ' · '.join(titler) if titler else 'Fane i statistikken.'})
        for blokk in side.finn(lambda n: n.tag == 'div' and n.har('oko-kpis') and n.attrs.get('id')):
            etiketter = [n.tekst() for n in blokk.finn(lambda n: n.har('oko-kpi-label'))]
            if etiketter:
                poster.append({'gruppe': 'statistikk', 'slag': 'nokkeltall', 'tittel': 'Nøkkeltall',
                               'url': '#' + blokk.attrs['id'], 'fane': fane, 'tekst': '; '.join(etiketter) + '.'})
        poster.extend(kortposter)

    for graf_id in NAVN_I_FIGUR:
        if graf_id not in grafer:
            advarsler.append(f'NAVN_I_FIGUR nevner {graf_id}, som ikke finnes i dashbord/side/index.html')
    return poster, advarsler


# ---------------------------------------------------------------------------------------------------
# Publikasjonene, nyhetene og arrangementene

def les_publikasjoner(sti):
    poster, _ = lag_bibliotek.les_med_id(sti)      # advarslene skrives ut av lag_bibliotek.py
    ut = []
    for p in poster:
        post = {'gruppe': 'publikasjoner', 'tittel': p['tittel'], 'url': p['url'], 'id': p['id'],
                'tekst': p['beskrivelse'], 'utgiver': p['utgiver'], 'aar': p['aar'],
                'kategori': lag_bibliotek.KAT_NAVN[p['kategori']],
                'underkategori': lag_bibliotek.UNDER_NAVN[(p['kategori'], p['underkategori'])],
                'vert': lag_bibliotek.vert(p['url'])}
        if p['forfattere']:
            post['forfattere'] = p['forfattere']
        if p['tema']:
            post['tema'] = [lag_bibliotek.TEMA_NAVN[t] for t in p['tema']]
        if p['spraak'] != 'no':
            post['sprak'] = p['spraak']
        if p['tilgang'] == 'abonnement':
            post['abonnement'] = True
        ut.append(post)
    return ut


def les_nyheter(sti, idag):
    nyheter, arrangementer, _, _ = lag_nyheter.les_liste(sti, idag)   # advarslene skrives ut av lag_nyheter.py
    ut_n, ut_a = [], []
    for p in nyheter:
        post = {'gruppe': 'nyheter', 'tittel': p['tittel'], 'url': p['url'], 'tekst': p['omtale'],
                'dato': p['dato'].isoformat(), 'naar': lag_nyheter.dato_tekst(p['dato']),
                'omrade': lag_nyheter.omrade_tekst(p), 'kilde': p['kilde'], 'avsender': p['avsender'], 'tema': p['tema']}
        for felt in ('oversatt', 'sprak'):
            if p.get(felt):
                post[felt] = p[felt]
        ut_n.append(post)
    for p in arrangementer:
        post = {'gruppe': 'arrangementer', 'tittel': p['tittel'], 'url': p['url'],
                'fra': p['fra'].isoformat(), 'til': p['til'].isoformat(),
                'naar': lag_nyheter.naar_tekst(p['fra'], p['til'], p.get('tid', '')),
                'sted': p['sted'], 'format': p['format'], 'omrade': lag_nyheter.omrade_tekst(p),
                'arrangor': p['arrangor'], 'avsender': p['avsender']}
        if p.get('omtale'):
            post['tekst'] = p['omtale']
        for felt in ('oversatt', 'sprak'):
            if p.get(felt):
                post[felt] = p[felt]
        ut_a.append(post)
    return ut_n, ut_a


# ---------------------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description='Lager søkeregisteret og søkesiden.')
    ap.add_argument('--publikasjoner', default=os.path.join(ROT, 'data', 'publikasjoner.csv'))
    ap.add_argument('--nyheter', default=os.path.join(ROT, 'data', 'nyheter.json'))
    ap.add_argument('--datasett', default=os.path.join(DASH, 'nettside', 'datasett'))
    ap.add_argument('--ut', default=os.path.join(DASH, 'nettside', 'sok'))
    ap.add_argument('--idag', default='', help='dagens dato (ÅÅÅÅ-MM-DD), til testing')
    a = ap.parse_args(argv)
    idag = datetime.date.fromisoformat(a.idag) if a.idag else datetime.date.today()

    statistikk, advarsler = les_statistikk(a.datasett)
    for adv in advarsler:
        print('ADVARSEL søk:', adv)
    publikasjoner = les_publikasjoner(a.publikasjoner) if os.path.exists(a.publikasjoner) else []
    nyheter, arrangementer = les_nyheter(a.nyheter, idag) if os.path.exists(a.nyheter) else ([], [])
    poster = statistikk + publikasjoner + nyheter + arrangementer
    if not poster:
        print('Søket ble ikke laget: fant ingenting å søke i.')
        return

    # Ingen dato eller klokkeslett i registeret: da endrer filen seg bare når innholdet endrer seg, og den
    # ukentlige kjøringen på GitHub publiserer ikke på nytt uten grunn.
    register = json.dumps({'poster': poster}, ensure_ascii=False, separators=(',', ':')) + '\n'

    with open(os.path.join(SIDE, 'sok.html'), encoding='utf-8') as f:
        mal = f.read()
    side = mal.replace('{{LOGO}}', lag_bibliotek.logo_html())
    # Datoen nederst endres når registeret er endret, altså når noe av det søket dekker, er endret
    # (se sist_oppdatert.py).
    import sist_oppdatert
    import sosterlenke
    with open(os.path.join(SIDE, 'sok.js'), encoding='utf-8') as f:
        skript = f.read()
    ekte = os.path.abspath(a.ut) == os.path.abspath(os.path.join(DASH, 'nettside', 'sok'))
    side = sist_oppdatert.stemple('sok', side, [('sok.js', skript), ('sok.json', register)], lagre=ekte)
    side = sosterlenke.sett_inn(side)
    igjen = sorted(set(re.findall(r'\{\{[A-ZÆØÅ_]+\}\}', side)))
    if igjen:
        raise SystemExit('Malen har plassholdere uten innhold: ' + ', '.join(igjen))

    os.makedirs(a.ut, exist_ok=True)
    with open(os.path.join(a.ut, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(side)
    for navn in ('sok.css', 'sok.js'):
        shutil.copyfile(os.path.join(SIDE, navn), os.path.join(a.ut, navn))
    with open(os.path.join(a.ut, 'sok.json'), 'w', encoding='utf-8') as f:
        f.write(register)
    kb = os.path.getsize(os.path.join(a.ut, 'sok.json')) / 1024
    print(f'Søket er laget i {a.ut}: {len(statistikk)} poster fra statistikken, {len(publikasjoner)} publikasjoner, '
          f'{len(nyheter)} nyheter og {len(arrangementer)} arrangementer ({kb:.0f} kB).')


if __name__ == '__main__':
    # Kjørt direkte: les valgene fra kommandolinjen. Kjørt fra lag_nettside.py: bruk standardvalgene.
    main(None if os.path.basename(sys.argv[0]) == 'lag_sok.py' else [])
