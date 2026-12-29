# Figurene i rapporten, tegnet som SVG. Alle tall står også som tekst i figuren.
import html

INK, INK2, GRID, LYS = "#191919", "#5c5c5c", "#e2e2e2", "#f1f1f1"
BLUE, NORGE, GREY = "#257de0", "#f47230", "#b5b5b5"
C, O, M, B = "#1f6fd1", "#a3348c", "#00a884", "#2f2f2f"          # merker i figurer
CM, OM, MM = "#1b64be", "#8a2a76", "#0b6e4f"                       # mørkere, for hvit tekst
RAMP = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]


def e(s): return html.escape(str(s))


def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{e(label)}" '
            f'xmlns="http://www.w3.org/2000/svg" style="font-family:Inter,sans-serif">{body}</svg>')


def t(x, y, s, size=11.5, fill=INK, anchor="start", weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{e(s)}</text>'


def hbar(x, y, w, h, fill):
    r = min(4, h / 2, w / 2)
    return f'<path d="M{x:.1f},{y} H{x+w-r:.1f} Q{x+w:.1f},{y} {x+w:.1f},{y+r} V{y+h-r} Q{x+w:.1f},{y+h} {x+w-r:.1f},{y+h} H{x:.1f} Z" fill="{fill}"/>'


def person(x, y, s, fill, op=1):
    return (f'<g fill="{fill}" fill-opacity="{op}"><circle cx="{x+s*.5:.2f}" cy="{y+s*.2:.2f}" r="{s*.17:.2f}"/>'
            f'<path d="M{x+s*.2:.2f},{y+s*.95:.2f} V{y+s*.62:.2f} Q{x+s*.2:.2f},{y+s*.42:.2f} {x+s*.4:.2f},{y+s*.42:.2f} '
            f'H{x+s*.6:.2f} Q{x+s*.8:.2f},{y+s*.42:.2f} {x+s*.8:.2f},{y+s*.62:.2f} V{y+s*.95:.2f} Z"/></g>')


def folk(antall, farge, svak="#ffffff", op=.2, s=22):
    b = ""
    for i in range(100):
        r, k = divmod(i, 10)
        b += person(k * s, r * s * 1.12, s, farge if i < antall else svak, 1 if i < antall else op)
    return f'<svg viewBox="0 0 {10*s} {10*s*1.12:.0f}" width="100%" role="img" aria-label="{antall} av 100 personer" xmlns="http://www.w3.org/2000/svg">{b}</svg>'


def comb():
    W, H = 640, 318
    pil = (f'<defs><marker id="pil" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           f'<path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker></defs>')

    def boks(x, y, w, f, bok, tit, l):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="82" rx="10" fill="{f}"/>' + t(x + 16, y + 54, bok, 40, "#fff", "start", 800)
                + t(x + 62, y + 25, tit, 15, "#fff", "start", 700) + "".join(t(x + 62, y + 46 + i * 17, s, 11.5, "#fff") for i, s in enumerate(l)))
    b = pil
    b += boks(0, 4, 392, CM, "C", "Kapasitet: kan jeg?", ["Kunnskap om merket, og å huske det i farten", "Ferdigheter til å bruke varene på kjøkkenet"])
    b += boks(0, 118, 392, MM, "M", "Motivasjon: vil jeg?", ["Overveid: motiver, tillit, andre merker som frister", "Automatisk: vaner og impulser"])
    b += boks(0, 232, 392, OM, "O", "Mulighet: får jeg det til?", ["I butikken: pris, utvalg og synlighet", "Rundt oss: skoler, kantiner, normer og medier"])
    b += boks(472, 118, 168, B, "B", "Atferd", ["Hva vi kjøper,", "og hvor ofte"])
    s = f'fill="none" stroke="{INK2}" stroke-width="1.7" marker-end="url(#pil)"'
    d = s + ' marker-start="url(#pil)"'
    b += f'<path d="M396,45 C446,45 452,118 468,136" {d}/><path d="M396,159 L468,159" {d}/><path d="M396,273 C446,273 452,200 468,182" {d}/>'
    b += f'<path d="M196,88 V115" {s}/><path d="M196,230 V203" {s}/>'
    return svg(W, H, b, "COM-B-modellen: kapasitet, mulighet og motivasjon gir atferd")


def per_innbygger():
    d = [("Norge", 85), ("Belgia", 84), ("Danmark", 365), ("Estland", 72), ("Finland", 73), ("Frankrike", 176), ("Irland", 47), ("Italia", 62),
         ("Luxembourg", 259), ("Nederland", 81), ("Polen", 8), ("Romania", 2), ("Spania", 55), ("Sverige", 248), ("Tyskland", 181), ("Østerrike", 274)]
    blaa = {"Danmark", "Sverige", "Frankrike", "Nederland", "Finland"}
    b, luft = "", 7                                   # litt luft mellom Norge og de andre
    for i, (l, v) in enumerate(d):
        y = i * 16.2 + (luft if i else 0); n = l == "Norge"
        b += t(82, y + 12.6, l, 12, INK, "end", 700 if n else 400) + hbar(92, y + 1, v * 1.33, 13.8, NORGE if n else BLUE if l in blaa else GREY)
        tx = 99 + v * 1.33
        if tx - 5 < 92 + 85 * 1.33 < tx + 30: tx = 92 + 85 * 1.33 + 7     # hold tallet unna streken for Norges nivå
        b += t(tx, y + 12.6, f"{v} €", 12, INK, "start", 700 if n else 400)
    x = 92 + 85 * 1.33; bunn = 16 * 16.2 + luft
    b += f'<line x1="{x:.1f}" y1="1" x2="{x:.1f}" y2="{bunn+6:.1f}" stroke="#c9500f" stroke-width="1.6" stroke-dasharray="5 4"/>' + t(x, bunn + 19, "Norges nivå", 11.5, "#a8410d", "middle", 600)
    return svg(640, bunn + 23, b, "Forbruk av økologisk mat per innbygger i 2022, i euro. Stiplet linje viser Norges nivå")


def hindre():
    d = [("Høy pris", 67, O), ("Utvalget i butikken", 25, O), ("Tilgjengelighet", 18, O), ("Glemmer det på handleturen", 18, C), ("Usikker på eller ser ikke fordelene", 18, M),
         ("Holdbarhet på ferskvarer", 14, O), ("Kan ikke nok om det", 11, C), ("Vanskelig å identifisere", 10, O)]
    nv = {O: "O", M: "M", C: "C"}
    b = ""
    for i, (n, v, f) in enumerate(d):
        y = i * 34
        b += t(222, y + 20, n, 13, INK, "end") + hbar(232, y, v * 5.25, 28, f)
        b += t(241, y + 20.5, nv[f], 14.5, "#fff", "start", 800) + t(240 + v * 5.25, y + 20.5, f"{v} %", 15, INK, "start", 700)
    y = 289
    for x, f, n in ((232, O, "O: mulighet"), (342, C, "C: kapasitet"), (456, M, "M: motivasjon")):
        b += f'<rect x="{x}" y="{y-11}" width="13" height="13" rx="3" fill="{f}"/>' + t(x + 19, y, n, 12.3)
    return svg(640, 293, b, "Hva som hindrer nordmenn i å kjøpe økologisk, farget etter COM-B")


def kjennskap():
    d = [("Norge: forbinder Ø-merket med økologisk", 91, NORGE), ("Norge: husker å ha sett merket", 67, NORGE), ("Norge: tillit, blant dem som kjenner merket", 61, NORGE),
         ("Danmark: kjenner Ø-merket", 98, BLUE), ("Danmark: stor tillit til merket", 81, BLUE), ("EU: kjenner EUs økologilogo", 61, "#8c8c8c")]
    b = "".join(t(272, i * 25 + 15, n, 12, INK, "end") + hbar(282, i * 25 + 1, v * 3.05, 18, f) + t(289 + v * 3.05, i * 25 + 15, f"{v} %", 12.5, INK, "start", 700) for i, (n, v, f) in enumerate(d))
    return svg(640, 148, b, "Kjennskap og tillit til økologimerker")


def forbinder():
    d = [("Uten syntetiske sprøytemidler", 76, 0), ("Miljøvennlig", 45, 0), ("Høyere krav til dyrevelferd", 36, 0), ("Bedre jordhelse", 32, 0), ("Dyr får være ute", 31, 0),
         ("Lokalprodusert mat", 18, 1), ("Miljøvennlig emballasje", 14, 1)]
    b = ""
    for i, (n, v, feil) in enumerate(d):
        y = i * 25
        b += t(166, y + 14, n, 11.6, INK, "end") + hbar(174, y, v * 1.55, 18, "#8c8c8c" if feil else NORGE) + t(180 + v * 1.55, y + 14, f"{v} %", 12.5, INK, "start", 700)
    b += t(246, 5 * 25 + 14, "ikke et krav", 11.5, INK2) + t(240, 6 * 25 + 14, "ikke et krav", 11.5, INK2)
    return svg(330, 172, b, "Hva nordmenn forbinder med økologisk mat")


def frankrike():
    sy = lambda v: 24 + (66 - v) * 5.2
    b = ""
    for l, a, z, f, da, dz in (("helse", 64, 45, C, -11, -3), ("miljø", 60, 43, "#8c8c8c", 21, 14)):
        b += f'<line x1="60" y1="{sy(a):.1f}" x2="212" y2="{sy(z):.1f}" stroke="{f}" stroke-width="3"/>'
        b += "".join(f'<circle cx="{x}" cy="{sy(v):.1f}" r="6" fill="{f}" stroke="#fff" stroke-width="2"/>' for x, v in ((60, a), (212, z)))
        b += t(60, sy(a) + da, f"{a} %", 13, INK, "middle", 700) + t(224, sy(z) + dz, f"{z} % {l}", 13, INK, "start", 700)
    return svg(330, 172, b + t(60, 170, "2017", 11.5, INK2, "middle") + t(212, 170, "2020", 11.5, INK2, "middle"), "Franskmenn som mener de har nok informasjon")


def pris():
    X0, X1, Y0, Y1 = 42, 505, 10, 172
    sx = lambda y: X0 + (y - 2010) / 12 * (X1 - X0); sy = lambda v: Y1 - v / 100 * (Y1 - Y0)
    b = f'<rect x="{X0}" y="{sy(20):.1f}" width="{X1-X0}" height="{sy(10)-sy(20):.1f}" fill="#f0dcec"/>'
    for v in (0, 25, 50, 75, 100): b += f'<line x1="{X0}" y1="{sy(v):.1f}" x2="{X1}" y2="{sy(v):.1f}" stroke="{GRID}"/>' + t(X0 - 7, sy(v) + 4, f"{v} %", 11.5, INK2, "end")
    for y in range(2010, 2023, 2): b += t(sx(y), Y1 + 18, y, 11.5, INK2, "middle")
    se = [(2014, 34), (2015, 30), (2016, 27), (2017, 25), (2018, 21), (2019, 18), (2022, 15)]
    # lest av fra figur 11 hos Cour des comptes, s. 55; 2017 og 2019 er oppgitt i teksten
    fr = [(2010, 71.5), (2011, 77), (2012, 71), (2013, 69), (2014, 76.5), (2015, 83), (2016, 84.5), (2017, 88), (2018, 75), (2019, 69)]
    for d, f in ((se, BLUE), (fr, RAMP[4])):
        b += f'<polyline points="{" ".join(f"{sx(a):.1f},{sy(v):.1f}" for a, v in d)}" fill="none" stroke="{f}" stroke-width="3" stroke-linejoin="round"/>'
        b += "".join(f'<circle cx="{sx(a):.1f}" cy="{sy(v):.1f}" r="4.6" fill="{f}" stroke="#fff" stroke-width="1.8"/>' for a, v in d)
    b += t(sx(2014) + 2, sy(34) - 11, "34 %", 13, INK, "middle", 700) + t(X1 + 12, sy(15) - 1, "15 % Sverige", 13, INK, "start", 700) + t(X1 + 12, sy(15) + 14, "tolv varer", 11.5, INK2)
    b += t(sx(2017), sy(88) - 10, "88 %", 13, INK, "middle", 700) + t(sx(2019) + 12, sy(69) + 1, "69 % Frankrike", 13, INK, "start", 700) + t(sx(2019) + 12, sy(69) + 16, "kurv med frukt og grønt", 11.5, INK2)
    b += t(X0 + 8, sy(12.4), "Snittet i Nederland godtar 10–20 %", 11.5, OM, "start", 600)
    return svg(640, 194, b, "Merpris for økologisk i Sverige og Frankrike, og betalingsvilje i Nederland")


def hylle():
    # Egen utregning: sum økologiske varer / sum varer i Bord Bias tabeller, s. 11, 13, 14, 15 og 17
    d = [("Oda", "Norge", 1 / 14), ("Bilka", "Danmark", 1603 / 8917), ("Coop", "Danmark", 1615 / 4803), ("Coop", "Sverige", 706 / 6234), ("ICA Maxi", "Sverige", 883 / 9665), ("Willys", "Sverige", 565 / 7058)]
    b, H = "", [21, 16, 23, 18, 20, 15, 22]
    for i, (n, land, a) in enumerate(d):
        y = i * 47; ant = round(a * 100)
        b += t(0, y + 14, n, 13.5, INK, "start", 700) + t(0, y + 29, land, 11.5, INK if land == "Norge" else INK2, "start", 700 if land == "Norge" else 400)
        for k in range(100):
            h = H[(k * 5) % 7]
            b += f'<rect x="{76+k*4.95:.2f}" y="{y+27-h}" width="4" height="{h}" rx=".9" fill="{(NORGE if land == "Norge" else BLUE) if k < ant else "#d9d9d9"}"/>'
        b += f'<rect x="74" y="{y+27.5}" width="498" height="3" fill="#7b6a55"/>' + t(584, y + 26, f"{ant} %", 21, INK, "start", 800)
    return svg(640, len(d) * 47 - 14, b, "Økologisk andel av varene i seks kjeder: " + ", ".join(f"{n} {l} {a*100:.0f} %" for n, l, a in d))


def buskerud():
    d = [("4. kv.", "2023", 26), ("1. kv.", "2024", 19), ("2. kv.", "2024", 17), ("3. kv.", "2024", 17), ("1. kv.", "2025", 15)]
    b = f'<line x1="0" y1="118" x2="330" y2="118" stroke="{GREY}"/>'
    for i, (k, a, v) in enumerate(d):
        x = 8 + i * 66; h = v * 3.7
        b += f'<path d="M{x},118 V{118-h+5:.1f} Q{x},{118-h:.1f} {x+5},{118-h:.1f} H{x+45} Q{x+50},{118-h:.1f} {x+50},{118-h+5:.1f} V118 Z" fill="{NORGE if i else "#8c8c8c"}"/>'
        b += t(x + 25, 118 - h - 7, f"{v} %", 14, INK, "middle", 700) + t(x + 25, 134, k, 11.5, INK2, "middle") + t(x + 25, 148, a, 11.5, INK2, "middle")
    return svg(330, 152, b, "Økologisk andel av offentlige matinnkjøp i Buskerud")


def motiver():
    d = [("Færre sprøytemidler", 55, "55 %", 48, "nesten halvparten"), ("Bedre for miljøet", 34, "34 %", 32, "litt under 1 av 3"), ("Bedre dyrevelferd", 30, "30 %", 26, "26 %"), ("Sunnere", 27, "27 %", 32, "litt under 1 av 3")]
    b = ""
    for i, (n, dk, dt, no, nt) in enumerate(d):
        y = i * 55
        b += t(144, y + 28, n, 13, INK, "end", 600) + hbar(156, y + 2, no * 6.7, 19, NORGE) + t(163 + no * 6.7, y + 16.5, nt, 13, INK, "start", 700)
        b += hbar(156, y + 23, dk * 6.7, 19, BLUE) + t(163 + dk * 6.7, y + 37.5, dt, 13, INK, "start", 700)
    y = 233
    for x, f, n in ((156, NORGE, "Norge, 2025"), (268, BLUE, "Danmark, 2022")): b += f'<rect x="{x}" y="{y-11}" width="13" height="13" rx="3" fill="{f}"/>' + t(x + 19, y, n, 12)
    return svg(640, 237, b, "Grunner til å kjøpe økologisk i Norge og Danmark")


def trapp():
    d = [["Melk", "Bananer", "Egg", "Poteter", "Havregryn"], ["Pasta", "Kjøtt", "Mel", "Smør", "Juice"], ["Ris", "Kjøttpålegg", "Rugbrød", "Ost", "Loff"], ["Sjokolade", "Is", "Kaffe", "Te", "Kakao"], ["Kjeks", "Brus", "Vin", "Øl", "Cornflakes"]]
    f = ["#a5dccd", "#5cc3a8", "#0a8f6d", "#0b6e4f", "#07503a"]; b = ""
    for i, l in enumerate(d):
        x = i * 128; h = 114 + i * 32; y = 246 - h; tf = INK if i < 2 else "#fff"
        b += f'<rect x="{x}" y="{y}" width="126" height="{h}" rx="5" fill="{f[i]}"/>' + t(x + 103, y + 35, i + 1, 30, tf, "middle", 800)
        b += "".join(t(x + 12, y + 24 + k * 18.5, s, 13.3, tf, "start", 700 if k == 0 else 400) for k, s in enumerate(l))
    return svg(640, 246, b, "Økologitrappen i fem trinn")


def konsentrasjon():
    d = [("Over 20 %", 13, 52), ("10–20 %", 14, 21), ("2,5–10 %", 35, 21), ("Under 2,5 %", 35, 5), ("Ingenting", 3, 0)]
    f = ["#07503a", "#0b6e4f", "#0a9c78", "#a5dccd", "#d5d5d5"]; b = ""
    for r, (l, k) in enumerate((("Husstander", 1), ("Økoforbruk", 2))):
        y, x = r * 47, 84; tot = sum(g[k] for g in d); b += t(76, y + 24, l, 12.5, INK, "end", 600)
        for g, c in zip(d, f):
            if not g[k]: continue
            w = 556 * g[k] / tot - 2
            b += f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="38" rx="4" fill="{c}"/>' + t(x + w / 2, y + 24, f"{g[k]} %" if g[k] > 5 else g[k], 13.5, "#fff" if c in f[:3] else INK, "middle", 700); x += w + 2
    b += t(88, 116, "Økologisk del", 11, INK2, "end") + t(88, 130, "av matbudsjett:", 11, INK2, "end")
    for i, (g, c) in enumerate(zip(d, f)): b += f'<rect x="{100+i*105}" y="112" width="12" height="12" rx="3" fill="{c}"/>' + t(118 + i * 105, 122.5, g[0], 11.8)
    return svg(640, 134, f'<g transform="translate(0,0)">{b}</g>', "Danske husstander og deres andel av økoforbruket, 2014")


def ikon(navn, x, y, sk=1, farge="#fff", sw=2.3):
    p = {
        "merke": '<circle cx="0" cy="-4" r="9"/><path d="M-5,4 L-8,15 L0,10.5 L8,15 L5,4"/>',
        "liste": '<rect x="-10" y="-14" width="20" height="28" rx="3"/><path d="M-5,-6 H5 M-5,0 H5 M-5,6 H1"/>',
        "hylle": '<path d="M-15,-1 H15 M-15,14 H15"/><rect x="-11" y="-11" width="7" height="10"/><rect x="0" y="-14" width="7" height="13"/><rect x="-8" y="4" width="8" height="10"/><rect x="5" y="3" width="6" height="11"/>',
        "lapp": '<path d="M-15,0 L-6,-10 H12 Q14,-10 14,-8 V8 Q14,10 12,10 H-6 Z"/><circle cx="-6.5" cy="0" r="1.8"/><path d="M0,-3.5 H8 M0,3.5 H8"/>',
        "valg": '<path d="M0,15 V4 C0,-5 -10,-3 -10,-12 M0,4 C0,-5 10,-3 10,-12 M-14.5,-7.5 L-10,-13 L-5.5,-7.5 M5.5,-7.5 L10,-13 L14.5,-7.5"/>',
        "kurv": '<path d="M-15,-3 H15 L11,13 H-11 Z M-8,-3 L-2,-14 M8,-3 L2,-14 M-4.5,2 V8 M0,2 V8 M4.5,2 V8"/>',
        "eple": '<path d="M0,-6 C-5,-11 -14,-8 -14,2 C-14,10 -7,16 -3,14.5 Q0,13.5 3,14.5 C7,16 14,10 14,2 C14,-8 5,-11 0,-6 Z M0,-6 C0,-11 2,-14 6,-15"/>',
        "egg": '<path d="M0,-15 C7,-15 12,-3 12,4 C12,11 7,15 0,15 C-7,15 -12,11 -12,4 C-12,-3 -7,-15 0,-15 Z"/>',
        "boble": '<path d="M-13,-12 H13 Q15,-12 15,-10 V5 Q15,7 13,7 H-1 L-8,14 V7 H-13 Q-15,7 -15,5 V-10 Q-15,-12 -13,-12 Z M-8,-5 H8 M-8,1 H3"/>',
        "lupe": '<circle cx="-3" cy="-3" r="9.5"/><path d="M4,4 L13,13"/>',
        "bok": '<path d="M0,-9 C-4,-13 -10,-13 -15,-12 V10 C-10,9 -4,9 0,13 C4,9 10,9 15,10 V-12 C10,-13 4,-13 0,-9 Z M0,-9 V13"/>',
        "blyant": '<path d="M-13,13 L-11,4 L6,-13 L13,-6 L-4,11 Z M2,-9 L9,-2"/>',
        "kontroll": '<path d="M-11,-14 H11 V14 H-11 Z M-6,0 L-2,5 L6,-5"/>',
        "ut": '<path d="M0,7 V-14 M-7.5,-6.5 L0,-14 L7.5,-6.5 M-14,3 V13 H14 V3"/>',
        "kopp": '<path d="M-13,-5 H8 V5 Q8,13 0,13 H-5 Q-13,13 -13,5 Z M8,-2 H11 Q15,-2 15,2 Q15,6 11,6 H8 M-7,-10 Q-9,-12 -7,-15 M1,-10 Q-1,-12 1,-15"/>',
    }[navn]
    return f'<g transform="translate({x},{y}) scale({sk})" fill="none" stroke="{farge}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{p}</g>'


def handletur():
    d = [("C", CM, "merke", "Merket", ["Vet jeg hva", "det betyr?"], "11 %", ["kan ikke nok"]),
         ("C", CM, "liste", "Handlelista", ["Husker jeg", "å se etter det?"], "18 %", ["glemmer det"]),
         ("O", OM, "hylle", "Hylla", ["Finner jeg", "det jeg vil ha?"], "25 %", ["hindres av", "utvalget"]),
         ("O", OM, "lapp", "Prislappen", ["Har jeg råd", "til det?"], "67 %", ["hindres av pris"]),
         ("M", MM, "valg", "Valget", ["Er det bedre", "enn det andre?"], "18 %", ["usikre på fordelene"]),
         ("B", B, "kurv", "Kurven", ["Ble det", "økologisk?"], "14 %", ["kjøper det ofte", "eller alltid"])]
    b = f'<path d="M53,36 H586" stroke="#bdbdbd" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>'
    for i, (l, f, ik, n, q, tall, u) in enumerate(d):
        x = 53.3 + i * 106.7
        b += f'<circle cx="{x}" cy="36" r="33" fill="{f}"/>' + ikon(ik, x, 36, 1.18)
        b += f'<circle cx="{x+26}" cy="11" r="11" fill="#fff" stroke="{f}" stroke-width="2"/>' + t(x + 26, 15.4, l, 12.5, f, "middle", 800)
        b += t(x, 91, n, 13, INK, "middle", 700) + "".join(t(x, 107 + k * 14, s, 11.3, INK2, "middle") for k, s in enumerate(q))
        b += t(x, 149, tall, 22, INK, "middle", 800) + "".join(t(x, 165 + k * 13, s, 11, INK, "middle") for k, s in enumerate(u))
    return svg(640, 184, f'<g transform="translate(0,4)">{b}</g>', "En handletur i seks stopp, merket med COM-B")


def mini(d, maks, lw=76, w=270, rad=22):
    b = ""
    for i, (n, v, s, f) in enumerate(d):
        y = i * rad
        b += t(lw - 8, y + 13, n, 12, INK, "end", 700 if f == NORGE else 400) + hbar(lw, y + 1, max(2, v / maks * (w - lw - 62)), 15, f)
        b += t(lw + 7 + max(2, v / maks * (w - lw - 62)), y + 13.4, s, 12.5, INK, "start", 700)
    return svg(w, len(d) * rad - 3, b, "; ".join(f"{n}: {s}" for n, v, s, f in d))


def u_nivaa(): return mini([("Norge", 85, "85 €", NORGE), ("Danmark", 365, "365 €", BLUE), ("Finland", 73, "73 €", BLUE), ("Frankrike", 176, "176 €", BLUE), ("Sverige", 248, "248 €", BLUE)], 365)
def u_butikk(): return mini([("Oda, Norge", 7.1, "7 %", NORGE), ("Bilka, Danmark", 18, "18 %", BLUE), ("Coop, Danmark", 33.6, "34 %", BLUE), ("ICA Maxi, Sverige", 9.1, "9 %", BLUE)], 33.6, 118)
def u_kjokken(): return mini([("Norge", 1, "ca. 1 %", NORGE), ("Danmark", 32, "32 %", BLUE), ("Finland", 12, "12 %", BLUE), ("Frankrike", 13, "13 %", BLUE), ("Sverige", 34, "34 %", BLUE)], 34)
def u_tillit(): return mini([("Norge", 61, "61 %", NORGE), ("Danmark", 81, "81 %", BLUE)], 81)


def pil(retning, farge, s=34):
    v = {"opp": -45, "flat": 0, "ned": 45}[retning]
    return (f'<svg viewBox="-17 -17 34 34" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><circle r="17" fill="{farge}"/>'
            f'<path transform="rotate({v})" d="M-8,0 H8 M2,-6.5 L8.5,0 L2,6.5" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def folkemengde():
    d = [("Øko-entusiast", 14, RAMP[4], ["Kjøper det ofte", "eller alltid"]), ("Prisbevisst øko-interessert", 25, RAMP[3], ["Halvparten kjøper", "det av og til"]),
         ("Miljøbevisst", 22, RAMP[2], ["70 % kjøper", "det av og til"]), ("Likegyldig pragmatiker", 30, "#b3b3b3", ["Ikke beskrevet", "nærmere"]), ("Øko-skeptiker", 10, "#8a8a8a", ["Ikke beskrevet", "nærmere"])]
    b, s, kol = "", 20, 5
    for i, (n, v, f, u) in enumerate(d):
        x0 = i * 129.5
        for k in range(v):
            r, c = divmod(k, kol)
            b += person(x0 + c * s, 128 - (r + 1) * 21, s, f)
        b += f'<line x1="{x0}" y1="131" x2="{x0+kol*s}" y2="131" stroke="{GREY}" stroke-width="1.5"/>'
        b += t(x0, 157, f"{v} %", 22, INK, "start", 800)
        w = n.split(" ", 1)
        linjer = [n] if len(n) < 17 else w
        b += "".join(t(x0, 175 + k * 14.5, l, 12.2, INK, "start", 700) for k, l in enumerate(linjer))
        y = 175 + len(linjer) * 14.5 + 2
        b += "".join(t(x0, y + k * 14, l, 11.3, INK2) for k, l in enumerate(u))
    return svg(640, 226, b, "Fem grupper norske forbrukere, tegnet som 101 personer")


def hundrelapper():
    d = [("Norge", 2.2, "2,20 kr", NORGE), ("Danmark", 12, "ca. 12 kr", BLUE), ("Finland", 1.8, "1,80 kr", BLUE), ("Frankrike", 6.6, "6,60 kr", BLUE), ("Nederland", 4, "ca. 4 kr", BLUE), ("Sverige", 3.75, "3,50–4 kr", BLUE)]
    b = ""
    for i, (n, v, s, f) in enumerate(d):
        x = i * 108
        b += f'<clipPath id="hl{i}"><rect x="{x}" y="0" width="100" height="50" rx="5"/></clipPath><g clip-path="url(#hl{i})"><rect x="{x}" y="0" width="100" height="50" fill="#e9e6dc"/>'
        b += f'</g><rect x="{x+.5}" y=".5" width="99" height="49" rx="5" fill="none" stroke="#b9b39f"/><g clip-path="url(#hl{i})"><rect x="{x}" y="0" width="{v}" height="50" fill="{f}"/></g>'
        b += f'<circle cx="{x+56}" cy="25" r="14" fill="none" stroke="#c9c3b0" stroke-width="1.5"/>' + t(x + 56, 29.5, "100", 12.5, "#8d8770", "middle", 700)
        b += t(x, 70, s, 15, INK, "start", 800) + t(x, 86, n, 12, INK, "start", 700 if f == NORGE else 400)
    return svg(640, 90, b, "Så mye av hver hundrelapp brukt på mat går til økologisk")


def prislapper():
    d = [("Norge", "? kr", "ferske tall mangler", "#c9500f", 1), ("Danmark", "110–115 kr", "anslag, 2022", BLUE, 0), ("Frankrike", "169 kr", "frukt og grønt, 2019", BLUE, 0), ("Nederland", "110–120 kr", "det snittet vil betale", OM, 1), ("Sverige", "115 kr", "tolv varer, 2022", BLUE, 0)]
    b = ""
    for i, (n, p, u, f, st) in enumerate(d):
        x = i * 129.5; tf = f if st else "#fff"
        b += f'<path d="M{x+1},33 L{x+20},8 H{x+115} Q{x+121},8 {x+121},14 V52 Q{x+121},58 {x+115},58 H{x+20} Z" fill="{"#fff" if st else f}" stroke="{f}" stroke-width="1.8" {"stroke-dasharray=\"5 4\"" if st else ""}/>'
        b += f'<circle cx="{x+17}" cy="33" r="4" fill="{f if st else "#fff"}"/>' + t(x + 28, 40, p, 15.5 if len(p) > 7 else 20, tf, "start", 800)
        b += t(x + 4, 77, n, 12.3, INK, "start", 700) + t(x + 4, 92, u, 11, INK2)
    return svg(640, 96, b, "Hva en økologisk vare koster når den vanlige koster 100 kroner")


def tallerkener():
    import math
    d = [("Norge", 1, None, "anslag, 2025", ["Ikke noe", "nasjonalt mål"]), ("Danmark", 32, 60, "2021", ["Målet på 60 %", "falt bort i 2020"]), ("Finland", 12, 20, "2018", ["Mål for 2020:", "20 %"]), ("Frankrike", 13, 20, "2023", ["Lovkrav:", "20 %"]),
         ("Nederland", 4, 25, "staten, 2024", ["Norm i nye", "avtaler: 25 %"]), ("Sverige", 34, 60, "2023", ["Målet på 60 %", "er fjernet"]), ("Østerrike", 1, 55, "anslag, 2025", ["Mål for 2030:", "55 %"])]
    b = ""
    for i, (n, a, m, aar, u) in enumerate(d):
        x, y = 45.7 + i * 91.4, 44; f = NORGE if n == "Norge" else BLUE
        pt = lambda r, p: (x + r * math.sin(2 * math.pi * p / 100), y - r * math.cos(2 * math.pi * p / 100))
        b += f'<circle cx="{x}" cy="{y}" r="36" fill="#f7f7f5" stroke="#cfcfca" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="27" fill="#fff" stroke="#e2e2dd" stroke-width="1.2"/>'
        X, Y = pt(27, a)
        b += f'<path d="M{x},{y} L{x},{y-27} A27,27 0 {1 if a > 50 else 0} 1 {X:.2f},{Y:.2f} Z" fill="{f}"/>'
        if m:
            (X0, Y0), (X1, Y1) = pt(41, 0), pt(41, m)
            b += f'<path d="M{X0:.2f},{Y0:.2f} A41,41 0 {1 if m > 50 else 0} 1 {X1:.2f},{Y1:.2f}" fill="none" stroke="{OM}" stroke-width="3" stroke-linecap="round"/>'
        b += t(x, 112, f"{'ca. ' if a == 1 else ''}{a} %", 17.5, INK, "middle", 800) + t(x, 128, n, 12.5, INK, "middle", 700) + t(x, 142, aar, 11, INK2, "middle")
        b += "".join(t(x, 158 + k * 13, s, 10.8, INK2, "middle") for k, s in enumerate(u))
    return svg(640, 175, b, "Økologisk andel i offentlige kjøkken, tegnet som tallerkener")


def varemotiv():
    d = [("eple", "Frukt", ["mindre", "sprøytemidler"]), ("egg", "Kjøtt og egg", ["bedre", "dyrevelferd"]), ("kopp", "KRAV-kaffe", ["bedre vilkår for", "dem som dyrker"])]
    b = ""
    for i, (ik, n, u) in enumerate(d):
        x = i * 216
        b += f'<circle cx="{x+28}" cy="30" r="28" fill="{MM}"/>' + ikon(ik, x + 28, 30, 1.05) + t(x + 66, 20, n, 13, INK, "start", 700)
        b += "".join(t(x + 66, 36 + k * 15, s, 12, INK2) for k, s in enumerate(u))
    return svg(640, 60, b, "Motivet varierer fra vare til vare")


def bokhylle():
    """De 20 rapportene som bokrygger: Norge først, så landene alfabetisk, til slutt de som dekker flere land."""
    K, N, E = NORGE, "#1b64be", "#5c5c5c"
    d = [("Norge", K, ["Debio Marked 2026", "Landbruksdirektoratet 2026", "AgriAnalyse 2025", "Landbruksdirektoratet 2016", "Vista Analyse 2012"]), ("Danmark", N, ["ICROFS 2023"]), ("England", N, ["Defra 2026"]),
         ("Finland", N, ["Luke 2021", "Pro Luomu 2017"]), ("Frankrike", N, ["Cour des comptes 2022"]), ("Island", N, ["Matvælaráðuneytið 2024"]), ("Nederland", N, ["Wageningen 2026", "Wageningen 2023"]),
         ("Sverige", N, ["Sweco 2025", "Jordbruksverket 2018"]), ("Norden", E, ["Bord Bia 2022", "Nordisk ministerråd 2020"]), ("EU", E, ["Europakommisjonen 2023", "OrganicTargets4EU 2025", "Revisjonsretten 2024"])]
    assert sum(len(l) for _, _, l in d) == 20
    B, gap, H = 21, 2, 170
    etikett = lambda n: len(n) * 6.3                                   # omtrentlig bredde på landnavnet
    bredder = [max(len(l) * B + (len(l) - 1) * gap, etikett(n)) for n, _, l in d]
    luft = (640 - sum(bredder)) / (len(d) - 1)
    b, x = "", 0
    for (n, f, l), w in zip(d, bredder):
        inn = x + (w - (len(l) * B + (len(l) - 1) * gap)) / 2
        for k, navn in enumerate(l):
            h = max(88 + (len(navn) * 7) % 23, len(navn) * 5.6 + 23); X = inn + k * (B + gap); Y = H - h
            tf = INK if f == NORGE else "#fff"
            b += f'<rect x="{X:.1f}" y="{Y:.1f}" width="{B}" height="{h:.1f}" rx="2.2" fill="{f}"/><path d="M{X+3:.1f},{Y+5:.1f} H{X+B-3:.1f} M{X+3:.1f},{H-5} H{X+B-3:.1f}" stroke="{tf}" stroke-opacity=".5" stroke-width="1.4"/>'
            navn_, aar = navn.rsplit(" ", 1)
            b += f'<text transform="translate({X+B/2+3.7:.1f},{H-10}) rotate(-90)" font-size="9.9" fill="{tf}"><tspan font-weight="700">{e(navn_)}</tspan> <tspan>{aar}</tspan></text>'
        b += t(x + w / 2, H + 19, n, 11.3, INK, "middle", 700)
        x += w + luft
    b += f'<rect x="-2" y="{H}" width="644" height="4" fill="#7b6a55"/>'
    return svg(640, H + 23, b, "De 20 rapportene som bøker i en hylle, ordnet etter land: " + "; ".join(f"{n}: {', '.join(l)}" for n, _, l in d))


def hvemhva():
    """Hvem som har gjort hva med rapporten: grønt er KI, gult er redaktøren."""
    KI, RED = "#1f5c3a", "#ffd166"
    d = [("r", "boble", "Bestille", ["Tema, og COM-B", "som ramme"]),
         ("b", "lupe", "Finne kilder", ["KI de fleste,", "redaktøren noen"]),
         ("k", "bok", "Lese", ["Fulltekst på", "åtte språk"]),
         ("k", "blyant", "Vurdere og lage", ["Tekst, figurer", "og forslag"]),
         ("k", "kontroll", "Kontrollere", ["Tall og sidetall", "mot kildene"]),
         ("r", "ut", "Publisere", ["Tilbakemeldinger,", "og ja til utgivelse"])]
    b = '<path d="M53,36 H586" stroke="#bdbdbd" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>'
    for i, (hvem, ik, n, u) in enumerate(d):
        x = 53.3 + i * 106.7
        b += f'<circle cx="{x}" cy="36" r="33" fill="{RED if hvem == "r" else KI}"/>'
        if hvem == "b":
            b += f'<path d="M{x},3 A33,33 0 0 1 {x},69 Z" fill="{RED}"/><circle cx="{x}" cy="36" r="21" fill="#fff"/>'
        b += ikon(ik, x, 36, 1.12 if hvem != "b" else .92, "#fff" if hvem == "k" else INK)
        b += t(x, 91, n, 13, INK, "middle", 700) + "".join(t(x, 107 + k * 14, s, 11.3, INK2, "middle") for k, s in enumerate(u))
    for x, f, n in ((20, KI, "KI (Claude)"), (128, RED, "Redaktøren for okologiskitall.no")):
        b += f'<circle cx="{x+7}" cy="146" r="6.5" fill="{f}"/>' + t(x + 20, 150.3, n, 12)
    return svg(640, 154, b, "Hvem som har gjort hva. Redaktøren: bestille og publisere. KI: lese, vurdere, lage og kontrollere. Begge: finne kilder")
