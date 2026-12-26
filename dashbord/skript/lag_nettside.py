"""Lager nettsideversjonen av dashbordet i dashbord/nettside/.

Sidekoden ligger i dashbord/side/ (index.html, oko.css, oko.js) og er den samme som i
Claude-dashbordet. Dette skriptet pakker innholdet inn i et helt HTML-dokument og kopierer
filene til dashbord/nettside/, sammen med dash-adapter.js, tema.css, d3 og datasettene.
Til slutt lager det publikasjonsbiblioteket i dashbord/nettside/publikasjoner/ (se lag_bibliotek.py),
nyhetssiden i dashbord/nettside/nyheter/ (se lag_nyheter.py) og søket i dashbord/nettside/sok/ (se lag_sok.py).

Kjør:  python3 dashbord/skript/lag_nettside.py
Se resultatet lokalt:  cd dashbord/nettside && python3 -m http.server 8000   → http://localhost:8000
(Siden må vises via en webserver – nettlesere slipper ikke til datafilene fra file://.)
"""
import json, os, re, runpy, shutil, sys

HER = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.abspath(os.path.join(HER, '..'))
SIDE = os.path.join(DASH, 'side')
UT = os.path.join(DASH, 'nettside')

with open(os.path.join(SIDE, 'index.html'), encoding='utf-8') as f:
    innhold = f.read()
innhold = re.sub(r'\s*<link rel="stylesheet" href="oko\.css">\s*', '\n', innhold)
innhold = re.sub(r'\s*<script src="oko\.js"></script>\s*', '\n', innhold)
# I Claude-dashbordet går «Publikasjoner» og «Nyheter» i menyen til nettsiden; på nettsiden er lenkene relative.
innhold = innhold.replace('href="https://okologiskitall.no/publikasjoner/"', 'href="publikasjoner/"')
innhold = innhold.replace('href="https://okologiskitall.no/nyheter/"', 'href="nyheter/"')
# Søkefeltet i menyen finnes bare på nettsiden (søket ligger på okologiskitall.no/sok/, se lag_sok.py).
sys.path.insert(0, HER)
import lag_sok  # noqa: E402
innhold, satt_inn = re.subn(r'(<nav class="oko-hovedmeny".*?</nav>)', lambda m: m.group(1) + '\n    ' + lag_sok.sokefelt_html(''),
                            innhold, count=1, flags=re.S)
if not satt_inn:
    print('ADVARSEL: fant ikke hovedmenyen i dashbord/side/index.html – søkefeltet ble ikke satt inn.')

DOKUMENT = """<!doctype html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Økologisk landbruk i Norge</title>
<meta name="description" content="Statistikk om økologisk landbruk i Norge: areal, gårder, produksjon, fylker, marked og Europa. Tall fra SSB, Debio, Landbruksdirektoratet, Eurostat og FiBL.">
<link rel="icon" href="logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="tema.css">
<link rel="stylesheet" href="oko.css">
</head>
<body>
<main id="dash-root" class="oko-nettside">
{innhold}
<footer class="oko-bunn">
{{SIST_OPPDATERT}}
<p class="oko-ansvarlig">Ansvarlig: Grønt arbeid Nordvik, org.nr. <a class="oko-lenke" href="https://virksomhet.brreg.no/nb/oppslag/enheter/936885403">936&nbsp;885&nbsp;403</a> · Kontakt: <span class="oko-epost" data-a="diebratnorg" data-b="moc.liamg">e-postadressen vises når siden er lastet</span></p>
<p>Tall: Statistisk sentralbyrå, Debio, Landbruksdirektoratet, Eurostat og FiBL. Fylkeskart: Kartverket (CC BY 4.0). Laget med Claude (Anthropic). Datasett og kode: <a class="oko-lenke" href="https://github.com/grontarbeid/okologiskitall">github.com/grontarbeid/okologiskitall</a>.</p>
<p>Besøk telles anonymt med <a class="oko-lenke" href="https://www.goatcounter.com/">GoatCounter</a>, uten informasjonskapsler.</p>
</footer>
</main>
<script src="d3.v7.9.0.min.js"></script>
<script src="dash-adapter.js" data-datasett="datasett/"></script>
<script src="oko.js"></script>
<script>
/* Kontaktadressen settes sammen i nettleseren, så den ikke står i klartekst i HTML-koden
   der programmer som samler inn e-postadresser leter. */
document.querySelectorAll('.oko-epost[data-a][data-b]').forEach(function (el) {
  function snu(s) { return s.split('').reverse().join(''); }
  var adresse = snu(el.getAttribute('data-a')) + String.fromCharCode(64) + snu(el.getAttribute('data-b'));
  var lenke = document.createElement('a');
  lenke.className = 'oko-lenke';
  lenke.href = 'mai' + 'lto:' + adresse;
  lenke.textContent = adresse;
  el.textContent = '';
  el.appendChild(lenke);
});
</script>
<!-- Besøkstelling uten informasjonskapsler: https://okologiskitall.goatcounter.com
     Sidevisninger telles automatisk; fanene telles som hendelser «fane-…» (se setLink i dash-adapter.js). -->
<script data-goatcounter="https://okologiskitall.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def statistikkfiler():
    """Det statistikksiden består av utenom sidekoden: datasettene og skriptene som tegner figurene.
    Brukes til datoen nederst på siden (se sist_oppdatert.py). Tidspunktene i datasett.json holdes utenfor."""
    filer = []
    mappe = os.path.join(UT, 'datasett')
    for navn in sorted(os.listdir(mappe)) if os.path.isdir(mappe) else []:
        sti = os.path.join(mappe, navn)
        if navn == 'datasett.json':
            with open(sti, encoding='utf-8') as f:
                innhold_fil = json.dumps(sist_oppdatert.uten_byggetid(json.load(f)), ensure_ascii=False, sort_keys=True)
        else:
            with open(sti, 'rb') as f:
                innhold_fil = f.read()
        filer.append(('datasett/' + navn, innhold_fil))
    for sti in (os.path.join(SIDE, 'oko.js'), os.path.join(UT, 'dash-adapter.js')):
        if os.path.exists(sti):
            with open(sti, 'rb') as f:
                filer.append((os.path.basename(sti), f.read()))
    return filer


os.makedirs(UT, exist_ok=True)
import sist_oppdatert  # noqa: E402
import sosterlenke  # noqa: E402
dokument = sist_oppdatert.stemple('statistikk', DOKUMENT.replace('{innhold}', innhold.strip()), statistikkfiler())
dokument = sosterlenke.sett_inn(dokument)
with open(os.path.join(UT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(dokument)
for navn in ('oko.css', 'oko.js'):
    shutil.copyfile(os.path.join(SIDE, navn), os.path.join(UT, navn))
mangler = [n for n in ('dash-adapter.js', 'tema.css', 'd3.v7.9.0.min.js', os.path.join('datasett', 'datasett.json'))
           if not os.path.exists(os.path.join(UT, n))]
print('Nettsiden er laget i', UT)
if mangler:
    print('MANGLER:', ', '.join(mangler), '– kjør bygg_datasett.py først / legg d3 i mappen.')

# Publikasjonsbiblioteket (okologiskitall.no/publikasjoner/) lages fra data/publikasjoner.csv.
runpy.run_path(os.path.join(HER, 'lag_bibliotek.py'), run_name='__main__')
# Nettverksanalysen av publikasjonene (okologiskitall.no/publikasjoner/nettverk/) lages fra data/publikasjonsnettverk.json.
runpy.run_path(os.path.join(HER, 'lag_nettverk_side.py'), run_name='__main__')
# Nyhetssiden (okologiskitall.no/nyheter/) lages fra data/nyheter.json.
runpy.run_path(os.path.join(HER, 'lag_nyheter.py'), run_name='__main__')
# Søket (okologiskitall.no/sok/) lages til slutt, fra sidekoden, datasettene, publikasjonene og nyhetene.
runpy.run_path(os.path.join(HER, 'lag_sok.py'), run_name='__main__')
# Nettstedskartet (sitemap.xml) og robots.txt lages helt til slutt, fordi de bruker datoene sidene over har fått.
runpy.run_path(os.path.join(HER, 'lag_nettstedskart.py'), run_name='__main__')
