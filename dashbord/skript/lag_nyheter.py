"""Lager nyhetssiden på okologiskitall.no/nyheter/.

Sakene står i data/nyheter.json: «nyheter» og «arrangementer». Skriptet sjekker postene og lager
dashbord/nettside/nyheter/index.html fra malen dashbord/side/nyheter.html. Alle sakene står i selve
HTML-en, så siden kan leses uten JavaScript og av søkemotorer; nyheter.js bytter mellom nyheter og
arrangementer og filtrerer på område og tema.

Kjør:  python3 dashbord/skript/lag_nyheter.py      (lag_nettside.py kjører det også)
Test med en annen liste:  python3 dashbord/skript/lag_nyheter.py --data liste.json --ut mappe

Feltene i data/nyheter.json:
  oppdatert      datoen listen sist ble gjennomgått (ÅÅÅÅ-MM-DD); vises som «Kildene ble sist gjennomgått» øverst på siden

  nyheter – én post per sak:
    dato         datoen saken ble lagt ut hos kilden (ÅÅÅÅ-MM-DD)
    omrade       se OMRADER under; settes etter hva saken handler om, ikke hvor kilden holder til
    hvor         valgfritt: land eller «EU» når området er Europa eller Internasjonalt
    kilde        hvem som har lagt ut saken
    avsender     hva slags kilde det er (interesseorganisasjon, forskningssenter, offentlig etat …)
    tema         se TEMAER under
    tittel       kildens egen tittel
    oversatt     valgfritt: norsk oversettelse av titler på finsk, islandsk og andre språk enn
                 skandinavisk og engelsk
    sprak        valgfritt: språkkoden til tittelen (da, sv, fi, is, en, de …) når den ikke er norsk
    url          lenken til saken hos kilden (https://)
    omtale       én til tre setninger på norsk, med egne ord
    ogsaa_navn, ogsaa_url   valgfritt: en annen kilde som har samme sak

  arrangementer – én post per arrangement:
    fra, til     første og siste dag (ÅÅÅÅ-MM-DD); like for arrangementer på én dag
    tid          valgfritt: klokkeslett, for eksempel «kl. 10–15»
    sted         stedet, eller «Digitalt»
    format       se FORMATER under
    omrade, hvor som for nyheter
    arrangor     hvem som arrangerer
    kilde, avsender   hvor arrangementet ble funnet, og hva slags kilde det er
    tittel, oversatt, sprak, url   som for nyheter
    omtale       valgfritt: én setning på norsk

Arrangementer som er holdt, tas ikke med. Poster med feil hoppes over med en advarsel, så resten av
siden blir laget. Reglene for hvilke saker som skal med, står i dashbord/NYHETSAGENT.md.
"""
import argparse, datetime, html, json, os, re, shutil, sys

HER = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.abspath(os.path.join(HER, '..'))
ROT = os.path.abspath(os.path.join(DASH, '..'))
SIDE = os.path.join(DASH, 'side')

OMRADER = ['Norge', 'Danmark', 'Sverige', 'Finland', 'Island', 'Europa', 'Internasjonalt']
TEMAER = ['Politikk og støtte', 'Marked', 'Regelverk', 'Forskning og kunnskap']
FORMATER = ['Fysisk', 'Digitalt', 'Fysisk og digitalt']

MND = ['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober',
       'november', 'desember']
UKEDAGER = ['Mandag', 'Tirsdag', 'Onsdag', 'Torsdag', 'Fredag', 'Lørdag', 'Søndag']

IKON_UT = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 17 17 7"/><path d="M8 7h9v9"/></svg>')
IKON_KALENDER = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                 'stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="16" rx="2"/>'
                 '<path d="M3 10h18"/><path d="M8 3v4"/><path d="M16 3v4"/></svg>')


def e(tekst):
    return html.escape(str(tekst), quote=True)


def kode(tekst):
    """Kort kode til data-attributter og adresser: «Politikk og støtte» → «politikk-og-stotte»."""
    t = tekst.lower().replace('æ', 'ae').replace('ø', 'o').replace('å', 'a')
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def dato_tekst(d):
    return f'{d.day}. {MND[d.month - 1]} {d.year}'


def naar_tekst(fra, til, tid=''):
    if til == fra:
        tekst = f'{UKEDAGER[fra.weekday()]} {dato_tekst(fra)}'
    elif (fra.year, fra.month) == (til.year, til.month):
        tekst = f'{fra.day}.–{til.day}. {MND[fra.month - 1]} {fra.year}'
    elif fra.year == til.year:
        tekst = f'{fra.day}. {MND[fra.month - 1]}–{til.day}. {MND[til.month - 1]} {fra.year}'
    else:
        tekst = f'{dato_tekst(fra)}–{dato_tekst(til)}'
    return f'{tekst}, {tid}' if tid else tekst


def omrade_tekst(p):
    return f"{p['omrade']} ({p['hvor']})" if p.get('hvor') else p['omrade']


def les_dato(verdi):
    return datetime.date.fromisoformat(str(verdi).strip())


def sjekk_felles(p, krav):
    """Returnerer en feiltekst, eller None når posten er i orden."""
    for felt in krav:
        if not str(p.get(felt, '')).strip():
            return f'mangler «{felt}»'
    if not str(p['url']).startswith('https://'):
        return 'lenken må begynne med https://'
    if p['omrade'] not in OMRADER:
        return f"ukjent område «{p['omrade']}»"
    if p.get('ogsaa_navn') and not str(p.get('ogsaa_url', '')).startswith('https://'):
        return '«ogsaa_url» må begynne med https://'
    return None


def les_liste(sti, idag):
    with open(sti, encoding='utf-8') as f:
        data = json.load(f)
    advarsler, nyheter, arrangementer, sett = [], [], [], set()

    for i, p in enumerate(data.get('nyheter', []), 1):
        navn = f"nyhet {i} ({str(p.get('tittel', ''))[:40]})"
        feil = sjekk_felles(p, ['dato', 'omrade', 'kilde', 'avsender', 'tema', 'tittel', 'url', 'omtale'])
        if not feil and p['tema'] not in TEMAER:
            feil = f"ukjent tema «{p['tema']}»"
        if not feil:
            try:
                p['dato'] = les_dato(p['dato'])
            except ValueError:
                feil = 'datoen må skrives ÅÅÅÅ-MM-DD'
        if not feil and p['dato'] > idag:
            feil = 'datoen ligger fram i tid'
        if not feil and p['url'] in sett:
            feil = 'samme lenke står to ganger'
        if feil:
            advarsler.append(f'{navn}: {feil}')
            continue
        sett.add(p['url'])
        nyheter.append(p)

    for i, p in enumerate(data.get('arrangementer', []), 1):
        navn = f"arrangement {i} ({str(p.get('tittel', ''))[:40]})"
        feil = sjekk_felles(p, ['fra', 'til', 'sted', 'format', 'omrade', 'arrangor', 'kilde', 'avsender', 'tittel', 'url'])
        if not feil and p['format'] not in FORMATER:
            feil = f"ukjent format «{p['format']}»"
        if not feil:
            try:
                p['fra'], p['til'] = les_dato(p['fra']), les_dato(p['til'])
            except ValueError:
                feil = 'datoene må skrives ÅÅÅÅ-MM-DD'
        if not feil and p['til'] < p['fra']:
            feil = '«til» er før «fra»'
        if not feil and p['url'] in sett:
            feil = 'samme lenke står to ganger'
        if feil:
            advarsler.append(f'{navn}: {feil}')
            continue
        sett.add(p['url'])
        if p['til'] >= idag:          # arrangementer som er holdt, tas ikke med
            arrangementer.append(p)

    nyheter.sort(key=lambda p: p['dato'], reverse=True)   # stabil: samme dag beholder rekkefølgen i filen
    arrangementer.sort(key=lambda p: (p['fra'], p['til']))
    try:
        oppdatert = les_dato(data.get('oppdatert', ''))
    except ValueError:
        oppdatert = idag
        advarsler.append('«oppdatert» mangler eller er ikke en dato; bruker dagens dato')
    return nyheter, arrangementer, oppdatert, advarsler


def sprak_attr(p):
    return f' lang="{e(p["sprak"])}"' if p.get('sprak') else ''


def tittel_html(p):
    return (f'<h3 class="nyh-tittel"><a href="{e(p["url"])}" target="_blank" rel="noopener"{sprak_attr(p)}>'
            f'{e(p["tittel"])}{IKON_UT}</a></h3>')


def nyhet_html(p):
    linjer = [
        f'<li class="nyh-post" data-omrade="{kode(p["omrade"])}" data-tema="{kode(p["tema"])}">',
        f'  <p class="nyh-meta"><time datetime="{p["dato"].isoformat()}">{dato_tekst(p["dato"])}</time> · '
        f'{e(omrade_tekst(p))} · {e(p["kilde"])}</p>',
        '  ' + tittel_html(p),
    ]
    if p.get('oversatt'):
        linjer.append(f'  <p class="nyh-oversatt">På norsk: {e(p["oversatt"])}</p>')
    linjer.append(f'  <p class="nyh-omtale">{e(p["omtale"])}</p>')
    if p.get('ogsaa_navn'):
        linjer.append(f'  <p class="nyh-ogsaa">Samme sak hos <a href="{e(p["ogsaa_url"])}" target="_blank" '
                      f'rel="noopener">{e(p["ogsaa_navn"])}</a></p>')
    linjer.append(f'  <p class="nyh-merker"><span>{e(p["tema"])}</span><span>Avsender: {e(p["avsender"])}</span></p>')
    linjer.append('</li>')
    return '\n'.join('          ' + l for l in linjer)


def arrangement_html(p):
    linjer = [
        f'<li class="nyh-post nyh-arr" data-omrade="{kode(p["omrade"])}" data-til="{p["til"].isoformat()}">',
        f'  <p class="nyh-naar">{IKON_KALENDER}<time datetime="{p["fra"].isoformat()}">'
        f'{e(naar_tekst(p["fra"], p["til"], p.get("tid", "")))}</time><span>{e(p["sted"])}</span></p>',
        f'  <p class="nyh-meta">Arrangør: {e(p["arrangor"])} · {e(omrade_tekst(p))}</p>',
        '  ' + tittel_html(p),
    ]
    if p.get('oversatt'):
        linjer.append(f'  <p class="nyh-oversatt">På norsk: {e(p["oversatt"])}</p>')
    if p.get('omtale'):
        linjer.append(f'  <p class="nyh-omtale">{e(p["omtale"])}</p>')
    linjer.append(f'  <p class="nyh-merker"><span>{e(p["format"])}</span><span>Avsender: {e(p["avsender"])}</span></p>')
    linjer.append('</li>')
    return '\n'.join('          ' + l for l in linjer)


def omrader_html(nyheter):
    knapper = [f'    <button type="button" data-omrade="" aria-pressed="true">Alle områder '
               f'<span class="nyh-antall">{len(nyheter)}</span></button>']
    for o in OMRADER:
        n = sum(1 for p in nyheter if p['omrade'] == o)
        knapper.append(f'    <button type="button" data-omrade="{kode(o)}" aria-pressed="false">{e(o)} '
                       f'<span class="nyh-antall">{n}</span></button>')
    return '\n'.join(knapper)


def temaer_html(nyheter):
    knapper = [f'          <button type="button" data-tema="" aria-pressed="true"><span>Alle temaer</span>'
               f'<span class="nyh-antall">{len(nyheter)}</span></button>']
    for t in TEMAER:
        n = sum(1 for p in nyheter if p['tema'] == t)
        knapper.append(f'          <button type="button" data-tema="{kode(t)}" aria-pressed="false"><span>{e(t)}</span>'
                       f'<span class="nyh-antall">{n}</span></button>')
    return '\n'.join(knapper)


def logo_html():
    with open(os.path.join(SIDE, 'index.html'), encoding='utf-8') as f:
        tekst = f.read()
    svg = re.search(r'<svg class="oko-logo-merke".*?</svg>', tekst, re.S)
    ord_ = re.search(r'<span class="oko-logo-ord">.*?</span></span>', tekst, re.S)
    if not svg or not ord_:
        raise SystemExit('Fant ikke logoen i dashbord/side/index.html')
    return svg.group(0) + '\n          ' + ord_.group(0)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Lager nyhetssiden.')
    ap.add_argument('--data', default=os.path.join(ROT, 'data', 'nyheter.json'))
    ap.add_argument('--ut', default=os.path.join(DASH, 'nettside', 'nyheter'))
    ap.add_argument('--idag', default='', help='dagens dato (ÅÅÅÅ-MM-DD), til testing')
    a = ap.parse_args(argv)
    idag = les_dato(a.idag) if a.idag else datetime.date.today()

    nyheter, arrangementer, oppdatert, advarsler = les_liste(a.data, idag)
    for adv in advarsler:
        print('ADVARSEL nyheter:', adv)
    if not nyheter:
        print('Nyhetssiden ble ikke laget: ingen gyldige nyheter.')
        return

    with open(os.path.join(SIDE, 'nyheter.html'), encoding='utf-8') as f:
        mal = f.read()
    ingen_arr = '          <li class="nyh-post nyh-ingen">Ingen kommende arrangementer er lagt inn.</li>'
    if HER not in sys.path:
        sys.path.insert(0, HER)
    import lag_sok  # søkefeltet i menyen. Her, ikke øverst: lag_sok.py bruker funksjonene i denne filen
    side = (mal.replace('{{LOGO}}', logo_html())
               .replace('{{SOKEFELT}}', lag_sok.sokefelt_html('../'))
               .replace('{{OMRADER}}', omrader_html(nyheter))
               .replace('{{TEMAER}}', temaer_html(nyheter))
               .replace('{{NYHETER}}', '\n'.join(nyhet_html(p) for p in nyheter))
               .replace('{{ARRANGEMENTER}}', '\n'.join(arrangement_html(p) for p in arrangementer) or ingen_arr)
               .replace('{{ANTALL_NYHETER}}', str(len(nyheter)))
               .replace('{{ANTALL_ARRANGEMENTER}}', str(len(arrangementer))))
    # Datoen nederst endres når en sak eller et arrangement er lagt til, tatt bort eller endret, eller
    # tekstene eller skriptet er endret (se sist_oppdatert.py). Datoen kildene sist ble gjennomgått, settes
    # inn etterpå og teller ikke med: en gjennomgang uten funn endrer ikke innholdet på siden.
    import sist_oppdatert
    import sosterlenke
    with open(os.path.join(SIDE, 'nyheter.js'), encoding='utf-8') as f:
        skript = f.read()
    ekte = os.path.abspath(a.ut) == os.path.abspath(os.path.join(DASH, 'nettside', 'nyheter'))
    side = sist_oppdatert.stemple('nyheter', side, [('nyheter.js', skript)], lagre=ekte)
    side = sosterlenke.sett_inn(side)
    side = (side.replace('{{OPPDATERT_ISO}}', oppdatert.isoformat())
                .replace('{{OPPDATERT}}', dato_tekst(oppdatert)))
    igjen = sorted(set(re.findall(r'\{\{[A-Z_]+\}\}', side)))
    if igjen:
        raise SystemExit('Malen har plassholdere uten innhold: ' + ', '.join(igjen))

    os.makedirs(a.ut, exist_ok=True)
    with open(os.path.join(a.ut, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(side)
    for navn in ('nyheter.css', 'nyheter.js'):
        shutil.copyfile(os.path.join(SIDE, navn), os.path.join(a.ut, navn))
    print(f'Nyhetssiden er laget i {a.ut}: {len(nyheter)} nyheter og {len(arrangementer)} arrangementer, '
          f'kildene sist gjennomgått {oppdatert.isoformat()}.')


if __name__ == '__main__':
    main()
