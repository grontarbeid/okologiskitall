"""Lager rapporten «Hvorfor handler vi (ikke) økologisk?» som PDF.

Teksten og utseendet står i mal.html, og figurene med tallene står i figurer.py. Her står kildene, tabellene på
side 6 og 15 og det som setter alt sammen. Se README.md i samme mappe for hvordan du retter noe.

Kjøres fra repoets rot:
  python3 dashbord/rapporter/hvorfor-handler-vi-ikke-okologisk/lag_rapport.py --ut MAPPE    prøveutgave i MAPPE
  python3 dashbord/rapporter/hvorfor-handler-vi-ikke-okologisk/lag_rapport.py --publiser    skriver over PDF-en på nettstedet

Trenger Python 3 med pikepdf, Node med Playwright (Chromium) og skriftene Inter og Inter Display.
Skriptet stopper hvis en side har for mye tekst, eller hvis skriftene mangler.
"""
import argparse, html, os, re, subprocess, sys, tempfile
import figurer as f

HER = os.path.dirname(os.path.abspath(__file__))
NAVN = 'hvorfor-handler-vi-ikke-okologisk.pdf'
NETTSIDE = os.path.abspath(os.path.join(HER, '..', '..', 'nettside', 'publikasjoner', NAVN))
TITTEL = 'Hvorfor handler vi (ikke) økologisk? Likheter og forskjeller mellom forbrukere i Norden og Europa'

# Kildene. Nøkkelen brukes i notene: [[debio:9, 32; agri:12]] betyr Debio Marked side 9 og 32 og AgriAnalyse side 12.
# Sidetallene er de som er trykt i rapportene.
KILDER = {  # nøkkel: (kort navn i notene, full oppføring, tittel, lenke, tillegg)
 'agri': ('AgriAnalyse', 'AgriAnalyse 2025', 'Bunger og Tufte', 'Sårbarhet for økologisk grøntproduksjon i Norge', 'https://www.agrianalyse.no/getfile.php/138656-1739263452/Dokumenter/Dokumenter%202025/Rapport%202%20-%202025%20S%C3%A5rbarhet%20for%20%C3%B8kologisk%20gr%C3%B8ntproduksjon%20i%20Norge.pdf', 'Rapport 2–2025.'),
 'bordbia': ('Bord Bia', 'Bord Bia 2022', 'Green Seed Nordic for irske Bord Bia', 'Organic Market Sweden & Denmark', 'https://irishorganicassociation.ie/wp-content/uploads/Organic-Market-Sweden-Denmark-Bord-Bia-2022.pdf', ''),
 'cour': ('Cour', 'Cour des comptes 2022', 'Den franske riksrevisjonen', 'Le soutien à l’agriculture biologique', 'https://www.vie-publique.fr/rapport/285540-soutien-l-agriculture-biologique-rapport-de-la-cour-des-comptes', ''),
 'debio': ('Debio', 'Debio Marked 2026', '', 'Maten og markedet – Kundeinnsikt og økologisk omsetning 2025', 'https://debiomarked.no/nyheter/okokundene-er-klare-er-markedet-det/', ''),
 'defra': ('Defra', 'Defra 2026', 'Det britiske landbruks- og miljødepartementet', 'Organic Action Plan for England', 'https://www.gov.uk/government/publications/organic-action-plan-for-england/organic-action-plan-for-england', ''),
 'eca': ('Revisjonsretten', 'Revisjonsretten 2024', 'Den europeiske revisjonsretten', 'Special report 19/2024: Organic farming in the EU', 'https://www.eca.europa.eu/en/publications/sr-2024-19', ''),
 'ek': ('Europakommisjonen', 'Europakommisjonen 2023', '', 'Organic farming in the EU – A decade of organic growth', 'https://agriculture.ec.europa.eu/news/organic-farming-eu-decade-growth-2023-01-18_en', 'Market Brief 20.'),
 'icrofs': ('ICROFS', 'ICROFS 2023', 'Bech-Larsen m.fl.', 'Markedet for økologiske produkter 2023 – drivkræfter og barrierer for vækst', 'https://icrofs.dk/aktuelt/nyheder/nyhed/artikel/ny-vidensyntese-markedet-for-oekologiske-produkter-2023-drivkraefter-og-barrierer-for-vaekst', ''),
 'jbv': ('Jordbruksverket', 'Jordbruksverket 2018', '', 'Åtgärdsplan för att öka produktion, konsumtion och export av ekologiska livsmedel', 'https://www2.jordbruksverket.se/download/18.6412fcaf162e485c3c1b4ecf/1524546625771/ra18_16.pdf', 'Rapport 2018:16.'),
 'ldir16': ('Ldir. 2016', 'Landbruksdirektoratet 2016', '', 'Muligheter og flaskehalser i produksjon og marked for økologisk frukt, bær og grønnsaker', 'https://www.landbruksdirektoratet.no/nb/nyhetsrom/rapporter/muligheter-og-flaskehalser-i-produksjon-og-marked-for-okologisk-frukt-baer-og-gronnsaker', 'Rapport 10/2016.'),
 'ldir26': ('Ldir. 2026', 'Landbruksdirektoratet 2026', '', 'Utkast til tiltaksplaner for økologisk jordbruk', 'https://www.landbruksdirektoratet.no/nb/nyhetsrom/rapporter/utkast-til-tiltaksplaner-for-okologisk-jordbruk', 'Rapport 60/2026.'),
 'ldir4': ('Ldir. 4/2026', 'Landbruksdirektoratet 4/2026', '', 'Produksjon av økologiske jordbruksvarer. Rapport for 2025', 'https://www.landbruksdirektoratet.no/nb/filarkiv/rapporter/Produksjon%20av%20%C3%B8kologiske%20jordbruksvarer%202025%20Rapport%202026%204.pdf', 'Rapport 4/2026.'),
 'luke': ('Luke', 'Luke 2021', 'Mäki m.fl.', 'Luomubuumi – Lisää luomutuotteita rohkeilla kokeiluilla ja paremmalla osaamisella', 'https://urn.fi/URN:ISBN:978-952-380-173-8', 'Luonnonvara- ja biotalouden tutkimus 19/2021.'),
 'island': ('Matvælaráðuneytið', 'Matvælaráðuneytið 2024', 'Matdepartementet på Island', 'Efling lífrænnar matvælaframleiðslu – Aðgerðaáætlun', 'https://www.stjornarradid.is/efst-a-baugi/frettir/stok-frett/2024/08/27/Efling-lifraennar-matvaelaframleidslu-Adgerdaaaetlun/', 'Handlingsplan.'),
 'nordisk': ('Nordisk', 'Nordisk ministerråd 2020', 'Pekala, Rambøll', 'Market analysis of organic foods in the Nordic and Baltic countries', 'https://www.norden.org/en/publication/market-analysis-organic-foods-nordic-and-baltic-countries', 'TemaNord 2019:540.'),
 'ot4eu': ('OrganicTargets4EU', 'OrganicTargets4EU 2025', 'Schiavo', 'Socio-economic impact assessment of scenarios, at sectoral and focus country level', 'https://orgprints.org/id/eprint/56757/', 'Delrapport D3.2.'),
 'proluomu': ('Pro Luomu', 'Pro Luomu 2017', 'Kottila', 'Katse mahdollisuuksiin – Elintarvikevalmistajien näkemykset luomun tulevaisuudesta', 'https://proluomu.fi/elintarvikeyritykset-luottavat-luomun-imuun/', ''),
 'sweco': ('Sweco', 'Sweco 2025', 'Sweco for Jordbruksverket', 'Kartläggning och analys av utbudet av svenska ekologiska livsmedel', 'https://webbutiken.jordbruksverket.se/sv/artiklar/ra252.html', 'RA25:2.'),
 'vista': ('Vista', 'Vista Analyse 2012', 'Pedersen m.fl.', 'Evaluering av tilskudd som skal bidra til økt produksjon og forbruk av økologisk mat', 'https://www.vista-analyse.no/site/assets/files/5820/va-rapport_2012-36_evaluering_av_tilskudd_som_skal_bidra_til_okt_produksjon_og_forbruk_av_okologisk_mat.pdf', 'Rapport 2012/36.'),
 'wur23': ('Wageningen 2023', 'Wageningen 2023', 'Migchels m.fl., Wageningen Livestock Research', 'Het perspectief van biologische landbouw', 'https://doi.org/10.18174/629169', ''),
 'wur26': ('Wageningen 2026', 'Wageningen 2026', 'van Wassenaer m.fl., Wageningen Social & Economic Research', 'Stimulering van de vraag naar biologische landbouwproducten uit Nederland', 'https://doi.org/10.18174/719294', 'Rapport 2026-053.'),
}

# Tabellene på side 6 (LIKT: tittel, tekst, land med hake) og side 15 (MOTIV: j = viktig grunn, h = nevnt i mindre grad, - = ikke nevnt;
# rekkefølgen er NO DK FI FR SE), og navnene i innholdslisten på side 2.
INNHOLD = {'Rammeverket': 'Rammeverket: COM-B', 'Sammenligning': 'Sammenligning av sju land', 'Grunnlaget': 'Grunnlaget og forbehold', 'Kapasitet: kunnskap, hukommelse og ferdigheter': 'Kapasitet: kunnskap og hukommelse', 'Kilder': 'Kilder med lenker'}
ALLE = 'NO DK EN FI FR NL SE'.split()   # Norge først, så alfabetisk
LIKT = [
 ('De kjøper av de samme grunnene', 'Helse, miljø og ønsket om å unngå syntetiske sprøytemidler går igjen som viktige grunner.[[agri:9; ek:20; nordisk:20, 36, 54; jbv:31; debio:10; luke:9; cour:81, 188]]', 'DK SE NO FI FR'),
 ('De samme gruppene kjøper mest', 'Kvinner og folk med høy utdanning går igjen, i Skandinavia også folk med høy inntekt. Alderen varierer. Slike trekk forklarer bare litt av hvorfor noen kjøper mer enn andre.[[icrofs:15–16; nordisk:21, 36, 54, 65; luke:8; debio:9, 11]]', 'DK SE NO FI'),
 ('Få setter økologisk blant det viktigste', 'Rundt 10 % gjør det i Norge (2025) og Danmark (2017), men spørsmålene var ulike. I en nyere dansk undersøkelse kalte 53 % det viktig. I Finland er økologisk nr. 6.[[icrofs:9; debio:32; bordbia:61; nordisk:37]]', 'DK NO FI'),
 ('Prisen er et hinder', 'I 2022 mente minst 78 % i alle EU-land at økologisk mat er mindre overkommelig i pris enn annen mat.[[ek:20; debio:10, 38, 41; nordisk:37; wur26:23; cour:79; defra:18]]', 'DK SE NO FI NL FR EN'),
 ('Mange vet lite om hva merket krever', 'Merket er ofte godt kjent, men innholdet er uklart. I Danmark gjelder det særlig dem som kjøper sjelden.[[icrofs:18; sweco:21; debio:8–10; wur26:16; cour:123, 156; defra:7]]', 'DK SE NO NL FR EN'),
 ('De som ser forskjellen, betaler gjerne mer', 'I alle de sju landene knytter rapportene viljen til å kjøpe eller betale mer til at folk forstår hva de får igjen.[[debio:8–9, 38, 41; sweco:20; nordisk:37; wur26:16; cour:123; defra:7–8]]', 'DK SE NO FI NL FR EN'),
 ('Noe annet virker nesten like bra', 'Mat fra eget land eller med andre merker frister mer, ofte fordi folk tror fordelene er de samme.[[icrofs:13, 19; sweco:22; nordisk:37, 57; wur26:16; cour:79, 126]]', 'DK SE NO FI NL FR'),
]
MOTIV = [('Færre sprøytemidler', 'jjjjj'), ('Helse', 'jjjjj'), ('Miljø', 'jjjjj'), ('Dyrevelferd', 'jj--j'), ('Smak', 'jjj--')]

noter, nr, BRUKT = [], {}, set()


def note(m):
    """Gjør [[debio:9, 32]] om til et notetall. Lik kilde og side får samme nummer."""
    tekst = []
    for del_ in m.group(1).split(';'):
        k, sider = del_.strip().split(':', 1)
        tekst.append(f'{KILDER[k][0]}: {sider.strip()}')   # KeyError ved ukjent kilde
        BRUKT.add(k)
    s = '. '.join(tekst) + '.'
    if s not in nr:
        noter.append(s); nr[s] = len(noter)
    return f'<sup><a href="#n{nr[s]}">{nr[s]}</a></sup>'


def likt():
    ut = '<div class="th"></div>' + ''.join(f'<div class="th{" nor" if l == "NO" else ""}">{l}</div>' for l in ALLE)
    for tit, tekst, land in LIKT:
        har = land.split()
        ut += f'<div class="tx"><b>{tit}</b>{tekst}</div>' + ''.join(f'<div{" class=nor" if l == "NO" else ""}>{"<u>✓</u>" if l in har else "<s></s>"}</div>' for l in ALLE)
    return ut


def motivtabell():
    h = '<table class="mt"><tr><th></th>' + ''.join(f'<th{" class=nor" if l == "NO" else ""}>{l}</th>' for l in 'NO DK FI FR SE'.split()) + '</tr>'
    m = {'j': '<i class="j"></i>', 'h': '<i class="hv"></i>', '-': ''}
    for n, r in MOTIV:
        h += f'<tr><td>{n}</td>' + ''.join(f'<td{" class=nor" if i == 0 else ""}>{m[c]}</td>' for i, c in enumerate(r)) + '</tr>'
    return h + '</table>'


def bygg(html_ut):
    """Setter figurer, noter og sidetall inn i malen og skriver ferdig HTML til html_ut."""
    with open(os.path.join(HER, 'mal.html'), encoding='utf-8') as fil:
        s = fil.read()
    s = s.replace('{{likt}}', likt()).replace('{{motivtabell}}', motivtabell())
    s = re.sub(r'\[\[(.+?)\]\]', note, s)
    s = s.replace('</sup><sup>', ', ')
    for r, f_ in (('opp', '#0b6e4f'), ('flat', '#6b6b6b'), ('ned', '#c62f2e')):
        s = s.replace('{{pil_' + r + '}}', f.pil(r, f_))
    for k in re.findall(r'\{\{(\w+)\}\}', s):
        if hasattr(f, k): s = s.replace('{{' + k + '}}', getattr(f, k)())
    s = s.replace('{{folk30}}', f.folk(30, '#ffd166')).replace('{{folk14}}', f.folk(14, '#ffd166'))
    li_ = [f'<li id="n{i}">{html.escape(n)}</li>' for i, n in enumerate(noter, 1)]; DELT = 74   # notene står på to sider
    s = s.replace('{{noter1}}', ''.join(li_[:DELT])).replace('{{noter2}}', ''.join(li_[DELT:])).replace('{{notestart}}', str(DELT + 1))
    li = ''.join(f'<li><b>{html.escape(navn)}.</b> {html.escape(a) + ": " if a else ""}<a href="{html.escape(u)}">{html.escape(ti)}</a>.{" <span style='white-space:nowrap'>" + html.escape(x) + "</span>" if x else ""}</li>'
                 for _, navn, a, ti, u, x in sorted((v for k, v in KILDER.items() if k != 'ldir4'), key=lambda v: v[1].lower()))
    s = s.replace('{{kilder}}', f'<ol class="kl">{li}</ol>').replace('{{ldir4}}', KILDER['ldir4'][4])
    s = re.sub(r'(\d) (%|€|kr\b|mill|milliarder|euro\b)', '\\1\u00a0\\2', s)
    s = re.sub(r'\b(ca\.|nr\.|kl\.) (?=\d)', '\\1\u00a0', s)
    s = re.sub(r'(?<=\d)–(?=\d)', '\u2060–\u2060', s)   # 10–40 % skal ikke deles over to linjer
    s = s.replace('Ø-merket', 'Ø\u2011merket').replace('1. januar', '1.\u00a0januar')   # ikke brytes over to linjer
    # innhold: tittel og sidetall hentes fra sidene selv
    deler = s.split('</section>'); ut, rader, side = [], [], {}
    for i, d in enumerate(deler[:-1], 1):
        tit = re.search(r'<p class="del">(.*?)</p>', d) or re.search(r'<h2[^>]*>(.*?)</h2>', d)
        if i > 2 and tit and 'fortsatt' not in tit.group(1):
            tit = re.sub(r' \((?:behaviour|capability|opportunity|motivation)\)', '', tit.group(1)); side[tit] = i; bok = re.search(r'<section class="side ([COMB])"', d)
            em = f'<em class="{bok.group(1).lower()}">{bok.group(1)}</em>' if bok else '<em></em>'
            rader.append(f'<a href="#s{i}"><span>{i}</span>{em}{INNHOLD.get(tit, tit)}</a>')
        deler[i - 1] = re.sub(r'<section class="', f'<section id="s{i}" class="', d, count=1)
    deler[1] = deler[1].replace('{{innhold}}', '<nav class="innhold">' + ''.join(rader) + '</nav>')
    HENV = {'grunnlaget': 'Grunnlaget', 'kilder': 'Kilder', 'ramme': 'Rammeverket', 'ki': 'Slik er KI brukt', 'sammenligning': 'Sammenligning', 'likheter': 'Likheter', 'grep': 'Hva betyr det for Norge?', 'motiver': 'Motivasjon: grunnene til å kjøpe', 'kjokken': 'Mulighet: offentlige kjøkken'}
    def henv(m):   # {{side_x}} gir «side 4», {{Side_x}} gir «Side 4», {{side_x_kort}} gir bare «4»; alle med lenke
        n = side[HENV[m.group(2).removesuffix('_kort')]]
        return f'<a href="#s{n}">{"" if m.group(2).endswith("_kort") else m.group(1) + "ide&nbsp;"}{n}</a>'
    deler = [re.sub(r'\{\{([Ss])ide_(\w+)\}\}', henv, d) for d in deler]
    for i, d in enumerate(deler[:-1], 1):
        ut.append(d + (f'<footer class="bunn"><span>Hvorfor handler vi (ikke) økologisk? okologiskitall.no, laget med KI</span><span>{i}</span></footer>' if i > 1 else '') + '</section>')
    s = ''.join(ut) + deler[-1]
    assert '{{' not in s and '[[' not in s, re.findall(r'\{\{\w+\}\}|\[\[.{0,30}', s)
    with open(html_ut, 'w', encoding='utf-8') as fil:
        fil.write(s)
    print(len(noter), 'noter,', len(deler) - 1, 'sider. Ikke brukt i noter:', sorted(set(KILDER) - BRUKT))


def opplysninger(inn, ut):
    """Legger inn tittel, utgiver og at rapporten er laget med KI i selve PDF-filen."""
    import pikepdf
    ki = 'Laget med kunstig intelligens (Claude fra Anthropic) for okologiskitall.no. Se side 20.'
    ord_ = 'økologisk mat, forbrukere, COM-B, Norden, Europa, laget med KI'
    with pikepdf.open(inn) as p:
        with p.open_metadata(set_pikepdf_as_editor=False) as m:
            m['dc:title'], m['dc:creator'], m['dc:publisher'] = TITTEL, ['okologiskitall.no'], ['Grønt arbeid Nordvik, okologiskitall.no']
            m['dc:language'], m['dc:description'], m['pdf:Keywords'] = ['nb'], ki, ord_
        d = p.docinfo
        d['/Title'], d['/Author'], d['/Subject'], d['/Keywords'] = TITTEL, 'okologiskitall.no', ki, ord_
        p.Root.Lang = pikepdf.String('nb')
        p.Root.ViewerPreferences = pikepdf.Dictionary(DisplayDocTitle=True)
        p.save(ut, linearize=True, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)


def main():
    ap = argparse.ArgumentParser(description='Lager rapporten som PDF.')
    valg = ap.add_mutually_exclusive_group(required=True)
    valg.add_argument('--ut', help='mappe for en prøveutgave')
    valg.add_argument('--publiser', action='store_true', help='skriv over PDF-en på nettstedet')
    a = ap.parse_args()
    ut = NETTSIDE if a.publiser else os.path.join(os.path.abspath(a.ut), NAVN)
    os.makedirs(os.path.dirname(ut), exist_ok=True)
    with tempfile.TemporaryDirectory() as mappe:
        html_ut, pdf_ut = os.path.join(mappe, 'rapport.html'), os.path.join(mappe, 'rapport.pdf')
        bygg(html_ut)
        if subprocess.run(['node', os.path.join(HER, 'pdf.js'), html_ut, pdf_ut]).returncode:
            sys.exit('PDF-en ble ikke laget. Se meldingen over.')
        opplysninger(pdf_ut, ut)
    print('Laget:', ut)


if __name__ == '__main__':
    main()
