"""Lenken til søsternettstedet spisøkologisk.no, i en smal stripe øverst på alle sidene på okologiskitall.no.

Skriptene som lager hver side, kaller sett_inn() etter at datoen «Siden ble sist oppdatert» er satt
(se sist_oppdatert.py). Lenken teller derfor ikke som en endring av innholdet på siden.
Utseendet (CSS) står her og legges inn i selve siden, ikke i tema.css: nettlesere kan ha en gammel tema.css
liggende etter en publisering, og da blir banneret feil. Lenken tilbake ligger øverst på spisøkologisk.no
(components/SisterBar.js i repoet grontarbeid/spisokologisk).
"""
# spisøkologisk.no skrevet slik adressen heter teknisk (punycode), så den virker overalt.
ADRESSE = 'https://www.xn--spiskologisk-yjb.no/'
START = '<main id="dash-root"'

CSS = """.oko-soster { background: #1b3a2c; color: #eaefe6; font-family: var(--font-anthropic-sans); font-size: 13.5px; line-height: 1.4; padding-inline: 16px; }
.oko-soster a { display: flex; align-items: center; gap: 9px; max-width: 1240px; margin-inline: auto; padding-block: 15px; color: inherit; text-decoration: none; }
.oko-soster svg { flex: none; box-sizing: border-box; padding: 2px; background: #eaefe6; border-radius: 50%; }
.oko-soster strong { font-weight: var(--cds-font-weight-medium); }
.oko-soster a:hover strong { text-decoration: underline; text-underline-offset: 3px; }
.oko-soster a:focus-visible { outline: 2px solid #eaefe6; outline-offset: -2px; }
@media (prefers-reduced-motion: no-preference) {
  .oko-soster-pil { transition: transform 200ms var(--cds-ease-out); }
  .oko-soster a:hover .oko-soster-pil { transform: translateX(3px); }
}
@media (min-width: 720px) { .oko-soster { padding-inline: clamp(24px, 4vw, 48px); } }
@media (max-width: 600px) { .oko-soster-mer { display: none; } }
@media (max-width: 350px) { .oko-soster { font-size: 12.5px; } .oko-soster a { gap: 7px; } }
@media print { .oko-soster { display: none; } }
"""

HTML = f"""<style>
{CSS}</style>
<aside class="oko-soster" aria-label="Søsternettsted">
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
