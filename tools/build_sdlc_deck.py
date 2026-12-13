"""SDLC-Skizze als eigene Präsentation, im Aussehen der Threat-Model-Präsentation.

Nimmt die Threat-Model-Präsentation nur als Vorlage (Master, Layouts, Farben, Schriften), löscht ihre Folien
und zeichnet alle Folien als bearbeitbare Formen neu. Inhalt: docs/threat-model/sdlc.md; Günters Foliensatz V4.
Acht Folien sind sichtbar; die Phasen im Detail und die Fragen im Fachgespräch liegen ausgeblendet dahinter.
usage: uv run --with python-pptx python tools/build_sdlc_deck.py <vorlage.pptx> <ausgabe.pptx>
"""
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit import (BLUE, BLUE_T, CLASSIC, GATES, GREEN, GREEN_T, GREY_T, HEAD, INK, MUTED, PAPER_T,  # noqa: E402
                     PHASES, RED, RED_T, RULE, SCEN, TNAME, YELLOW, YELLOW_T, Deck, arrow, box, draw_loop,
                     fill_tf, gate_tag, label_box, phase_strip, pill_w, rgb, source, text, tpill, white_bg)

SRC, OUT = sys.argv[1], sys.argv[2]
prs = Presentation(SRC)
deck = Deck(prs)
deck.drop_all()
deck.rename_footer("Threat Model", "SDLC-Skizze")
deck.rename_footer("Lagerraum Box-Check", "Abteil-Check")


def measure_tiles(slide, items, x=0.6, y=2.05, w=6.4, h=1.38, gap=0.12):
    """items: (überschrift, text, [Tn])"""
    for i, (head, body, tids) in enumerate(items):
        ty = y + i * (h + gap)
        box(slide, x, ty, w, h, fill=PAPER_T, radius=0.05)
        pw = sum(pill_w(t) + 0.06 for t in tids) - 0.06 if tids else 0
        text(slide, x + 0.25, ty + 0.16, w - 0.5 - pw - 0.15, 0.4, [head], size=17, font=HEAD, bold=True)
        cx = x + w - 0.25 - pw
        for t in tids:
            cx += tpill(slide, cx, ty + 0.19, t) + 0.06
        text(slide, x + 0.25, ty + 0.58, w - 0.5, h - 0.66, [body], size=13, color=MUTED)


def gate_panel(slide, g, x=7.4, y=2.05, w=5.33, next_phase=""):
    gid, trans, krit, nachweis, konsequenz, wer = g
    gate_tag(slide, x + 0.3, y + 0.2, gid, w=0.6, h=0.4, size=15, outline=False)
    text(slide, x + 0.75, y + 0.02, w - 0.75, 0.4, [f"Gate {trans}"], size=20, font=HEAD, bold=True,
         anchor=MSO_ANCHOR.MIDDLE)
    ky = y + 0.58
    b = box(slide, x, ky, w, 1.42, fill=BLUE_T, radius=0.05)
    fill_tf(b.text_frame, [[("Kriterium", {"bold": True, "color": BLUE, "size": 13})], krit], size=13,
            margins=(0.2, 0.12, 0.2, 0.1), space_after=2)
    ny = ky + 1.52
    b = box(slide, x, ny, w, 0.78, fill=GREY_T, radius=0.08)
    fill_tf(b.text_frame, [[("Nachweis", {"bold": True, "size": 13})], nachweis], size=13,
            margins=(0.2, 0.1, 0.2, 0.08), space_after=2)
    fy, oy, ow = ny + 0.78, ny + 1.1, (w - 0.2) / 2
    lx, rx = x + ow / 2, x + w - ow / 2
    arrow(slide, x + w / 2, fy, x + w / 2, fy + 0.14, head=False)
    arrow(slide, lx, fy + 0.14, rx, fy + 0.14, head=False)
    arrow(slide, lx, fy + 0.14, lx, oy)
    arrow(slide, rx, fy + 0.14, rx, oy)
    b = box(slide, x, oy, ow, 1.1, fill=GREEN_T, radius=0.06)
    fill_tf(b.text_frame, [[("Erfüllt", {"bold": True, "color": GREEN, "size": 13})], next_phase], size=12,
            margins=(0.16, 0.1, 0.12, 0.08), space_after=2)
    b = box(slide, x + ow + 0.2, oy, ow, 1.1, fill=RED_T, radius=0.06)
    fill_tf(b.text_frame, [[("Nicht erfüllt", {"bold": True, "color": RED, "size": 13})], konsequenz], size=12,
            margins=(0.16, 0.1, 0.12, 0.08), space_after=2)
    text(slide, x, oy + 1.18, w, 0.3, [[("Gibt frei: ", {"bold": True}), (wer, {})]], size=12, color=MUTED)


def phase_slide(idx, title, items, gate_idx, next_phase, src, notes):
    s = deck.new_slide("Reserve: " + title, notes)
    phase_strip(s, [idx])
    measure_tiles(s, items)
    gate_panel(s, GATES[gate_idx], next_phase=next_phase)
    source(s, src)
    return s


def square(shape):
    """Gate-Marke als echtes Rechteck (gate_tag liefert ein abgerundetes)."""
    geom = shape._element.spPr.prstGeom
    geom.set("prst", "rect")
    for av in list(geom):
        geom.remove(av)
    return shape


# ---------------------------------------------------------------- 1 Titel
s = deck.new_slide(dark=True, notes=(
    "Die SDLC-Skizze ist die zweite der drei Abgaben bei Günter. Sie bringt keine Punkte, ist aber die Grundlage "
    "für die Fragen im Fachgespräch.\n\nSie gilt für dieselbe fertige App wie das Threat Model. Dort stehen elf "
    "klassische Bedrohungen als Grundschutz (T1 bis T11) und fünf Szenarien, die nur bei unserem Produkt so "
    "vorkommen (T12 bis T16).\n\nFolie 2 ist die eine Folie, die Günter verlangt. Danach: warum Plan, die Gates "
    "mit Konsequenz, der Bezug zum Threat Model und T12 als Beispiel. Die Phasen im Detail und die Fragen fürs "
    "Fachgespräch liegen ausgeblendet als Reserve am Ende."))
label_box(s, 0.8, 1.5, 3.9, 0.38, [[("TT01 · Benutzerkonten und Login", {"bold": True})]], YELLOW, radius=0.21,
          size=13, color=INK)
text(s, 0.8, 2.1, 11.5, 1.2, ["SDLC-Skizze"], size=60, color="FFFFFF", font=HEAD, bold=True)
text(s, 0.8, 3.3, 11.5, 0.7, ["Sicherheit von Plan bis Monitor im Abteil-Check"], size=30, color="FFFFFF",
     font=HEAD)
text(s, 0.8, 4.5, 9.0, 0.9, ["Wo die Massnahmen aus dem Threat Model im Prozess landen, und welches Gate prüft, "
                             "dass es sie gibt."], size=18, color=RULE)
text(s, 0.8, 6.6, 9.0, 0.4, ["Advanced Software Engineering · Gruppe D"], size=12, color=RULE)

# ---------------------------------------------------------------- 2 Übersicht (die eine Folie)
s = deck.new_slide("Acht Phasen, sechs Gates, ein Rückweg", notes=(
    "Das ist die eine Folie für die Abgabe, aufgebaut nach Günters Vorgabe auf Folie 224: wenige Massnahmen je "
    "Phase, die zu unserem Produkt passen; die Gates mit ihrer Konsequenz; phasenübergreifende Massnahmen getrennt "
    "von den Phasen; der Bezug zum Threat Model über die T-Nummern.\n\n"
    "Zeigen Sie zuerst die Schleife: oben Plan bis Test, unten Release bis Monitor, die Phasen aus Günters "
    "DevOps-Lebenszyklus (Folie 160). Plan ist dunkel, weil Sicherheit dort beginnt. Auf den Übergängen sitzen die "
    "Gates G1 bis G6, rot steht, was passiert, wenn das Gate nicht besteht. Was jedes Gate prüft, steht auf der "
    "nächsten Folie. Zwischen Operate und Monitor steht kein Gate, beide laufen dauernd; was Monitor findet, geht "
    "über den gestrichelten Pfeil zurück in Plan.\n\n"
    "Das gelbe Band gehört nicht zur Schleife: Security Champion, Schwachstellenmanagement, Training und Threat "
    "Model pflegen tragen alle Phasen. Die Ausnahme-Regel steht unten (Günter, Folie 212). Die Szenarien T12 bis "
    "T16 landen vor allem in Code, Operate und Monitor; die Phasen im Detail liegen als ausgeblendete Reserve "
    "hinter Folie 8."))
draw_loop(s)

# ---------------------------------------------------------------- 3 Rule of Ten
s = deck.new_slide("Warum Sicherheit in Plan beginnt", notes=(
    "Rule of Ten, Günter Folie 156: Jede Phase, in der ein Fehler unentdeckt bleibt, macht ihn etwa zehnmal "
    "teurer. Die Säulen sind logarithmisch, sonst wäre die Plan-Säule nicht zu sehen.\n\n"
    "Unser Beispiel ist T12. In Plan kostet die Massnahme eine Anforderung: Die Adresse ändert sich nur mit "
    "Passwort, und die alte Adresse bekommt eine Mail. Fällt das Fehlen erst im Betrieb auf, sind Konten schon "
    "übernommen: Die Hotline muss klären, wem das Konto gehört, Stornos rückgängig machen, Kundinnen informieren.\n\n"
    "Darum stehen Threat Model und Testfälle in Plan und nicht erst in Test (Shift Left)."))
base, unit, bw, bg = 6.05, 0.88, 1.05, 0.42
bars = [("Plan", "×1", BLUE), ("Code", "×10", "9AA3AD"), ("Test", "×100", "9AA3AD"), ("Betrieb", "×1000", RED)]
for i, (name, val, col) in enumerate(bars):
    x = 0.9 + i * (bw + bg)
    hgt = unit * (i + 1)
    box(s, x, base - hgt, bw, hgt, fill=col, radius=0.03, shape=MSO_SHAPE.RECTANGLE)
    text(s, x - 0.2, base - hgt - 0.45, bw + 0.4, 0.4, [val], size=20, font=HEAD, bold=True, align=PP_ALIGN.CENTER,
         color=col if col != "9AA3AD" else MUTED)
    text(s, x - 0.2, base + 0.08, bw + 0.4, 0.3, [name], size=14, bold=True, align=PP_ALIGN.CENTER)
arrow(s, 0.75, base, 6.85, base, color=RULE, width=1.0, head=False)
text(s, 0.6, 1.4, 6.3, 0.6, ["Kosten, einen Fehler zu beheben, je nachdem wo er auffällt"], size=15, color=MUTED)
text(s, 0.6, 6.5, 6.4, 0.3, ["Höhe logarithmisch. Rule of Ten: etwa Faktor 10 je Phase (Günter, Folie 156)."],
     size=10, color=MUTED)
x0 = 7.6
text(s, x0, 1.4, 5.1, 0.4, [[("Beispiel T12 ", {"font": HEAD, "bold": True, "size": 20}),
                             ("Neue Adresse, dann Übernahme", {"size": 16, "color": MUTED})]], size=16)
b = box(s, x0, 2.05, 5.1, 1.75, fill=BLUE_T, radius=0.05)
fill_tf(b.text_frame, [[("Fällt in Plan auf", {"font": HEAD, "bold": True, "size": 18, "color": BLUE})],
                       "Eine Anforderung: Adresse ändern nur mit Passwort, Mail an die alte Adresse. Dazu ein "
                       "Testfall."], size=14, margins=(0.25, 0.18, 0.25, 0.1), space_after=4)
arrow(s, x0 + 2.55, 3.88, x0 + 2.55, 4.22, color=MUTED)
b = box(s, x0, 4.3, 5.1, 2.05, fill=RED_T, radius=0.05)
fill_tf(b.text_frame, [[("Fällt im Betrieb auf", {"font": HEAD, "bold": True, "size": 18, "color": RED})],
                       "Konten sind übernommen, Julia ist ausgesperrt. Die Hotline muss klären, wem das Konto "
                       "gehört, Stornos rückgängig machen, Kundinnen informieren."],
        size=14, margins=(0.25, 0.18, 0.25, 0.1), space_after=4)

# ---------------------------------------------------------------- 4 Gate-Tabelle
s = deck.new_slide("Ein Gate ohne Konsequenz ist nur eine Empfehlung", notes=(
    "Der Titel ist Günters Satz von Folie 212. Die Tabelle liest sich zeilenweise: Welches Gate, was muss gelten, "
    "womit weisen wir es nach, was passiert sonst, wer gibt frei. Zeigen Sie auf die rote Spalte: Dort steht, was "
    "technisch passiert, wenn das Kriterium fehlt.\n\n"
    "Warum jedes Gate dort sitzt: G1 vor Code, weil Plan die billigste Phase ist (Rule of Ten); gibt der Security "
    "Champion frei. G2 vor dem Merge, weil ein Schlüssel, der einmal im Git-Verlauf steht, verbrannt ist (T9); "
    "zuerst läuft ein KI-Review des Diffs, dann entscheidet die zweite Person, und Branch Protection blockiert den "
    "Merge. G3 nach dem Build: kein hoher Fund (CVSS ab 7.0) aus SAST und SCA, sonst schlägt der Build fehl; Ausnahmen genehmigt der Security Champion, befristet. G4 vor dem Release: alle Sicherheitstests "
    "grün, auch die Kette T12. G5 gibt der Security Champion frei, nie wer das Release gebaut hat; nicht erfüllt heisst "
    "verschoben oder schriftlich und befristet akzeptiertes Risiko. G6 ist der Smoke-Test in der echten Umgebung, "
    "schlägt er fehl, geht automatisch die alte Version zurück.\n\n"
    "Bei G2, G3, G4 und G6 blockiert die Technik, bei G1 und G5 bleibt das Ticket offen."))
ROWS = [
    ("G1", "Plan → Code", "Zweite Person hat das Threat Model geprüft; jede Bedrohung hat Massnahme, Test, Rolle",
     ["Review im Ticket,", "Checkliste T1–T16"], "Story bleibt in Plan", "Security Champion"),
    ("G2", "Code → Build", "KI-Review vor der Zweitfreigabe, dann Review durch zweite Person; Secret-Scan ohne Fund",
     ["Freigabe im Pull Request,", "Scan-Report"], "Merge technisch blockiert", "Reviewer"),
    ("G3", "Build → Test", "Kein offener hoher Fund (CVSS ≥ 7.0) aus SAST und SCA", "Pipeline-Report", "Build schlägt fehl",
     "Pipeline; Ausnahme: Security Champion"),
    ("G4", "Test → Release", "Sicherheitstests T1–T16 und E1 grün, auch Ketten wie T12; DAST ohne hohen Fund (CVSS ≥ 7.0)",
     "Testreport", "Kein Release-Kandidat, Fix zurück in Code", "Pipeline"),
    ("G5", "Release → Deploy",
     "Final Security Review: Signierschlüssel, TLS, Debug aus, Cache/DB nicht von aussen",
     "Checkliste im Freigabe-Ticket", "Release verschoben oder Risikoakzeptanz",
     "Security Champion, nicht die Autorin"),
    ("G6", "Deploy → Operate", "Smoke-Test: anmelden, abmelden, Passwort zurücksetzen", "Pipeline-Log",
     "Automatischer Rollback", "Pipeline"),
]
HEADS = ["Gate", "Kriterium", "Nachweis", "Konsequenz", "Gibt frei"]
WID = [1.8, 3.45, 2.5, 2.55, 1.83]
TY, HH, RH = 1.4, 0.42, 0.7
gf = s.shapes.add_table(len(ROWS) + 1, 5, Inches(0.6), Inches(TY), Inches(sum(WID)), Inches(HH + RH * len(ROWS)))
tbl = gf.table
tbl.first_row = True
tbl.horz_banding = False
for j, w in enumerate(WID):
    tbl.columns[j].width = Inches(w)
tbl.rows[0].height = Inches(HH)
for i in range(1, len(ROWS) + 1):
    tbl.rows[i].height = Inches(RH)
NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'


def set_cell(cell, paras, top=None, bottom=(RULE, 0.75), size=12, color=INK, bold=False):
    """Weisse Zelle, nur Linien oben und unten: Kopf und Fuss in Tinte, dazwischen dünne Trennlinien."""
    cell.fill.solid()
    cell.fill.fore_color.rgb = rgb("FFFFFF")
    fill_tf(cell.text_frame, paras, size=size, color=color, bold=bold, anchor=MSO_ANCHOR.MIDDLE, space_after=1)
    cell.margin_left, cell.margin_right = Inches(0.1), Inches(0.08)
    cell.margin_top, cell.margin_bottom = Inches(0.04), Inches(0.04)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE

    def line(tag, spec):
        if spec is None:
            return parse_xml(f'<a:{tag} {NS} w="0"><a:noFill/></a:{tag}>')
        return parse_xml(f'<a:{tag} {NS} w="{int(spec[1] * 12700)}"><a:solidFill><a:srgbClr val="{spec[0]}"/>'
                         f'</a:solidFill></a:{tag}>')
    tcPr = cell._tc.get_or_add_tcPr()
    for k, el in enumerate([line("lnL", None), line("lnR", None), line("lnT", top), line("lnB", bottom)]):
        tcPr.insert(k, el)


for j, h in enumerate(HEADS):
    set_cell(tbl.cell(0, j), [[(h, {"bold": True})]], top=(INK, 1.5), bottom=(INK, 1.5), size=13, color=MUTED)
for i, (gid, trans, krit, nach, kons, wer) in enumerate(ROWS, start=1):
    last = i == len(ROWS)
    bt = (INK, 1.5) if last else (RULE, 0.75)
    set_cell(tbl.cell(i, 0), [[(gid, {"font": HEAD, "bold": True, "size": 16})],
                              [(trans, {"size": 12, "color": MUTED})]], bottom=bt)
    set_cell(tbl.cell(i, 1), [krit], bottom=bt)
    set_cell(tbl.cell(i, 2), nach if isinstance(nach, list) else [nach], color=MUTED, bottom=bt)
    set_cell(tbl.cell(i, 3), [[("✗ " + kons, {})]], size=14, color=RED, bold=True, bottom=bt)
    set_cell(tbl.cell(i, 4), [wer], bottom=bt)
text(s, 0.6, TY + HH + RH * 6 + 0.22, 12.13, 0.3,
     ["Automatisch (G2, G3, G4, G6) blockiert die Technik; bei G1 und G5 bleibt das Ticket offen."], size=13,
     color=INK, bold=True)
text(s, 0.6, 6.62, 12.13, 0.3, ["Günter, Folie 212"], size=11, color=MUTED)

# ---------------------------------------------------------------- 12 Bezug zum Threat Model
s = deck.new_slide("Wo die Massnahmen gegen T1 bis T16 landen", notes=(
    "Diese Matrix ist der Bezug zum Threat Model, den Günter auf Folie 224 verlangt.\n\n"
    "Plan, Code und Test gelten für jede Bedrohung: Aus jeder wird eine Anforderung, sie wird umgesetzt und hat "
    "einen Test. Die vollen Punkte zeigen, wo zusätzlich eine eigene Massnahme sitzt.\n\n"
    "Der Unterschied zwischen den zwei Gruppen: Die Klassiker sitzen oft in Build und Deploy, also bei Werkzeugen "
    "und Konfiguration. Die Szenarien T12 bis T16 sitzen in Code, Operate und Monitor: Es sind Regeln unseres "
    "Produkts, ein Ablauf der Hotline und Alarme auf Muster, die nur bei uns vorkommen."))
SPEC = {"T1": [7], "T2": [1, 7], "T3": [], "T4": [], "T5": [6], "T6": [], "T7": [7], "T8": [1, 2],
        "T9": [1, 4, 5, 6], "T10": [5, 7], "T11": [1, 2, 5, 6],
        "T12": [1, 6, 7], "T13": [1], "T14": [1, 7], "T15": [1, 6, 7], "T16": [0, 1]}
ALWAYS = {0, 1, 3}
lx, gx0, colw, hy, rh, split = 0.6, 4.75, 0.99, 1.3, 0.27, 0.16
rows = SCEN + CLASSIC
total_h = rh * len(rows) + split
for j, ph in enumerate(PHASES):
    x = gx0 + j * colw
    if j in ALWAYS:
        box(s, x + 0.04, hy + 0.38, colw - 0.08, total_h + 0.06, fill=BLUE_T, radius=0.04)
    text(s, x, hy, colw, 0.34, [ph], size=12, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
for i, t in enumerate(rows):
    y = hy + 0.42 + i * rh + (split if i >= len(SCEN) else 0)
    tpill(s, lx, y + 0.03, t, h=0.22, size=9)
    text(s, lx + 0.56, y, 3.6, rh, [TNAME[t]], size=11, anchor=MSO_ANCHOR.MIDDLE, bold=t in SCEN)
    arrow(s, lx, y + rh, gx0 + 8 * colw, y + rh, color="EEF0F2", width=0.75, head=False)
    for j in range(8):
        cx, cy, d = gx0 + j * colw + colw / 2, y + rh / 2, 0.17
        if j in SPEC[t]:
            box(s, cx - d / 2, cy - d / 2, d, d, fill=INK, shape=MSO_SHAPE.OVAL)
        elif j in ALWAYS:
            box(s, cx - d / 2, cy - d / 2, d, d, fill="FFFFFF", line=BLUE, shape=MSO_SHAPE.OVAL, line_w=1.25)
ly = 6.5
box(s, 0.6, ly + 0.07, 0.18, 0.18, fill="FFFFFF", line=BLUE, shape=MSO_SHAPE.OVAL, line_w=1.25)
text(s, 0.88, ly, 4.4, 0.32, ["Jede Bedrohung: Anforderung, Umsetzung, Test"], size=11, color=MUTED,
     anchor=MSO_ANCHOR.MIDDLE)
box(s, 5.2, ly + 0.07, 0.18, 0.18, fill=INK, shape=MSO_SHAPE.OVAL)
text(s, 5.48, ly, 3.0, 0.32, ["Eigene Massnahme hier"], size=11, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)
text(s, 8.3, ly, 4.4, 0.32, [[("Fett: ", {"bold": True}), ("Szenarien aus unserem Produkt", {})]], size=11,
     color=MUTED, anchor=MSO_ANCHOR.MIDDLE)


# ---------------------------------------------------------------- 6 Beispiel T12
RECT = MSO_SHAPE.RECTANGLE
s = deck.new_slide("T12: W Mittel × A Hoch = Hoch, Rang 3", notes=(
    "Günter will ein Beispiel von der Bedrohung über die Priorität bis zur Massnahme und zum SDLC sehen. Wir "
    "nehmen T12, weil es zeigt, wie zwei harmlose Schritte hintereinander zur dauerhaften Übernahme werden.\n\n"
    "Wie es dazu kommt: Julia prüft ihre Reservierung in der Mittagspause am geteilten Rechner im Pausenraum und "
    "schliesst danach nur den Tab. Ihr Token gilt noch 15 Minuten. Ein Kollege öffnet den Browser, ist in ihrem "
    "Konto und ändert unter «Kontakt ändern» die E-Mail auf seine Adresse. Dann fordert er «Passwort vergessen» an; "
    "der Link kommt zu ihm. Julia ist ausgesperrt, und jede Bestätigung geht jetzt an ihn.\n\n"
    "Die Schwäche: Die Adresse lässt sich mit dem Token allein ändern, ohne Passwort und ohne Nachricht an die "
    "alte Adresse.\n\n"
    "Priorität Hoch, nach der Matrix: Die Wahrscheinlichkeit ist Mittel, weil der Angreifer ein offenes Token "
    "braucht. Die Auswirkung ist Hoch, weil die Übernahme dauerhaft ist und Julia sie nicht selbst rückgängig machen "
    "kann. Mittel mal Hoch sind 6 Punkte, und ab 6 ist die Stufe Hoch. Das ist Rang 3 von 16, gleichrangig mit T5, "
    "T15 und T16; vor ihr stehen nur T14 und T8.\n\n"
    "Durch den SDLC: Plan macht daraus den Abuse Case und die Anforderung. Code verlangt das Passwort und schickt "
    "die Mail an die alte Adresse. Test prüft die ganze Kette, ohne grünen Test kein G4. Monitor meldet eine neue "
    "Adresse mit Reset kurz danach, und der Fund geht zurück in Plan."))
CHAIN = [("Ausgangslage", "Julia schliesst nur den Tab. Ihr Token gilt noch."),
         ("Schritt 1", "Ein Kollege ändert unter «Kontakt ändern» die E-Mail."),
         ("Schritt 2", "Er fordert «Passwort vergessen» an. Der Link kommt zu ihm."),
         ("Folge", "Julia ist ausgesperrt. Bestätigungen gehen an ihn.")]
W3, G3W = 2.75, (12.13 - 4 * 2.75) / 3
cx = [0.6 + i * (W3 + G3W) for i in range(4)]
CY = 1.5
for i, (h, t) in enumerate(CHAIN):
    last = i == 3
    if last:
        box(s, cx[i], CY - 0.1, W3, 1.72, fill=RED_T, shape=RECT)
    arrow(s, cx[i], CY - 0.1, cx[i] + W3, CY - 0.1, color=RED if last else INK, width=2, head=False)
    text(s, cx[i] + 0.1, CY, W3 - 0.2, 0.36, [h], size=17, font=HEAD, bold=True, color=RED if last else INK)
    text(s, cx[i] + 0.1, CY + 0.42, W3 - 0.2, 1.15, [t], size=14)
    if i < 3:
        arrow(s, cx[i] + W3 + 0.04, CY + 0.7, cx[i + 1] - 0.04, CY + 0.7, color=RED, width=2)
mk = box(s, cx[1], CY + 1.78, W3, 0.36, fill="FFFFFF", line=RED, shape=RECT, line_w=1.5)
fill_tf(mk.text_frame, [[("App stoppt hier: Passwort nötig", {"bold": True})]], size=12, color=RED,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
LY = 3.95
arrow(s, 0.6, LY, 12.73, LY, color=RULE, width=1, head=False)
white_bg(text(s, 0.6, LY - 0.16, 2.9, 0.32, ["Wo der Prozess es fängt"], size=12, color=MUTED, bold=True,
              anchor=MSO_ANCHOR.MIDDLE))
STAT = [("Plan", "Abuse Case «Adresse, dann Reset» → Adresse nur mit Passwort, Mail an die alte",
         None),
        ("Code", "Passwort verlangen; alte Adresse bekommt «Das war ich nicht»", None),
        ("Test", "Offenes Token: Adresse ändern, dann Reset, beides abgelehnt. Sonst kein Release.", "G4"),
        ("Monitor", "Alarm: neue Adresse und kurz danach ein Reset", None)]
SY = 4.3
for i, (ph, body, g) in enumerate(STAT):
    hb = box(s, cx[i], SY, W3, 0.4, fill=BLUE if i == 0 else INK, shape=RECT)
    fill_tf(hb.text_frame, [[(ph, {"font": HEAD, "bold": True})]], size=15, color="FFFFFF",
            anchor=MSO_ANCHOR.MIDDLE, margins=(0.12, 0, 0.1, 0))
    if g:
        t = square(gate_tag(s, cx[i] + W3 - 0.34, SY + 0.2, g, w=0.46, h=0.26, size=11, outline=False))
        t.fill.solid()
        t.fill.fore_color.rgb = rgb("FFFFFF")
        t.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(INK)
    text(s, cx[i] + 0.1, SY + 0.5, W3 - 0.2, 1.1, [body], size=13)
    if i < 3:
        arrow(s, cx[i] + W3 + 0.04, SY + 0.2, cx[i + 1] - 0.04, SY + 0.2, color=MUTED, width=1.5)
RY = 6.12
m_x, p_x = cx[3] + W3 / 2, cx[0] + W3 / 2
arrow(s, m_x, SY + 1.0, m_x, RY, dash=True, color=INK, width=1.75, head=False)
arrow(s, m_x, RY, p_x, RY, dash=True, color=INK, width=1.75, head=False)
arrow(s, p_x, RY, p_x, SY + 1.48, dash=True, color=INK, width=1.75)
white_bg(text(s, 3.3, RY - 0.17, 7.0, 0.34, ["Fund zurück in Plan: Threat Model neu bewerten, E1 anpassen"],
              size=13, color=INK, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE))
text(s, 0.6, 6.5, 12.13, 0.3,
     ["T4 (Abmelden vergessen) allein ist umkehrbar; mit dem Adresswechsel dauerhaft."],
     size=12, color=MUTED)

# ---------------------------------------------------------------- 7 Was heute gilt
s = deck.new_slide("Was heute gilt, und was als Nächstes kommt", notes=(
    "Ehrlich bleiben: Der Prototyp hat kein Backend, Konto und Reservierung sind simuliert. Die Skizze beschreibt, "
    "wie wir die fertige App bauen würden.\n\n"
    "Zeigen Sie auf den Streifen: Gelb ist teilweise da. Plan hat das Threat Model, nur das Review an G1 fehlt. "
    "Code ist ein Prototyp ohne Backend. Test sind Browser-Prüfungen der Abläufe, aber keine Sicherheitstests. Alles "
    "andere ist offen, es gibt keine Pipeline.\n\n"
    "Ein konkreter Punkt aus dem Prototyp: «Reservierung teilen» schickt heute einen Text mit der "
    "Reservierungsnummer. In der fertigen App wäre das ein Nur-Lesen-Link (T13).\n\n"
    "Der nächste Schritt ist G1: das Threat Model im Team prüfen und den Security Champion bestimmen."))
STATUS = {0: "Threat Model steht, Review G1 offen", 1: "Prototyp ohne Backend, Konto simuliert",
          3: "Browser-Prüfungen (tests/flows.mjs), keine Sicherheitstests"}
cw7 = 1.38
cg7 = (12.13 - 8 * cw7) / 7
for i, ph in enumerate(PHASES):
    x = 0.6 + i * (cw7 + cg7)
    part = i in STATUS
    c = s.shapes.add_textbox(Inches(x), Inches(1.4), Inches(cw7), Inches(1.85))  # Textfeld mit Füllung und Rand
    c.fill.solid()
    c.fill.fore_color.rgb = rgb(YELLOW_T if part else "FFFFFF")
    if not part:
        c.line.color.rgb = rgb(RULE)
        c.line.width = Pt(1.25)
    fill_tf(c.text_frame, [[(ph, {"font": HEAD, "bold": True, "size": 16})],
                           [(STATUS.get(i, "keine Pipeline"), {"color": INK if part else MUTED})]],
            size=11, margins=(0.1, 0.1, 0.08, 0.06), space_after=4)
box(s, 0.6, 3.51, 0.34, 0.22, fill=YELLOW_T, shape=MSO_SHAPE.RECTANGLE)
text(s, 1.04, 3.45, 1.4, 0.34, ["teilweise da"], size=12, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)
box(s, 2.6, 3.51, 0.34, 0.22, fill="FFFFFF", line=RULE, shape=MSO_SHAPE.RECTANGLE, line_w=1.25)
text(s, 3.04, 3.45, 1.4, 0.34, ["offen"], size=12, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 0.6, 4.1, 12.73, 4.1, color=RULE, width=1, head=False)
text(s, 0.6, 4.25, 4, 0.45, ["Als Nächstes"], size=22, font=HEAD, bold=True)
STEPS = [(["G1"], "Threat Model im Team prüfen, Security Champion bestimmen"),
         ([], "Regeln aus den Szenarien bauen und testen: T14, dann T12"),
         (["G2", "G3"], "Die billigen Gates zuerst: Secret-Scan und Abhängigkeits-Check")]
for i, (tags, body) in enumerate(STEPS):
    y = 4.85 + i * 0.55
    text(s, 0.6, y, 0.4, 0.4, [str(i + 1)], size=20, font=HEAD, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    for k, g in enumerate(tags):
        square(gate_tag(s, 1.3 + k * 0.56, y + 0.2, g, w=0.46, h=0.28, size=11, outline=False))
    text(s, 2.2, y, 10.5, 0.4, [body], size=16, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 6.6, 12.13, 0.32, ["«Reservierung teilen» schickt heute die Nummer mit (T13); in der fertigen App ein "
                                "Nur-Lesen-Link."], size=12, color=MUTED)

# ---------------------------------------------------------------- 16 KI-Einsatz
s = deck.new_slide("KI-Einsatz", notes=(
    "Günter verlangt die KI-Notiz als dritte Abgabe: was wir übernommen, verworfen und korrigiert haben. Hier je "
    "ein Beispiel aus der SDLC-Skizze; die ganze Notiz liegt als eigene Datei bei.\n\n"
    "Wichtig: Eine KI, die eine KI prüft, ist keine unabhängige Prüfung."))
text(s, 0.6, 1.5, 12.1, 0.9, ["Text, Diagramme und Aufbau dieser Präsentation entstanden als erster Entwurf mit KI "
                              "(Claude), aus Günters Folien (Version 4) und unserem Threat Model."], size=18)
KI_TILES = [
    ("Übernommen", GREEN, GREEN_T,
     ["Phasen und Gate-Aufbau.", "Aus Günters Folien (Version 4): je Gate Kriterium, Nachweis und Konsequenz. Die "
      "T-Nummern je Phase kommen aus dem Threat Model."]),
    ("Verworfen", RED, RED_T,
     ["Die erste Fassung mit 16 dichten Folien.", "Julian wählte am 7.12. die Schleife mit Gate-Tabelle. Die Phasen "
      "im Detail liegen als ausgeblendete Reserve dahinter."]),
    ("Korrigiert", BLUE, BLUE_T,
     ["Von Version 3 auf Version 4 nachgezogen.", "Die Gates nannten zuerst nur die Konsequenz, jetzt auch Kriterium "
      "und Nachweis. Ob die Tests zu dem passen, was wir bauen, ist offen."]),
]
for i, (head, col, tint, paras) in enumerate(KI_TILES):
    b = box(s, 0.6 + i * 4.1, 2.6, 3.9, 2.7, fill=tint, radius=0.04)
    fill_tf(b.text_frame, [[(head, {"font": HEAD, "bold": True, "size": 20, "color": col})],
                           [(paras[0], {"font": HEAD, "bold": True, "size": 14})], paras[1]],
            size=13.5, margins=(0.25, 0.2, 0.25, 0.12), space_after=8)
text(s, 0.6, 5.55, 12.1, 0.55, ["Mehr in der KI-Notiz. «[Gruppe bestätigen: Prüfung der Phasen und Gates im Team (G1)]»"],
     size=12, color=MUTED)


# ---------------------------------------------------------------- 4–9 Phasen mit Gate
phase_slide(0, "Plan: Aus Bedrohungen werden Anforderungen und Tests", [
    ("Threat Model nach STRIDE", "Elf Klassiker als Grundschutz, dazu fünf Szenarien, die nur bei uns so "
                                 "vorkommen.", ["T1–T16"]),
    ("Sonderfälle als Abuse Cases",
     "Adresse ändern, Gast-Reservierung, Hotline, Umzug: Wie würde jemand genau das ausnutzen?", ["T12–T16"]),
    ("Testfall und Rolle je Bedrohung",
     "Zum Beispiel T12: Die Adresse mit einem offenen Token ohne Passwort ändern muss scheitern.", ["T1–T16"]),
], 0, "Die Umsetzung beginnt.", "Günter, Folien 161 und 171 (Plan-Phase, Sonderfälle wie Reset und Support).",
    "Plan ist die billigste Phase, darum sitzt hier das meiste. Aus jeder Bedrohung wird eine Anforderung, ein "
    "Testfall und eine verantwortliche Rolle.\n\n"
    "Die Abuse Cases kommen aus den Sonderfällen unseres Produkts, nach Günters Folie 171: Was passiert beim "
    "Adresswechsel, bei Gast-Reservierungen, wenn jemand die Hotline anruft, wenn Julia die Reservierung teilt?\n\n"
    "G1: Eine zweite Person prüft das Threat Model. Nicht erfüllt heisst: Die Story bleibt in Plan. Gibt frei: "
    "unser Security Champion.")

phase_slide(1, "Code: Regeln ins Backend, nichts selbst erfinden", [
    ("Heikle Änderungen nur mit Nachweis",
     "Adresse ändern nur mit Passwort, Mail an die alte Adresse. Reservierung hinzufügen nur per Bestätigungslink.",
     ["T12", "T13"]),
    ("Geschäftsregeln im Backend",
     "Höchstens 2 offene Reservierungen; das Support-Tool ändert keine Adressen; Mail bei Anmeldung auf neuem "
     "Gerät.", ["T14", "T15", "T16"]),
    ("Geprüfte Bibliotheken, keine Secrets",
     "Token prüfen, Argon2id, Zufallswerte aus Bibliotheken. Der Signierschlüssel steht nie im Repo.",
     ["T2", "T8", "T9", "T11"]),
], 1, "Der Merge geht durch, der Build startet.", "Günter, Folie 188 (Code-Phase).",
    "In Code landen die Regeln aus den Szenarien. Sie gehören ins Backend, nicht nur in die Oberfläche, sonst "
    "umgeht man sie mit einer direkten Anfrage.\n\n"
    "T12: Adresse ändern verlangt das Passwort, und die alte Adresse bekommt eine Mail mit «Das war ich nicht». "
    "T13: Eine Gast-Reservierung kommt nur über einen Bestätigungslink an ihre E-Mail ins Konto, nicht mit Nummer "
    "und E-Mail allein.\n\n"
    "G2 sitzt vor dem Merge: Ein Schlüssel, der einmal im Git-Verlauf steht, ist verbrannt (T9). Nicht erfüllt: "
    "Branch Protection blockiert den Merge.")

phase_slide(2, "Build: reproduzierbar, geprüft, signiert", [
    ("Bauen nur auf dem Build-Service", "Isolierte Umgebung, Lockfile, bewusst gewählte Versionen.",
     ["T8", "T11"]),
    ("SAST und Abhängigkeits-Check (SCA)",
     "Vor allem die Bibliotheken für Token und Passwort-Hash auf bekannte Schwachstellen prüfen.", ["T8", "T11"]),
    ("Signatur und SBOM", "Artefakt signieren, Stückliste der Komponenten dazu. Der CRA verlangt eine SBOM.", []),
], 2, "Die Tests starten.", "Günter, Folien 197 und 202–203 (Build-Phase, SBOM).",
    "Der Build läuft nur auf dem Build-Service. SAST findet bekannte Muster im eigenen Code, SCA bekannte Lücken "
    "in den Bibliotheken; für uns zählen die Token- und Hash-Bibliotheken (T8, T11).\n\n"
    "Ehrlich: Die Szenarien T12 bis T16 findet hier kein Werkzeug. Das sind Fehler in unseren Regeln, keine "
    "bekannten Muster. Die fangen erst die Tests aus Plan.\n\n"
    "G3: Kein hoher Fund. Nicht erfüllt: Der Build schlägt fehl.")

phase_slide(3, "Test: prüfen, was das Threat Model verspricht", [
    ("Ein Test je Bedrohung, auch Ketten",
     "T12: Mit offenem Token die Adresse ändern, dann Reset. Erwartet: beides abgelehnt.", ["T1–T16"]),
    ("DAST mit ZAP", "Gegen die Testumgebung: Fehlkonfiguration, fehlende Header, Injection.", []),
    ("Regeln von aussen prüfen",
     "Drittes Reservieren mit einem Konto; fremde Reservierung mit Nummer und E-Mail hinzufügen: beides muss "
     "scheitern.", ["T13", "T14"]),
], 3, "Ein Release-Kandidat entsteht.", "Günter, Folien 205–208 (Test-Phase, ZAP).",
    "Die Tests aus Plan laufen bei jedem Build mit. Bei den Szenarien testen wir die ganze Kette, nicht nur einen "
    "Schritt: T12 heisst offenes Token, Adresse ändern, Reset anfordern.\n\n"
    "DAST mit ZAP schaut von aussen auf die laufende App. Logikfehler wie T13 oder T14 findet er nicht; die decken "
    "unsere eigenen Tests ab.\n\n"
    "G4: Alle Sicherheitstests grün. Bei wenig Zeit würden wir zuerst den DAST-Lauf streichen, nie die Tests für "
    "die Szenarien.")

phase_slide(4, "Release: freigeben mit Nachweis", [
    ("Nur Artefakte aus der Pipeline", "Signiert, mit Checksumme, sicher abgelegt.", []),
    ("Threat Model nachziehen", "Neue Funktion am Konto, etwa Adresse per SMS? Dann vorher neue Szenarien "
                                "suchen.", ["T1–T16"]),
    ("Final Security Review", "Alle Gates davor bestanden oder die Ausnahme genehmigt? Checkliste für den "
                              "Betrieb.", ["T9"]),
], 4, "Das Deployment beginnt.", "Günter, Folien 211–212 (Release-Phase, Security Gates).",
    "Release ist der Punkt, an dem wir nachweisen, dass alles davor gelaufen ist. Bringt ein Release eine neue "
    "Funktion am Konto, suchen wir vorher neue Szenarien: Jede neue Art, das Konto zu ändern, ist ein neuer Weg "
    "für T12.\n\n"
    "G5 gibt der Security Champion frei, nicht die Person, die das Release gebaut hat. Nicht erfüllt: Das Release "
    "wird verschoben, oder jemand akzeptiert das Risiko schriftlich und befristet.")

phase_slide(5, "Deploy: ausrollen, was signiert ist", [
    ("Signatur prüfen", "Ausgerollt wird nur, was signiert ist und dessen Signatur geprüft wurde.", []),
    ("Schlüssel getrennt", "Der Signierschlüssel liegt nur beim Konto-Dienst; der Reservierungs-Dienst kennt nur "
                           "den öffentlichen Teil.", ["T9"]),
    ("Netz und Konfiguration", "Cache und Datenbank nur im internen Netz, TLS und HSTS, keine Standardpasswörter.",
     ["T10", "T11"]),
], 5, "Die neue Version ist in Betrieb.", "Günter, Folie 214 (Deploy-Phase).",
    "In Deploy trennen wir die Schlüssel: Wer nur Token prüft, braucht den geheimen Teil nicht.\n\n"
    "Cache und Datenbank sind nur intern erreichbar; das senkt T10 und T11.\n\n"
    "G6 ist ein Smoke-Test in der echten Umgebung: anmelden, abmelden, Passwort zurücksetzen. Schlägt er fehl, "
    "geht automatisch die alte Version zurück.")

# ---------------------------------------------------------------- 10 Operate + Monitor
s = deck.new_slide("Reserve: Operate und Monitor: laufen dauernd, ohne Gate", notes=(
    "Operate und Monitor haben kein Gate, weil sie nie fertig sind. Ihr Ergebnis ist ein neuer Durchlauf ab Plan.\n\n"
    "Operate: Die Hotline ist Teil des Betriebs. Ihr Ablauf ist die Massnahme gegen T15: Sie ändert keine Adresse, "
    "sie schickt nur einen Code an die Adresse, die im Konto steht. Den Ablauf «Konto übernommen» üben wir einmal.\n\n"
    "Monitor: Der wichtigste neue Alarm ist T12, eine neue Adresse und kurz danach ein Reset. Das ist genau das "
    "Muster einer Übernahme. Bei T14 schauen wir auf viele Reservierungen und Stornos aus einer Quelle."))
phase_strip(s, [6, 7])
cols = [("Operate", [("Schlüssel, Patches", "Signier- und Mail-API-Schlüssel wechseln, Updates zeitnah.",
                      ["T9", "T11"]),
                     ("Hotline-Ablauf", "Die Nummer ist kein Ausweis: nur ein Code an die Adresse im Konto.",
                      ["T15"]),
                     ("Konto übernommen", "Sperren, Token ungültig, alte Adresse und Storno zurück. Geübt.",
                      ["T5", "T12"])]),
        ("Monitor", [("Neue Adresse + Reset", "Adresse geändert und kurz danach ein Reset angefordert.", ["T12"]),
                     ("Viele Reservierungen", "Viele Reservierungen und Stornos aus einer Quelle.", ["T14"]),
                     ("Weitere Alarme", "Fehlversuche, Cache nicht erreichbar, Änderungen der Hotline.",
                      ["T1", "T10", "T15"])])]
for ci, (name, items) in enumerate(cols):
    measure_tiles(s, items, x=0.6 + ci * 4.12, y=2.05, w=3.95, h=1.38)
x0 = 8.85
box(s, x0, 2.05, 3.85, 4.38, fill=YELLOW_T, radius=0.04)
text(s, x0 + 0.25, 2.2, 3.4, 0.4, ["Der Rückweg"], size=18, font=HEAD, bold=True)
steps = [("Monitor", "Alarm: neue Adresse, dann Reset"),
         ("Plan", "Threat Model neu bewerten; der zweite Faktor beim Adresswechsel gilt schon (E1)"),
         ("Test", "Neuer Testfall für die neue Massnahme")]
for i, (ph, t) in enumerate(steps):
    yy = 2.78 + i * 1.2
    bb = box(s, x0 + 0.25, yy, 3.35, 0.88, fill="FFFFFF", radius=0.06)
    fill_tf(bb.text_frame, [[(ph, {"bold": True, "size": 13, "color": BLUE if ph == "Plan" else INK})], t],
            size=12, margins=(0.15, 0.08, 0.12, 0.06), space_after=1)
    if i < 2:
        arrow(s, x0 + 1.92, yy + 0.88, x0 + 1.92, yy + 1.18)
source(s, "Günter, Folien 215–216 (Operate, Monitor).")

# ---------------------------------------------------------------- 11 Phasenübergreifend
s = deck.new_slide("Reserve: Was zu keiner einzelnen Phase gehört", notes=(
    "Günter will die phasenübergreifenden Massnahmen getrennt von den Phasen sehen (Folie 224). Sie tragen alle "
    "anderen.\n\n"
    "Security Champion: eine Person aus der Gruppe. Sie gibt G1 und G5 frei und genehmigt Ausnahmen.\n\n"
    "Training schliesst die Hotline ein, wegen T15: Die Reservierungsnummer steht auf jeder Bestätigung, sie ist "
    "kein Ausweis.\n\n"
    "Schwachstellenmanagement: Jeder Fund bekommt eine eigene ID und eine Bewertung, dann wird entschieden, wann "
    "gefixt wird. Der CRA verlangt, ausgenutzte Schwachstellen innerhalb von 24 und 72 Stunden zu melden."))
phase_strip(s, list(range(8)))
lanes = [
    ("Security Champion", "Leon Aissa, Reviewer Julian Thäsler [Gruppe bestätigen]. Gibt G1 und G5 frei, genehmigt Ausnahmen: befristet, "
                          "begründet, im Ticket.", BLUE_T, [0, 4]),
    ("Schwachstellenmanagement", "Eigene ID je Fund, Bewertung nach CVSS, Entscheid wann gefixt wird. Ausgenutzte "
                                 "Lücken melden (CRA: 24 h und 72 h).", GREY_T, []),
    ("Training, auch für die Hotline", "Entwicklung: OWASP Cheat Sheets für Login und Reset. Hotline: Die "
                                       "Reservierungsnummer ist kein Ausweis (T15).", GREY_T, []),
    ("Threat Model pflegen", "Bei jeder neuen Art, das Konto zu ändern, und nach jedem Fund aus Monitor.",
     YELLOW_T, []),
]
for i, (name, desc, col, gates) in enumerate(lanes):
    y = 2.0 + i * 1.12
    box(s, 0.6, y, 12.1, 0.98, fill=col, radius=0.06)
    text(s, 0.85, y + 0.1, 3.3, 0.8, [name], size=17, font=HEAD, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 4.2, y + 0.1, 7.2, 0.8, [desc], size=13, anchor=MSO_ANCHOR.MIDDLE)
    for k, gi in enumerate(gates):
        gate_tag(s, 11.75 + k * 0.5, y + 0.49, f"G{gi + 1}", w=0.4, h=0.27, size=10, outline=False)
source(s, "Günter, Folien 219–222: «Diese Massnahmen gehören zu keiner einzelnen Phase. Sie tragen alle anderen.»")

# ---------------------------------------------------------------- 15 Reserve: Fragen
s = deck.new_slide("Reserve: Fragen im Fachgespräch", notes=(
    "Die meisten Fragen stehen so auf Günters Folie 224. Antworten kurz halten und auf die Folie der Phase zeigen.\n\n"
    "Weitere mögliche Fragen, Antworten in sdlc.md: Nach welchem Standard (OWASP ASVS, Cheat Sheets, NIST SSDF, "
    "SAMM)? Was verlangt der Cyber Resilience Act? Warum haben Operate und Monitor kein Gate?"))
qa = [
    ("Warum reicht der Grundschutz nicht?", "Die Lücken liegen im Zusammenspiel: T4 allein ist umkehrbar "
                                            "(Mittel). Mit dem Adresswechsel wird daraus T12, dauerhaft: "
                                            "W Mittel × A Hoch = Hoch, Rang 3."),
    ("Was, wenn ein Gate nicht besteht?", "G2, G3, G4 und G6 blockieren technisch. Bei G1 und G5 bleibt das Ticket "
                                          "offen. Ausnahme nur befristet und begründet."),
    ("Was streicht ihr zuerst?", "Den DAST-Lauf. Die Tests für die Szenarien bleiben; die findet kein Werkzeug "
                                 "von aussen."),
    ("Wer ist verantwortlich?", "Security Champion für G1, G5 und Ausnahmen, eine zweite Person für das Review "
                                "an G2, die Pipeline für G3, G4 und G6."),
    ("Woran merkt ihr, dass es umgesetzt ist?", "Am grünen Test für die Bedrohung und am Nachweis jedes Gates: "
                                                "Freigabe im PR, Pipeline-Report, Checkliste."),
    ("Warum liegt G2 vor dem Merge?", "Ein Schlüssel, der einmal im Git-Verlauf steht, ist verbrannt (T9). Darum "
                                      "scannen wir vor dem Merge."),
]
for i, (q, a_) in enumerate(qa):
    x, y = 0.6 + (i % 3) * 4.1, 1.45 + (i // 3) * 2.6
    b = box(s, x, y, 3.9, 2.4, fill=PAPER_T, radius=0.05)
    fill_tf(b.text_frame, [[(q, {"font": HEAD, "bold": True, "size": 17})], a_], size=14.5,
            margins=(0.22, 0.18, 0.22, 0.1), space_after=6)
source(s, "Fragen aus Günter, Folie 224. Ausführliche Antworten in docs/threat-model/sdlc.md.")


# ---------------------------------------------------------------- Reserve: ausgeblendet
VISIBLE = 8
assert len(prs.slides) > VISIBLE
for sl in list(prs.slides)[VISIBLE:]:
    tph = next(ph for ph in sl.placeholders if "TITLE" in str(ph.placeholder_format.type))
    assert tph.text_frame.text.startswith("Reserve: "), tph.text_frame.text
    if len(tph.text_frame.text) > 50:  # mit Präfix zu lang für eine Zeile bei 34 pt
        for r in tph.text_frame.paragraphs[0].runs:
            r.font.size = Pt(28)
    sl._element.set("show", "0")

prs.core_properties.title = prs.core_properties.title.replace("Box-Check", "Abteil-Check")
prs.save(OUT)
print("wrote", OUT, "slides:", len(prs.slides))
