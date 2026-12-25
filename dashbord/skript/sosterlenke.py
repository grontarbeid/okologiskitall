"""Lenken til søsternettstedet spisøkologisk.no, i en smal stripe øverst på alle sidene på okologiskitall.no.

Skriptene som lager hver side, kaller sett_inn() etter at datoen «Siden ble sist oppdatert» er satt
(se sist_oppdatert.py). Lenken teller derfor ikke som en endring av innholdet på siden.
Utseendet står i nettside/tema.css (.oko-soster). Lenken tilbake ligger øverst på spisøkologisk.no
(components/SisterBar.js i repoet grontarbeid/spisokologisk).
"""
# spisøkologisk.no skrevet slik adressen heter teknisk (punycode), så den virker overalt.
ADRESSE = 'https://www.xn--spiskologisk-yjb.no/'
START = '<main id="dash-root"'

HTML = f"""<aside class="oko-soster" aria-label="Søsternettsted">
<a href="{ADRESSE}">
<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="#1B3A2C" d="M12 2C8.14 2 5 5.14 5 9c0 5.25 6.19 12.11 6.46 12.4a.75.75 0 0 0 1.08 0C12.81 21.11 19 14.25 19 9c0-3.86-3.14-7-7-7z"/><circle cx="12" cy="9" r="3.4" fill="#EAEFE6"/><circle cx="12" cy="9" r="1.35" fill="#C4472F"/></svg>
<span>Finn økologisk mat<span class="oko-soster-mer"> nær deg</span> på <strong>spisøkologisk.no</strong></span>
<span class="oko-soster-pil" aria-hidden="true">→</span>
</a>
</aside>
"""


def sett_inn(html):
    if html.count(START) != 1:
        raise SystemExit('Fant ikke starten på siden – lenken til spisøkologisk.no ble ikke satt inn.')
    return html.replace(START, HTML + START)
