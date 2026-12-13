"""Gemeinsame Bausteine für die Präsentationen zu Threat Model und SDLC (python-pptx).

Farben, Schriften und Layouts kommen aus der Threat-Model-Präsentation. Beide Builder
(build_sdlc_deck.py, build_threat_deck.py) zeichnen damit bearbeitbare Formen.
"""
import copy

from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt

INK, MUTED, RULE = "171B20", "515A65", "D6DADF"
YELLOW, RED, BLUE, GREEN = "F4C20D", "A1241F", "1F4E8C", "1B6B4A"
BLUE_T, GREY_T, YELLOW_T = "EDF3FA", "E9EBED", "FFEFB8"
GREEN_T, RED_T, PAPER_T = "E8F2EC", "F8E9E8", "F5F6F7"
HEAD, BODY = "Bahnschrift SemiBold", "Segoe UI"

PHASES = ["Plan", "Code", "Build", "Test", "Release", "Deploy", "Operate", "Monitor"]
SEV = {"T1": "H", "T2": "H", "T3": "M", "T4": "M", "T5": "H", "T6": "N", "T7": "M", "T8": "H",
       "T9": "M", "T10": "M", "T11": "M",
       "T12": "H", "T13": "M", "T14": "H", "T15": "H", "T16": "H"}
SEV_STYLE = {"H": (RED, "FFFFFF"), "M": (YELLOW, INK), "N": (GREY_T, INK)}
SEV_WORD = {"H": "Hoch", "M": "Mittel", "N": "Niedrig"}
TNAME = {"T1": "Passwörter durchprobieren", "T2": "Reset-Link erraten", "T3": "Konto auf fremde Adresse",
         "T4": "Abmelden vergessen", "T5": "Zugriff auf das Postfach", "T6": "Formular verrät Kundinnen",
         "T7": "Token kopiert", "T8": "Token gefälscht", "T9": "Schlüssel im Repository",
         "T10": "Cache fällt aus", "T11": "Passwörter in der Datenbank",
         "T12": "Neue Adresse, dann Übernahme", "T13": "Fremde Reservierung ins eigene Konto",
         "T14": "Abteile horten", "T15": "Die Hotline hilft dem Falschen",
         "T16": "Der Ex kennt das Passwort"}
CLASSIC = [f"T{i}" for i in range(1, 12)]
SCEN = [f"T{i}" for i in range(12, 17)]

# Gates: (id, Übergang, Kriterium, Nachweis, Konsequenz, gibt frei)
GATES = [
    ("G1", "Plan → Code",
     "Eine zweite Person hat das Threat Model geprüft. Jede Bedrohung hat eine Massnahme, einen Test und eine Rolle.",
     "Review im Ticket, Checkliste T1–T16 abgehakt.",
     "Die Umsetzung beginnt nicht, die Story bleibt in Plan.", "Security Champion"),
    ("G2", "Code → Build",
     "Review durch eine zweite Person ist erledigt, der Secret-Scan findet nichts.",
     "Freigabe im Pull Request, Report des Secret-Scans.",
     "Merge ist technisch blockiert (Branch Protection).", "Reviewer"),
    ("G3", "Build → Test",
     "Kein offener hoher Fund aus SAST und Abhängigkeits-Check (SCA).",
     "Report der Pipeline.",
     "Der Build schlägt fehl. Ausnahme nur befristet und begründet im Ticket.", "Pipeline, Ausnahme: Security Champion"),
    ("G4", "Test → Release",
     "Alle Sicherheitstests T1–T16 grün, auch die Ketten wie T12; der DAST-Lauf ohne hohen Fund.",
     "Testreport der Pipeline.",
     "Kein Release-Kandidat. Der Fix geht zurück in Code.", "Pipeline"),
    ("G5", "Release → Deploy",
     "Final Security Review: Signierschlüssel gesetzt und nicht der aus der Testumgebung, TLS an, Debug aus, "
     "Cache und Datenbank von aussen nicht erreichbar.",
     "Checkliste im Freigabe-Ticket.",
     "Release wird verschoben, oder Ausnahme mit Risikoakzeptanz.", "Security Champion, nicht die Autorin"),
    ("G6", "Deploy → Operate",
     "Smoke-Test in der neuen Umgebung: anmelden, abmelden, Passwort zurücksetzen.",
     "Log der Pipeline.",
     "Automatischer Rollback auf die alte Version.", "Pipeline"),
]
GATE_SHORT = [
    ("Threat Model im Vier-Augen-Review, jede Bedrohung hat Test und Rolle", "Kein Start in Code"),
    ("Review durch zweite Person, Secret-Scan ohne Fund", "Merge blockiert"),
    ("Kein hoher Fund aus SAST und SCA", "Build schlägt fehl"),
    ("Alle Sicherheitstests grün, auch die Ketten", "Kein Release"),
    ("Final Security Review: Schlüssel, TLS, Debug aus", "Release verschoben"),
    ("Smoke-Test: an- und abmelden, zurücksetzen", "Rollback"),
]
OVERVIEW = [  # je Phase: drei kurze Massnahmen, Bedrohungen
    (["Threat Model: 11 Klassiker, 5 Szenarien", "Abuse Cases: Adresswechsel, Hotline, Umzug",
      "Test und Rolle je Bedrohung"], ["T1–T16"]),
    (["Adresse ändern nur mit Passwort", "Regeln im Backend", "Bibliotheken, keine Secrets"], ["T2", "T8", "T9", "T11", "T12–T16"]),
    (["Build-Service, Lockfile", "SAST und SCA", "Signatur und SBOM"], ["T8", "T11"]),
    (["Test je Bedrohung, auch Ketten", "DAST mit ZAP", "Massnahmen aus TM umgesetzt?"], ["T1–T16"]),
    (["Nur signierte Artefakte", "Login geändert: TM nachziehen", "Final Security Review"], ["T9"]),
    (["Signatur vor dem Ausrollen prüfen", "Schlüssel nur beim Konto-Dienst", "Cache, DB nur intern; TLS"],
     ["T9", "T10", "T11"]),
    (["Schlüssel rotieren, Patches", "Hotline ändert keine Adresse", "Ablauf «Konto übernommen» geübt"],
     ["T5", "T9", "T11", "T15"]),
    (["Alarm: neue Adresse, dann Reset", "Alarm: viele Reservierungen", "Fehlversuche, Cache, Support-Log"],
     ["T1", "T10", "T12", "T14", "T15"]),
]


def rgb(h):
    return RGBColor.from_string(h)


def fill_tf(tf, paras, size=14, color=INK, font=BODY, bold=False, align=None, anchor=MSO_ANCHOR.TOP,
            space_after=0, line_spacing=None, margins=(0, 0, 0, 0)):
    """paras: Liste aus str oder Listen von (text, {size,color,font,bold,italic})."""
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = [Inches(m) for m in margins]
    tf.vertical_anchor = anchor
    first = True
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align if align is not None else PP_ALIGN.LEFT
        if space_after:
            p.space_after = Pt(space_after)
        if line_spacing:
            p.line_spacing = line_spacing
        runs = [(para, {})] if isinstance(para, str) else para
        for txt, o in runs:
            r = p.add_run()
            r.text = txt
            r.font.size = Pt(o.get("size", size))
            r.font.color.rgb = rgb(o.get("color", color))
            r.font.name = o.get("font", font)
            r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", False)
    return tf


def text(slide, x, y, w, h, paras, **kw):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    fill_tf(tb.text_frame, paras if isinstance(paras, list) else [paras], **kw)
    return tb


def box(slide, x, y, w, h, fill=None, line=None, radius=0.04, shape=MSO_SHAPE.ROUNDED_RECTANGLE, dash=False,
        line_w=1.0):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(line_w)
        if dash:
            s.line.dash_style = MSO_LINE.DASH
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def label_box(slide, x, y, w, h, paras, fill, line=None, radius=0.2, **kw):
    s = box(slide, x, y, w, h, fill=fill, line=line, radius=radius)
    kw.setdefault("align", PP_ALIGN.CENTER)
    kw.setdefault("anchor", MSO_ANCHOR.MIDDLE)
    fill_tf(s.text_frame, paras if isinstance(paras, list) else [paras], **kw)
    return s


def arrow(slide, x1, y1, x2, y2, color=MUTED, width=1.5, dash=False, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    if head:
        ln = c.line._get_or_add_ln()
        ln.append(parse_xml('<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                            'type="triangle" w="med" len="med"/>'))
    return c


def white_bg(shape):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb("FFFFFF")
    return shape


def gate_tag(slide, cx, cy, gid, w=0.42, h=0.28, size=11, outline=True):
    s = label_box(slide, cx - w / 2, cy - h / 2, w, h, [[(gid, {"bold": True})]], INK,
                  line="FFFFFF" if outline else None, radius=0.1, size=size, color="FFFFFF")
    if outline:
        s.line.width = Pt(1.5)
    return s


def pill_w(tid, compact=False):
    if "–" in tid:
        return 0.66 if compact else 0.82
    if compact:
        return 0.3 if len(tid) == 2 else 0.38
    return 0.38 if len(tid) == 2 else 0.46


def tpill(slide, x, y, tid, h=0.26, size=10, compact=False):
    w = pill_w(tid, compact)
    if "–" in tid:
        bg, fg = BLUE_T, BLUE
    else:
        bg, fg = SEV_STYLE[SEV[tid]]
    label_box(slide, x, y, w, h, [[(tid, {"bold": True})]], bg, radius=0.25, size=size, color=fg,
              margins=(0, 0, 0, 0))
    return w


def pills(slide, x, y, tids, max_w, gap=0.06, row_h=0.32, compact=False, **kw):
    cx, cy = x, y
    for t in tids:
        w = pill_w(t, compact)
        if cx + w > x + max_w + 0.001:
            cx, cy = x, cy + row_h
        tpill(slide, cx, cy, t, compact=compact, **kw)
        cx += w + gap
    return cy + row_h


def source(slide, txt, y=6.62):
    text(slide, 0.6, y, 12.1, 0.3, [txt], size=10, color=MUTED)


class Deck:
    """Hält die Präsentation, ihre Layouts und den Seitenzahl-Platzhalter der Vorlage."""

    def __init__(self, prs):
        self.prs = prs
        self.layout_content = next(l for l in prs.slide_layouts if l.name == "Inhalt")
        self.layout_dark = next(l for l in prs.slide_layouts if l.name == "Dunkel")
        self.slidenum = None
        for s in prs.slides:
            for sh in s.placeholders:
                if "SLIDE_NUMBER" in str(sh.placeholder_format.type):
                    self.slidenum = copy.deepcopy(sh._element)
                    break
            if self.slidenum is not None:
                break
        assert self.slidenum is not None, "Vorlage ohne Seitenzahl-Platzhalter"

    def drop_slides(self, slides):
        ids = self.prs.slides._sldIdLst
        targets = {id(s._element) for s in slides}
        for sid in list(ids):
            if id(self.prs.part.related_part(sid.rId).slide._element) in targets:
                self.prs.part.drop_rel(sid.rId)
                ids.remove(sid)

    def drop_all(self):
        self.drop_slides(list(self.prs.slides))

    def rename_footer(self, old, new):
        hits = 0
        for sh in self.layout_content.shapes:
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if old in r.text:
                            r.text = r.text.replace(old, new)
                            hits += 1
        assert hits == 1, f"Fusszeile: {hits} Treffer statt 1"

    def new_slide(self, title=None, notes=None, dark=False):
        s = self.prs.slides.add_slide(self.layout_dark if dark else self.layout_content)
        if title is not None:
            set_title(s, title)
        if not dark:
            s.shapes._spTree.append(copy.deepcopy(self.slidenum))
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        return s

    def order(self, slides):
        """Setzt die Reihenfolge; slides muss jede Folie genau einmal enthalten."""
        ids = self.prs.slides._sldIdLst
        by_el = {}
        for sid in list(ids):
            by_el[id(self.prs.part.related_part(sid.rId).slide._element)] = sid
        assert len(slides) == len(by_el) == len({id(s._element) for s in slides}), "Reihenfolge unvollständig"
        for sid in list(ids):
            ids.remove(sid)
        for s in slides:
            ids.append(by_el[id(s._element)])


def set_title(slide, title):
    t = next(ph for ph in slide.placeholders if "TITLE" in str(ph.placeholder_format.type))  # idx 100, nicht 0
    t.text_frame.clear()
    fill_tf(t.text_frame, [title], size=34, color=INK, font=HEAD, bold=True)


def phase_strip(slide, active, y=1.32):
    w, gap = 1.24, 0.3
    for i, name in enumerate(PHASES):
        x = 0.6 + i * (w + gap)
        on = i in active
        label_box(slide, x, y, w, 0.4, [[(name, {"bold": True})]], INK if on else GREY_T, radius=0.15,
                  size=13, color="FFFFFF" if on else MUTED)
        if i < 6:
            gate_tag(slide, x + w + gap / 2, y + 0.2, f"G{i + 1}", w=0.36, h=0.24, size=9, outline=False)


def draw_overview(slide):
    """Die eine SDLC-Folie: Phasen, Massnahmen, Gates mit Konsequenz, phasenübergreifendes Band, Rückweg."""
    band = box(slide, 0.6, 1.28, 12.1, 0.42, fill=YELLOW_T, radius=0.15)
    fill_tf(band.text_frame, [[("Phasenübergreifend   ", {"bold": True}),
                               ("Security Champion  ·  Schwachstellenmanagement  ·  Training, auch für die Hotline  ·  "
                                "Threat Model pflegen", {})]], size=13, anchor=MSO_ANCHOR.MIDDLE,
            margins=(0.2, 0, 0.2, 0))
    cw, cg, top = 1.315, 0.22, 1.85
    for i, (name, (meas, tids)) in enumerate(zip(PHASES, OVERVIEW)):
        x = 0.6 + i * (cw + cg)
        box(slide, x, top, cw, 2.78, fill=PAPER_T, radius=0.05)
        label_box(slide, x, top, cw, 0.4, [[(name, {"bold": True})]], BLUE if i == 0 else INK, radius=0.12,
                  size=13, color="FFFFFF")
        text(slide, x + 0.1, top + 0.5, cw - 0.16, 1.6, [[("· " + m, {})] for m in meas], size=10.5,
             space_after=4)
        pills(slide, x + 0.08, top + 2.07, tids, cw - 0.12, gap=0.04, row_h=0.29, compact=True, h=0.24, size=8.5)
    for i in range(6):
        gx = 0.6 + (i + 1) * (cw + cg) - cg / 2
        gate_tag(slide, gx, top + 0.2, f"G{i + 1}", w=0.4, h=0.26, size=10)
    ry = top + 2.92
    mx, px = 0.6 + 7 * (cw + cg) + cw / 2, 0.6 + cw / 2
    arrow(slide, mx, top + 2.78, mx, ry, dash=True, head=False)
    arrow(slide, mx, ry, px, ry, dash=True, head=False)
    arrow(slide, px, ry, px, top + 2.8, dash=True)
    white_bg(text(slide, 4.6, ry - 0.15, 4.1, 0.3, ["Funde aus Monitor gehen zurück in Plan"], size=11,
                  color=MUTED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE))
    gy, gw, gg = 5.0, 1.93, 0.104
    for i, (g, (krit, sonst)) in enumerate(zip(GATES, GATE_SHORT)):
        x = 0.6 + i * (gw + gg)
        box(slide, x, gy, gw, 1.55, fill="FFFFFF", line=RULE, radius=0.05)
        gate_tag(slide, x + 0.3, gy + 0.22, g[0], w=0.42, h=0.27, size=10, outline=False)
        text(slide, x + 0.58, gy + 0.08, gw - 0.62, 0.3, [g[1]], size=10.5, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        text(slide, x + 0.14, gy + 0.45, gw - 0.24, 0.7, [krit], size=10)
        text(slide, x + 0.14, gy + 1.17, gw - 0.24, 0.32, [[("Sonst: ", {"bold": True}), (sonst, {})]], size=10,
             color=RED)
    source(slide, "T1–T11 = klassischer Grundschutz, T12–T16 = Szenarien aus unserem Produkt (Threat Model). "
                  "Ausnahmen an einem Gate nur befristet, begründet, vom Security Champion genehmigt.", y=6.64)


OVERVIEW_NOTES = (
    "Das ist die eine Folie für die Abgabe. Aufbau nach Günters Vorgabe auf Folie 224: wenige Massnahmen je Phase, "
    "die zu unserem Produkt passen; Gates mit Kriterium und Konsequenz; phasenübergreifende Massnahmen getrennt "
    "oben; der Bezug zum Threat Model über die T-Nummern.\n\n"
    "Lesen von links nach rechts: Plan bis Monitor sind die Phasen aus Günters DevOps-Lebenszyklus (Folie 160). "
    "Die schwarzen Marken G1 bis G6 sind die Gates; unten steht je Gate, was erfüllt sein muss und was sonst "
    "passiert. Operate und Monitor haben kein Gate, sie laufen dauernd; was Monitor findet, geht zurück in Plan.\n\n"
    "Die Szenarien T12 bis T16 landen vor allem in Code (Regeln im Backend), Operate (Hotline) und Monitor (Alarm "
    "bei neuer Adresse mit Reset). Farben der T-Marken wie im Threat Model: rot hoch, gelb mittel, grau niedrig.")


# ---- Schleifen-Folie (SDLC-Deck): acht Phasen, Gates nur mit ID und Konsequenz ----------------------------------
LOOP_PHASES = [  # Phase, zwei Massnahmen, Bedrohungen
    ("Plan", "Threat Model, Abuse Cases", "Test, Rolle je Bedrohung", "T1–T16"),
    ("Code", "Adresse nur mit Passwort", "Backend-Regeln", "T2 T8 T9 T11 T12–T16"),
    ("Build", "SAST, SCA", "Signatur, SBOM", "T8 T11"),
    ("Test", "Test je Bedrohung, Ketten", "DAST, ZAP", "T1–T16"),
    ("Release", "Signierung", "Threat Model nachziehen", "T9"),
    ("Deploy", "Schlüssel getrennt", "Cache, DB intern", "T9 T10 T11"),
    ("Operate", "Schlüssel, Patches", "Hotline ohne Adresswechsel", "T5 T9 T11 T15"),
    ("Monitor", "Alarm: Adresswechsel, Reset", "Alarm: viele Reservierungen", "T1 T10 T12 T14 T15"),
]
LOOP_CONSEQUENCE = ["kein Start in Code", "Merge blockiert", "Build schlägt fehl", "kein Release",
                    "Release verschoben", "Rollback"]


def draw_loop(slide):
    """Die eine SDLC-Folie als Schleife: oben Plan bis Test, unten Release bis Monitor, Gates mit ID und Konsequenz,
    gestrichelter Rückweg Monitor nach Plan, phasenübergreifendes Band getrennt darüber. Eckige Formen."""
    rect = MSO_SHAPE.RECTANGLE
    band = box(slide, 0.6, 1.3, 12.13, 0.42, fill=YELLOW_T, shape=rect)
    fill_tf(band.text_frame, [[("Phasenübergreifend:  ", {"bold": True}),
                               ("Security Champion  ·  Schwachstellenmanagement  ·  Training  ·  "
                                "Threat Model pflegen", {})]], size=13, anchor=MSO_ANCHOR.MIDDLE,
            margins=(0.2, 0, 0.2, 0))
    cw, x0, xr, ch, top, bot = 2.0, 0.6, 12.73, 1.7, 1.98, 4.6
    gap = (xr - x0 - 4 * cw) / 3
    colx = [x0 + i * (cw + gap) for i in range(4)]

    def phase_cell(idx, x, y):
        name, m1, m2, ids = LOOP_PHASES[idx]
        hi = idx == 0
        fg, sub = ("FFFFFF", RULE) if hi else (INK, MUTED)
        c = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(cw), Inches(ch))  # Textfeld mit Füllung und Rand
        c.fill.solid()
        c.fill.fore_color.rgb = rgb(INK if hi else PAPER_T)
        if not hi:
            c.line.color.rgb = rgb(RULE)
            c.line.width = Pt(1.0)
        fill_tf(c.text_frame, [[(name, {"font": HEAD, "bold": True, "size": 18, "color": fg})],
                               [(m1, {"color": fg})], [(m2, {"color": fg})],
                               [(ids, {"size": 11, "color": sub})]],
                size=12, margins=(0.12, 0.08, 0.1, 0.06), space_after=3)

    def tag(cx, cy, gid):
        t = gate_tag(slide, cx, cy, gid, w=0.46, h=0.28, size=11, outline=False)
        geom = t._element.spPr.prstGeom  # eckig: echtes Rechteck statt Rechteck mit Radius 0
        geom.set("prst", "rect")
        for av in list(geom):
            geom.remove(av)
        return t

    for i in range(4):
        phase_cell(i, colx[i], top)
        phase_cell(7 - i, colx[i], bot)

    def gate_block(gap_left, y, gi, direction):
        a, b, ay = gap_left + 0.04, gap_left + gap - 0.04, y + 0.3
        if direction > 0:
            arrow(slide, a, ay, b, ay, color=INK, width=2)
        else:
            arrow(slide, b, ay, a, ay, color=INK, width=2)
        tag(gap_left + gap / 2, ay, f"G{gi + 1}")
        text(slide, gap_left + 0.05, y + 0.55, gap - 0.1, 0.7, [[("→ " + LOOP_CONSEQUENCE[gi], {"bold": True,
                                                                                               "color": RED})]],
             size=11, align=PP_ALIGN.CENTER)

    for i in range(3):
        gate_block(colx[i] + cw, top, i, +1)               # G1 G2 G3
    gate_block(colx[2] + cw, bot, 4, -1)                    # Release -> Deploy: G5
    gate_block(colx[1] + cw, bot, 5, -1)                    # Deploy -> Operate: G6
    a, b, ay = colx[0] + cw + 0.04, colx[1] - 0.04, bot + 0.3
    arrow(slide, b, ay, a, ay, color=MUTED, width=1.5)      # Operate -> Monitor: kein Gate
    text(slide, colx[0] + cw + 0.05, bot + 0.55, gap - 0.1, 0.5, ["kein Gate, laufen dauernd"], size=11,
         color=MUTED, align=PP_ALIGN.CENTER)
    mid = (top + ch + bot) / 2                              # G4: senkrecht von Test nach Release
    cx3 = colx[3] + cw / 2
    arrow(slide, cx3, top + ch + 0.04, cx3, bot - 0.04, color=INK, width=2)
    tag(cx3, mid, "G4")
    text(slide, cx3 - 0.35 - 2.4, mid - 0.15, 2.4, 0.3, [[("→ " + LOOP_CONSEQUENCE[3], {"bold": True, "color": RED})]],
         size=11, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    cx0 = colx[0] + cw / 2                                  # Rückweg: gestrichelt von Monitor nach Plan
    arrow(slide, cx0, bot - 0.04, cx0, top + ch + 0.04, color=INK, width=1.75, dash=True)
    text(slide, cx0 + 0.2, mid - 0.15, 3.4, 0.3, ["Funde zurück in Plan"], size=12, color=INK, bold=True,
         anchor=MSO_ANCHOR.MIDDLE)
    text(slide, 0.6, 6.5, 12.13, 0.3, ["Ausnahme: befristet, begründet, genehmigt (Günter, Folie 212)."], size=11, color=MUTED)
