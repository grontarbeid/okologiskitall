"""Lager nettstedskartet (sitemap.xml) og robots.txt i dashbord/nettside/, for Google og andre søkemotorer.

Datoen for hver side er den samme som står nederst på siden («Siden ble sist oppdatert …»), og hentes
fra data/sist_oppdatert.json (se sist_oppdatert.py). Skriptet må derfor kjøres etter at sidene er laget;
lag_nettside.py kjører det til slutt. Søkesiden og videresendingen /2032/ er ikke med, siden de ikke har
eget innhold.

Kjør:  python3 dashbord/skript/lag_nettstedskart.py
"""
import json, os

HER = os.path.dirname(os.path.abspath(__file__))
UT = os.path.abspath(os.path.join(HER, '..', 'nettside'))
DATOER = os.path.abspath(os.path.join(HER, '..', '..', 'data', 'sist_oppdatert.json'))
NETTSTED = 'https://okologiskitall.no'

# Adresse på nettstedet, og navnet siden har i sist_oppdatert.json
SIDER = [
    ('/', 'statistikk'),
    ('/publikasjoner/', 'publikasjoner'),
    ('/publikasjoner/nettverk/', 'nettverk'),
    ('/nyheter/', 'nyheter'),
]

datoer = {}
if os.path.exists(DATOER):
    with open(DATOER, encoding='utf-8') as f:
        datoer = json.load(f)

linjer = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for adresse, navn in SIDER:
    dato = datoer.get(navn, {}).get('dato')
    endret = f'<lastmod>{dato}</lastmod>' if dato else ''
    linjer.append(f'  <url><loc>{NETTSTED}{adresse}</loc>{endret}</url>')
linjer.append('</urlset>')

with open(os.path.join(UT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(linjer) + '\n')
with open(os.path.join(UT, 'robots.txt'), 'w', encoding='utf-8') as f:
    f.write(f'User-agent: *\nAllow: /\n\nSitemap: {NETTSTED}/sitemap.xml\n')
print('Nettstedskart og robots.txt er laget i', UT)
