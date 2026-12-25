"""Lenken til søsternettstedet spisøkologisk.no, nederst på alle sidene på okologiskitall.no.

Skriptene som lager hver side, kaller sett_inn() etter at datoen «Siden ble sist oppdatert» er satt
(se sist_oppdatert.py). Lenken teller derfor ikke som en endring av innholdet på siden.
Utseendet står i nettside/tema.css (.oko-soster). Lenken tilbake ligger i bunnen på spisøkologisk.no
(components/Footer.js i repoet grontarbeid/spisokologisk).
"""
# spisøkologisk.no skrevet slik adressen heter teknisk (punycode), så den virker overalt.
ADRESSE = 'https://www.xn--spiskologisk-yjb.no/'
BUNN = '<footer class="oko-bunn">'

HTML = f"""<aside class="oko-soster" aria-label="Søsternettsted">
<a href="{ADRESSE}">
<svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true" focusable="false"><path fill="#1B3A2C" d="M12 2C8.14 2 5 5.14 5 9c0 5.25 6.19 12.11 6.46 12.4a.75.75 0 0 0 1.08 0C12.81 21.11 19 14.25 19 9c0-3.86-3.14-7-7-7z"/><circle cx="12" cy="9" r="3.4" fill="#EAEFE6"/><circle cx="12" cy="9" r="1.35" fill="#C4472F"/></svg>
<span class="oko-soster-tekst"><strong>Finn økologisk mat nær deg</strong>
<span>Se hvilke gårder og andre produsenter du kan handle direkte fra.</span></span>
<span class="oko-soster-adresse">spisøkologisk.no <span class="oko-soster-pil" aria-hidden="true">→</span></span>
</a>
</aside>
"""


def sett_inn(html):
    if html.count(BUNN) != 1:
        raise SystemExit('Fant ikke bunnteksten – lenken til spisøkologisk.no ble ikke satt inn.')
    return html.replace(BUNN, HTML + BUNN)
