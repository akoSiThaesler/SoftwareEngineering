"""Threat-Model-Präsentation: fünf Szenarien aus unserem Produkt vorn, die elf Klassiker als Grundschutz.

Nimmt die Präsentation aus dem letzten Commit als Eingabe und ändert sie so:
- Folie 2 bekommt das neue Datenflussbild (mit Hotline) und eine Erklärung mehr.
- Neu: Überblick über T12 bis T16 und je Szenario eine Folie: so kommt es dazu, Schwäche, Priorität, Massnahme.
- Die Tabelle T1 bis T11 heisst jetzt Grundschutz; die elf Einzelfolien bleiben als ausgeblendete Reserve am Ende.
- «Womit wir leben» nachgezogen, die SDLC-Folie aus deckkit.draw_overview kommt vor «KI-Einsatz».
- «KI-Einsatz»: drei Beispiele (übernommen, verworfen, korrigiert) statt Platzhalter; Quelle: docs/threat-model/ki-notiz.md.
usage: uv run --with python-pptx python tools/build_threat_deck.py <ein.pptx> <aus.pptx> <dfd.png>
"""
import copy
import os
import sys

from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit import (BLUE, BLUE_T, GREEN, GREEN_T, GREY_T, HEAD, INK, MUTED, OVERVIEW, OVERVIEW_NOTES, PAPER_T,  # noqa: E402
                     PHASES, RED, RED_T, RULE, SEV, SEV_STYLE, SEV_WORD, YELLOW, YELLOW_T, Deck, arrow, box, fill_tf,
                     gate_tag, label_box, pills, rgb, set_title, source, text, white_bg)

SRC, OUT, DFD = sys.argv[1], sys.argv[2], sys.argv[3]


# Die SDLC-Folie. deckkit.draw_overview zeichnet die Gate-Karten nur mit Kriterium und «Sonst»; hier kommt je Karte
# «Gibt frei» dazu, «hoch» ist als CVSS >= 7.0 definiert, und die Legende nennt die Farben der T-Marken.
# (Kopie von deckkit.draw_overview, weil deckkit.py ausserhalb dieses Auftrags liegt; bei Gelegenheit dorthin zurück.)
GATE_CARDS = [  # (Gate, Übergang, Kriterium, Gibt frei, Sonst)
    ("G1", "Plan → Code", "Threat Model im Vier-Augen-Review, je Bedrohung Test und Rolle", "Security Champion",
     "Kein Start in Code"),
    ("G2", "Code → Build", "KI-Review vor der Zweitfreigabe; Secret-Scan ohne Fund", "Reviewer (zweite Person)",
     "Merge blockiert"),
    ("G3", "Build → Test", "Kein hoher Fund (CVSS\u00a0≥\u00a07.0) aus SAST und SCA", "Pipeline (Ausnahme: Security Champion)",
     "Build schlägt fehl"),
    ("G4", "Test → Release", "Sicherheitstests grün, auch Ketten; DAST ohne hohen Fund",
     "Pipeline", "Kein Release"),
    ("G5", "Release → Deploy", "Final Security Review: Schlüssel, TLS, Debug aus", "Security Champion",
     "Release verschoben"),
    ("G6", "Deploy → Operate", "Smoke-Test: an- und abmelden, zurücksetzen", "Pipeline", "Rollback"),
]


def draw_overview(slide):
    """Die eine SDLC-Folie: Phasen, Massnahmen, Gates mit Freigabe und Konsequenz, phasenübergreifendes Band, Rückweg."""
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
    gy, gw, gg, gh = 4.98, 1.93, 0.104, 1.78
    for i, (gid, trans, krit, frei, sonst) in enumerate(GATE_CARDS):
        x = 0.6 + i * (gw + gg)
        box(slide, x, gy, gw, gh, fill="FFFFFF", line=RULE, radius=0.05)
        gate_tag(slide, x + 0.3, gy + 0.2, gid, w=0.42, h=0.27, size=10, outline=False)
        text(slide, x + 0.58, gy + 0.06, gw - 0.62, 0.3, [trans], size=10.5, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        text(slide, x + 0.14, gy + 0.4, gw - 0.24, 0.5, [krit], size=10, margins=(0, 0, 0, 0))
        text(slide, x + 0.14, gy + 0.97, gw - 0.24, 0.5, [[("Gibt frei: ", {"bold": True}), (frei, {})]], size=10,
             margins=(0, 0, 0, 0))
        text(slide, x + 0.14, gy + 1.5, gw - 0.24, 0.24, [[("Sonst: ", {"bold": True}), (sonst, {})]], size=10,
             color=RED, margins=(0, 0, 0, 0))
    source(slide, "T1–T11 = Grundschutz, T12–T16 = Szenarien. Rot = Hoch, gelb = Mittel (Priorität). «Hoch» an G3 und "
                  "G4 = CVSS ≥ 7.0. Ausnahmen nur befristet, begründet, vom Security Champion.", y=6.82)
prs = Presentation(SRC)
deck = Deck(prs)
deck.rename_footer("Lagerraum Box-Check", "Abteil-Check")
old = list(prs.slides)
assert len(old) == 16, f"Erwartet 16 Folien aus dem letzten Commit, gefunden {len(old)}"
s_title, s_dfd, s_table = old[0], old[1], old[2]
s_classic = old[3:14]
s_live, s_ki = old[14], old[15]
assert s_live.shapes.title is None or True
assert "Womit wir leben" in s_live.shapes[0].text_frame.text and "KI-Einsatz" in s_ki.shapes[0].text_frame.text

SCENARIOS = [
    dict(id="T12", title="Neue Adresse, dann Übernahme", stride="S, T · Spoofing, Tampering", wo="Pfeil 1, dann 3",
         who="Wer: jemand, der kurz an Julias offenes Konto kommt",
         chain=[("Ausgangslage", "Julia prüft am geteilten PC im Pausenraum ihre Reservierung und schliesst nur "
                                 "den Tab. Das Token gilt noch."),
                ("Schritt 1", "Ein Kollege öffnet den Browser und ändert unter «Kontakt ändern» die E-Mail auf "
                              "seine Adresse."),
                ("Schritt 2", "Er fordert «Passwort vergessen» an. Der Link geht an die neue Adresse."),
                ("Folge", "Julia ist dauerhaft ausgesperrt. Bestätigungen und Stornos gehen an ihn.")],
         weak=(1, "Schwäche: Adresse ändern geht ohne Passwort und ohne Mail"),
         wa=("Mittel", "Hoch"),
         prio="Wahrscheinlichkeit Mittel: braucht ein offenes Token (T4 oder T7). Auswirkung Hoch: Die Übernahme "
              "ist dauerhaft, und Julia kann sie nicht selbst rückgängig machen. Rang 3, gleichrangig mit T5, T15 "
              "und T16.",
         measures=["Adresse ändern nur mit Passwort.",
                   "Die alte Adresse bekommt eine Mail mit «Das war ich nicht». Der Link sperrt das Konto und holt "
                   "die alte Adresse zurück.",
                   "48 Stunden nach einem Adresswechsel geht kein Reset an die neue Adresse."],
         stop=1,
         notes="T12 zeigt, warum Login mehr ist als das Passwort. Zwei Klassiker, die einzeln Mittel sind (T4, "
               "T7), werden zusammen zur dauerhaften Übernahme. Darum Hoch: Wahrscheinlichkeit Mittel mal "
               "Auswirkung Hoch gibt 6 Punkte, und ab 6 ist die Stufe Hoch.\n\nSo kommt es dazu: Julia schaut in der Mittagspause am "
               "geteilten Rechner nach ihrer Reservierung und schliesst nur den Tab (T4). Das Token gilt noch bis zu "
               "15 Minuten. Ein Kollege öffnet den Browser, ist in ihrem Konto und ändert die E-Mail. Danach "
               "«Passwort vergessen»: Der Link kommt zu ihm.\n\nDie Schwäche ist nicht das Token, sondern dass eine "
               "heikle Änderung ohne Passwort geht und die alte Adresse nichts davon erfährt.\n\nDie App stoppt das "
               "bei Schritt 1. Selbst wenn es durchgeht, holt der Link an die alte Adresse das Konto zurück."),
    dict(id="T13", title="Fremde Reservierung ins eigene Konto", stride="E, I · Elevation, Disclosure",
         wo="Pfeil 2, Datenbank", who="Wer: jemand aus Julias Umfeld, zum Beispiel aus der Helfergruppe",
         chain=[("Ausgangslage", "Julia reserviert ohne Konto und schickt die Bestätigung per «Reservierung "
                                 "teilen» in die Gruppe ihrer Umzugshelfer."),
                ("Schritt 1", "Jemand aus der Gruppe legt ein eigenes Konto an und wählt «Reservierung "
                              "hinzufügen»."),
                ("Schritt 2", "Er gibt Julias Reservierungsnummer und ihre E-Mail ein. Beides passt."),
                ("Folge", "Die Reservierung liegt in seinem Konto. Er sieht Umzugstag und Adresse und kann "
                          "stornieren.")],
         weak=(2, "Schwäche: Nummer und E-Mail gelten als Beweis"),
         wa=("Mittel", "Mittel"),
         prio="Wahrscheinlichkeit Mittel: braucht die geteilte Nachricht und Julias E-Mail, nicht automatisierbar. "
              "Auswirkung Mittel: begrenzt auf eine Reservierung; Umzugstag und Adresse kennt ein Umzugshelfer meist "
              "ohnehin, und er sucht Julia nicht gezielt (dritte Hoch-Regel greift nicht).",
         measures=["Hinzufügen, Ansehen, Ändern und Stornieren ohne Konto nur per Link an die E-Mail der Reservierung (einmal, 15 Minuten). Nummer und E-Mail allein genügen nie.",
                   "«Teilen» schickt einen Nur-Lesen-Link ohne Nummer und Adresse.",
                   "Julia bekommt eine Mail, sobald ihre Reservierung einem Konto zugeordnet wird."],
         stop=2,
         notes="T13 entsteht nur, weil unsere App zwei Wege hat: reservieren ohne Konto und die Reservierung später "
               "ins Konto holen.\n\nSo kommt es dazu: «Reservierung teilen» schickt heute im Prototyp einen Text "
               "mit der Reservierungsnummer. Julia schickt ihn in die WhatsApp-Gruppe ihrer Helfer. Ihre E-Mail "
               "kennt dort jeder. Mehr braucht man heute nicht, um die Reservierung ins eigene Konto zu holen.\n\n"
               "Abgrenzung zu T3: Dort legt jemand ein Konto auf Julias Adresse an; das verhindert die Bestätigung "
               "der Adresse. Hier benutzt er sein eigenes, sauber bestätigtes Konto.\n\nDie App stoppt bei Schritt 2: "
               "Hinzufügen geht nur mit einem Link, der an Julias Adresse geht. Dasselbe gilt für Ansehen, Ändern und "
               "Stornieren ohne Konto: Die Nummer ist kein Geheimnis und weist nur bei der Schlüsselübergabe oder an der "
               "Hotline aus."),
    dict(id="T14", title="Abteile horten", stride="D · Denial of Service", wo="Pfeil 2, Datenbank",
         who="Wer: ein Konkurrent, oder jemand, der Abteile teurer weitervermittelt",
         chain=[("Ausgangslage", "Ende Monat ist Umzugszeit, XL-Abteile sind knapp. Reservieren ist kostenlos und "
                                 "unverbindlich."),
                ("Schritt 1", "Ein Skript legt mit Wegwerf-Adressen 30 Konten an und bestätigt sie automatisch."),
                ("Schritt 2", "Es reserviert alle freien XL-Abteile für den 30. und 31. und storniert am Vortag."),
                ("Folge", "Julia findet zum Umzug kein Abteil. Der Standort verliert die Mieten dieser Woche.")],
         weak=(2, "Schwäche: keine Grenze, Reservieren kostet nichts"),
         wa=("Hoch", "Hoch"),
         prio="Geht aus dem Internet, ohne Vorwissen und automatisch. Trifft nicht ein Konto, sondern alle "
              "Kundinnen des Standorts in der wichtigsten Woche.",
         measures=["Höchstens 2 offene Reservierungen je Konto, je Gerät und je IP.",
                   "Wegwerf-Adressen ablehnen. Knappe Grössen gelten ohne Bestätigung nur bis 72 Stunden vor "
                   "Beginn.",
                   "Alarm, wenn sich Reservierungen und Stornos aus einer Quelle häufen."],
         stop=2,
         notes="T14 ist kein klassischer Login-Angriff, er geht über die Konten: Ein Konto kostet nur eine E-Mail, "
               "und mit jedem Konto kann man kostenlos reservieren.\n\nSo kommt es dazu: Am Monatsende ziehen viele "
               "um. Wer den Markt kennt, sieht, dass Reservieren unverbindlich ist. Ein Skript genügt.\n\nDarum Hoch: "
               "aus dem Internet, ohne Vorwissen, automatisch, und es trifft alle Kundinnen des Standorts.\n\nDie App "
               "stoppt bei Schritt 2 mit einer Grenze je Konto, Gerät und IP. Die Frist von 72 Stunden sorgt dafür, "
               "dass gehortete Abteile rechtzeitig wieder frei werden."),
    dict(id="T15", title="Die Hotline hilft dem Falschen", stride="S, R · Spoofing, Repudiation",
         wo="Pfeil 11, Hotline", who="Wer: jemand, der Julias Namen und Reservierungsnummer kennt",
         chain=[("Ausgangslage", "Die Hotline-Nummer steht auf jeder Bestätigung. Name und Nummer stehen in der "
                                 "geteilten Nachricht."),
                ("Schritt 1", "Er ruft an: «Ich komme nicht mehr in mein Postfach. Bitte ändern Sie meine "
                              "E-Mail.»"),
                ("Schritt 2", "Name und Nummer stimmen. Die Mitarbeiterin ändert die Adresse im Support-Tool."),
                ("Folge", "Weiter wie T12: Konto übernommen. Später kann niemand belegen, wer was geändert hat.")],
         weak=(2, "Schwäche: Die Hotline prüft Wissen, das auch andere haben"),
         wa=("Mittel", "Hoch"),
         prio="Wahrscheinlichkeit Mittel: braucht Namen und Nummer, nicht automatisierbar, ein Konto pro Anruf. "
              "Auswirkung Hoch: gleiches Endergebnis wie T12, dauerhaft. Ohne Log klären wir den Fall nicht auf.",
         measures=["Das Support-Tool kann keine Adresse ändern. Die Hotline schickt nur einen Code an die Adresse "
                   "im Konto.",
                   "Jede Aktion im Support-Tool steht mit Mitarbeiter-ID im Audit-Log; Julia bekommt eine Mail.",
                   "Schulung: Die Reservierungsnummer ist kein Ausweis."],
         stop=2,
         notes="T15 ist der Sonderfall Support aus Günters Folie 171: Wer kommt ausser Julia an das Konto? Die "
               "Hotline. Sie steht darum als eigene Trust Boundary im Bild, mit Pfeil 11.\n\nSo kommt es dazu: Die "
               "Telefonnummer steht auf jeder Bestätigung, und Name plus Reservierungsnummer kennt jeder, der die "
               "geteilte Nachricht gesehen hat.\n\nZwei STRIDE-Kategorien: Spoofing, weil sich jemand am Telefon "
               "als Julia ausgibt, und Repudiation, weil ohne Log niemand belegen kann, wer die Adresse geändert "
               "hat.\n\nDie App stoppt bei Schritt 2: Das Support-Tool hat das Recht gar nicht. Das ist technisch, "
               "die Schulung ist die organisatorische Hälfte."),
    dict(id="T16", title="Der Ex kennt das Passwort", stride="S, I · Spoofing, Disclosure", wo="Pfeil 1, 2",
         who="Wer: der Ex-Partner, aus dem gemeinsamen Haushalt",
         chain=[("Ausgangslage", "Julia zieht nach einer Trennung aus. Ihr Ex kennt das Passwort, es war auch das "
                                 "fürs gemeinsame Streaming."),
                ("Schritt 1", "Er meldet sich auf seinem Handy an. Für die App ist das eine ganz normale "
                              "Anmeldung."),
                ("Schritt 2", "Im Konto sieht er die Rechnungsadresse, also ihre neue Wohnung, und den Umzugstag."),
                ("Folge", "Er weiss, wohin sie zieht, und kann die Box am Vortag stornieren.")],
         weak=(1, "Schwäche: neues Gerät bleibt unbemerkt, Adresse sichtbar"),
         wa=("Mittel", "Hoch"),
         prio="Wahrscheinlichkeit Mittel: braucht das Passwort und trifft ein Konto. Auswirkung Hoch: Die Folge: "
              "Jemand, der Julia kennt und sie gezielt sucht, erfährt Wohnort und Umzugstermin, und was er gesehen hat, lässt sich nicht zurücknehmen. Darum entfernen wir "
              "die Adresse ganz, statt sie nur zu schützen.",
         measures=["Die neue Wohnadresse fragen wir erst bei Mietbeginn ab, vorher speichern wir sie nicht.",
                   "Mail bei Anmeldung auf einem neuen Gerät, mit «Das war ich nicht» und «überall abmelden».",
                   "Ein Storno kann Julia 48 Stunden lang rückgängig machen (wie T5)."],
         stop=2,
         notes="T16 kommt aus der Lage unserer Persona: Julia zieht um, und ein Umzug hat oft einen Grund. Mit dem "
               "richtigen Passwort ist der Angreifer für jede App einfach Julia. Kein Fehlversuch, kein Alarm.\n\n"
               "So kommt es dazu: geteilter Haushalt, geteiltes Passwort. Er meldet sich an und sieht im Konto die "
               "Rechnungsadresse, also ihre neue Wohnung.\n\nDie Massnahme ist eine der vier Arten aus Günters "
               "Folie 180: Eliminieren. Wir brauchen die neue Adresse vor Mietbeginn nicht, also fragen wir sie "
               "nicht ab. Was nicht da ist, kann nicht verraten werden. Dazu kommt die Mail bei einem neuen Gerät, "
               "damit Julia es merkt."),
]


def set_paras(shape, texts):
    """Ersetzt die Absätze eines Textfelds; Format (Aufzählung, Schrift) kommt vom ersten Absatz."""
    tf = shape.text_frame
    ps = tf._txBody.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}p")
    tmpl = copy.deepcopy(ps[0])
    for p in ps:
        tf._txBody.remove(p)
    for t in texts:
        p = copy.deepcopy(tmpl)
        runs = p.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}r")
        for r in runs[1:]:
            p.remove(r)
        runs[0].find("{http://schemas.openxmlformats.org/drawingml/2006/main}t").text = t
        tf._txBody.append(p)


# ---------------------------------------------------------------- Folie 2: neues Datenflussbild, Erklärungen
pic = next(sh for sh in s_dfd.shapes if sh.shape_type == 13)
px, py, pw, ph = pic.left, pic.top, pic.width, pic.height
pic._element.getparent().remove(pic._element)
s_dfd.shapes.add_picture(DFD, px, py, pw, ph)
for sh in [sh for sh in s_dfd.shapes if sh.shape_type == 17]:
    sh._element.getparent().remove(sh._element)
entries = [
    ("Konto-Dienst", "Legt Konten an, prüft das Passwort, gibt ein Token aus (15 Minuten), ändert Kontaktdaten, "
                     "setzt Passwörter zurück.", BLUE),
    ("Reservierungs-Dienst", "Reserviert, ändert, storniert; mit Token oder ohne Konto. Prüft das Token selbst und "
                             "schaut in der Sperrliste nach.", BLUE),
    ("Cache", "Zählt Fehlversuche und hält die Sperrliste. Keine Kopien aus der Datenbank.", BLUE),
    ("E-Mail-Dienst", "Fremder Anbieter. Verschickt die Links zum Bestätigen und zum Zurücksetzen.", BLUE),
    ("Hotline", "Hilft Anrufern über ein Support-Tool. Auch Menschen kommen ans Konto, nicht nur Julia.", BLUE),
    ("Rot gestrichelt", "Trust Boundary: Hier wechselt, wer die Kontrolle hat.", RED),
]
for i, (head, body, col) in enumerate(entries):
    y = 1.4 + i * 0.9
    text(s_dfd, 6.31, y, 6.42, 0.32, [head], size=17, font=HEAD, bold=True, color=col)
    text(s_dfd, 6.31, y + 0.33, 6.42, 0.55, [body], size=13)
s_dfd.notes_slide.notes_text_frame.text = (
    "Das Bild zeigt die fertige App, nur den Teil Konto und Login. Neu gegenüber der ersten Fassung: die Hotline "
    "rechts unten mit Pfeil 11. Sie ist eine eigene Trust Boundary, weil dort Menschen für Anrufer am Konto "
    "arbeiten.\n\nDie gelben Marken zeigen, wo eine Bedrohung ansetzt. T1 bis T11 sind der Grundschutz, T12 bis "
    "T16 die Szenarien aus unserem Produkt.")

# ---------------------------------------------------------------- Folie 3 wird Grundschutz
set_title(s_table, "Grundschutz: elf klassische Bedrohungen")
s_table.notes_slide.notes_text_frame.text = (
    "Das sind die Bedrohungen, die jeder Login hat. Wir haben sie, aber sie sind nicht der Schwerpunkt. Jede hat "
    "eine Massnahme, und in der Reserve am Ende liegt zu jeder eine eigene Folie mit Vorher-Nachher-Bild.\n\n"
    "Wichtig für die Szenarien: Mehrere davon sind Bausteine einer Kette. T4 und T7 liefern das offene Token für "
    "T12.\n\n"
    "T9/T11 gleiche Stufe wie T4, andere Gründe (siehe index.md): T4 braucht nur das Gerät und trifft eine "
    "umkehrbare Reservierung; T9 und T11 brauchen vorher einen Einbruch, richten dann aber alles an.\n\n"
    "T5 ist Hoch: Wahrscheinlichkeit Mittel (braucht das Postfach), Auswirkung Hoch (die Übernahme ist dauerhaft).")

A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def set_run_text(shape_or_cell, txt):
    """Ersetzt den Text des ersten Laufs im ersten Absatz; Format bleibt."""
    tf = shape_or_cell.text_frame
    runs = tf.paragraphs[0].runs
    runs[0].text = txt
    for r in runs[1:]:
        r.text = ""


def set_level_look(el_fill_owner, text_owner, sev):
    """Stufen-Farbe (Füllung und Schriftfarbe) wie deckkit.SEV_STYLE."""
    bg, fg = SEV_STYLE[sev]
    el_fill_owner.fill.solid()
    el_fill_owner.fill.fore_color.rgb = rgb(bg)
    r = text_owner.text_frame.paragraphs[0].runs[0]
    r.text = SEV_WORD[sev]
    r.font.color.rgb = rgb(fg)


tbl_g = next(sh for sh in s_table.shapes if sh.has_table).table
assert tbl_g.cell(5, 0).text == "T5" and tbl_g.cell(10, 0).text == "T10"
set_level_look(tbl_g.cell(5, 4), tbl_g.cell(5, 4), SEV["T5"])
set_run_text(tbl_g.cell(10, 5), "Ohne Cache oder Startmarker lehnt der Reservierungs-Dienst jede Anfrage mit Token ab "
                                "(fail closed); alle melden sich neu an")
tbl_g.columns[3].width -= Inches(0.9)  # die T10-Zeile braucht zwei Zeilen; Breite von «Was passiert» nach rechts
tbl_g.columns[5].width += Inches(0.9)
for sh in s_table.shapes:  # Legenden unter der Tabelle etwas tiefer
    if sh.has_text_frame and sh.name in ("Text 1", "Text 2"):
        sh.top += Inches(0.12)
legend = next(sh for sh in s_table.shapes if sh.has_text_frame and sh.text_frame.text.startswith("Hoch: aus dem Internet"))
set_run_text(legend, "Stufe = Wahrscheinlichkeit × Auswirkung, je Niedrig 1, Mittel 2, Hoch 3: ab 6 Hoch, 3 bis 5 "
                     "Mittel, bis 2 Niedrig. Auswirkung Niedrig bleibt Niedrig.")

# Reserve-Folien T5 und T10: Stufe und Mass nachziehen
s_t5, s_t10 = s_classic[4], s_classic[9]
assert "T5" in s_t5.shapes[0].text_frame.text and "T10" in s_t10.shapes[0].text_frame.text
pill = next(sh for sh in s_t5.shapes if sh.name == "Stufe")
set_level_look(pill, pill, SEV["T5"])
warum = next(sh for sh in s_t5.shapes if sh.name == "Text 6")
assert warum.text_frame.text.startswith("Warum mittel")
set_run_text(warum, "Warum hoch: W Mittel × A Hoch. Braucht das Postfach; die Übernahme ist dauerhaft.")
fix = next(sh for sh in s_t10.shapes if sh.name == "Text 9")
assert "Ansehen bleibt möglich" in fix.text_frame.text
set_run_text(fix, "Ohne Cache oder Startmarker lehnt der Reservierungs-Dienst jede Anfrage mit Token ab (fail closed). "
                  "Kommt der Cache leer zurück, gelten alle älteren Token nicht mehr: Alle melden sich einmal neu an.")

# ---------------------------------------------------------------- neu: Überblick Szenarien
s_over = deck.new_slide("Fünf Szenarien, die es nur bei uns gibt", notes=(
    "Die Klassiker T1 bis T11 schützen jeden Login. Diese fünf entstehen erst durch Funktionen unseres Produkts: "
    "Kontaktdaten ändern, reservieren ohne Konto und teilen, kostenlos reservieren, die Hotline und die Lage "
    "unserer Persona, die umzieht.\n\n"
    "Jedes Szenario folgt Günters Satz von Folie 177: Wer kann was an welchem Fluss tun, weil welche Schwäche "
    "besteht, und erreicht damit welche Auswirkung?\n\n"
    "Stufe und Reihenfolge stehen in index.md. Stufe: Wahrscheinlichkeit mal Auswirkung, Niedrig 1, Mittel 2, Hoch "
    "3, ab 6 Hoch. T14 steht zuerst: Hoch mal Hoch, 9 Punkte, aus dem Internet und automatisch. T12, T15 und T16 "
    "haben Mittel mal Hoch, 6 Punkte, und sind Hoch; sie stehen gleichrangig hinter T14, weil die Folge dauerhaft "
    "ist oder jemand, der Julia gezielt sucht, Wohnort oder Umzugstermin erfährt. T13 ist Mittel mal Mittel, 4 Punkte, und damit Mittel.\n\n"
    "Die ganze Reihenfolge aller 16: Hoch: T14, T8, dann gleichrangig T5, T12, T15, T16, dann T1, T2. Mittel: T3 "
    "und T7, T13 und T4, T10, T11, T9. Niedrig: T6."))
text(s_over, 0.6, 1.3, 12.1, 0.6, ["Die Klassiker schützen jeden Login. Diese fünf entstehen erst durch Funktionen "
                                   "unseres Produkts, und oft durch zwei harmlose Schritte hintereinander."],
     size=15, color=MUTED)
cols = [("Nr.", 0.6), ("Wo", 1.45), ("STRIDE", 0.85), ("Was passiert", 4.6), ("Stufe", 0.95),
        ("So fängt die App es ab", 3.65)]
rows_data = [
    ("T12", "Pfeil 1, dann 3", "S, T", "Mit einem offenen Token die E-Mail ändern, dann «Passwort vergessen»: "
                                       "Julia ist ausgesperrt.", "Adresse nur mit Passwort; Mail an die alte Adresse"),
    ("T13", "Pfeil 2", "E, I", "Mit Nummer und E-Mail aus der geteilten Nachricht Julias Reservierung ins eigene "
                               "Konto holen.", "Hinzufügen nur per Link an Julias Adresse"),
    ("T14", "Pfeil 2", "D", "Mit Wegwerf-Konten alle knappen Abteile zum Monatsende reservieren, am Vortag "
                            "stornieren.", "Höchstens 2 offene Reservierungen; Frist 72 h"),
    ("T15", "Pfeil 11", "S, R", "Mit Name und Nummer die Hotline bitten, die E-Mail zu ändern.",
     "Support-Tool ändert keine Adresse; Audit-Log"),
    ("T16", "Pfeil 1, 2", "S, I", "Der Ex kennt das Passwort, meldet sich an und sieht die neue Wohnadresse.",
     "Adresse erst bei Mietbeginn; Mail bei neuem Gerät"),
]
tshape = s_over.shapes.add_table(len(rows_data) + 1, len(cols), Inches(0.6), Inches(2.05), Inches(12.1),
                                 Inches(0.45 + 0.72 * len(rows_data)))
tbl = tshape.table
tblPr = tbl._tbl.tblPr
for attr in ("bandRow", "firstRow"):
    tblPr.set(attr, "0")
for j, (h, w) in enumerate(cols):
    tbl.columns[j].width = Inches(w)
tbl.rows[0].height = Inches(0.45)


def cell(c, txt, fill, color=INK, bold=False, size=12, align=None):
    c.fill.solid()
    c.fill.fore_color.rgb = rgb(fill)
    c.margin_left = c.margin_right = Inches(0.08)
    c.margin_top = c.margin_bottom = Inches(0.04)
    c.vertical_anchor = MSO_ANCHOR.MIDDLE
    c.text_frame.clear()
    fill_tf(c.text_frame, [txt], size=size, color=color, bold=bold, align=align,
            margins=(0.08, 0.04, 0.08, 0.04), anchor=MSO_ANCHOR.MIDDLE)


for j, (h, _) in enumerate(cols):
    cell(tbl.cell(0, j), h, INK, color="FFFFFF", bold=True, size=12)
for i, (tid, wo, stride, was, mass) in enumerate(rows_data, start=1):
    tbl.rows[i].height = Inches(0.72)
    bg = "FFFFFF" if i % 2 else PAPER_T
    sev_bg, sev_fg = SEV_STYLE[SEV[tid]]
    cell(tbl.cell(i, 0), tid, bg, bold=True)
    cell(tbl.cell(i, 1), wo, bg, size=11.5)
    cell(tbl.cell(i, 2), stride, bg, bold=True, color=BLUE)
    cell(tbl.cell(i, 3), was, bg, size=12)
    cell(tbl.cell(i, 4), SEV_WORD[SEV[tid]], sev_bg, color=sev_fg, bold=True, align=PP_ALIGN.CENTER)
    cell(tbl.cell(i, 5), mass, bg, size=11.5)
text(s_over, 0.6, 6.25, 12.1, 0.55, [[("Reihenfolge: ", {"bold": True}),
                                      ("T14 zuerst (Hoch × Hoch: Internet, automatisch). Dann gleichrangig T12, T15, "
                                       "T16 (Mittel × Hoch, dauerhaft oder verrät Wohnort und Umzugstermin). T13 ist Mittel.", {})]],
     size=12.5,
     color=MUTED)

# ---------------------------------------------------------------- neu: je Szenario eine Folie
scen_slides = []
for d in SCENARIOS:
    s = deck.new_slide(f"{d['id']}  {d['title']}", d["notes"])
    scen_slides.append(s)
    sev = SEV[d["id"]]
    sbg, sfg = SEV_STYLE[sev]
    label_box(s, 0.6, 1.35, 1.1, 0.38, [[(SEV_WORD[sev], {"bold": True})]], sbg, radius=0.21, size=13, color=sfg)
    label_box(s, 1.85, 1.35, 3.0, 0.38, [[(d["stride"], {"bold": True})]], BLUE_T, radius=0.21, size=13,
              color=BLUE)
    label_box(s, 5.0, 1.35, 1.9, 0.38, [[(d["wo"], {"bold": True})]], GREY_T, radius=0.21, size=13, color=INK)
    text(s, 7.1, 1.35, 5.6, 0.38, [d["who"]], size=13, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.6, 1.98, 6.0, 0.4, ["So kommt es dazu"], size=20, font=HEAD, bold=True, color=RED)
    cw, cg, cy, chh = 2.83, 0.26, 2.45, 1.5
    for i, (h, t) in enumerate(d["chain"]):
        x = 0.6 + i * (cw + cg)
        last = i == 3
        b = box(s, x, cy, cw, chh, fill=RED_T if last else PAPER_T, radius=0.06,
                line=GREEN if i == d["stop"] else None, line_w=2.25)
        fill_tf(b.text_frame, [[(h, {"bold": True, "size": 13, "color": RED if last else INK})], t], size=12.5,
                margins=(0.16, 0.12, 0.14, 0.08), space_after=3)
        if i < 3:
            arrow(s, x + cw + 0.02, cy + chh / 2, x + cw + cg - 0.02, cy + chh / 2, color=RED)
        if i == d["stop"]:
            label_box(s, x + cw - 1.62, cy - 0.17, 1.5, 0.3, [[("App stoppt hier", {"bold": True})]], GREEN,
                      radius=0.25, size=10.5, color="FFFFFF")
        if i == d["weak"][0]:
            arrow(s, x + cw / 2, cy + chh + 0.02, x + cw / 2, cy + chh + 0.16, color=INK, width=1.25, head=False)
            label_box(s, x, cy + chh + 0.16, cw, 0.52, [[(d["weak"][1], {"bold": True})]], YELLOW,
                      radius=0.15, size=11, color=INK, margins=(0.1, 0.03, 0.1, 0.03))
    by = 4.75
    b = box(s, 0.6, by, 5.0, 1.97, fill=PAPER_T, radius=0.05)
    fill_tf(b.text_frame, [[(f"Warum {SEV_WORD[sev]}: W {d['wa'][0]} × A {d['wa'][1]}", {"font": HEAD, "bold": True, "size": 18,
                                                              "color": RED if sev == "H" else INK})], d["prio"]],
            size=13.5, margins=(0.22, 0.15, 0.22, 0.1), space_after=4)
    b = box(s, 5.8, by, 6.9, 1.97, fill=BLUE_T, radius=0.05)
    fill_tf(b.text_frame, [[("So fängt es die App ab", {"font": HEAD, "bold": True, "size": 18, "color": GREEN})]]
            + [[("•\t" + m, {})] for m in d["measures"]], size=13.5, margins=(0.22, 0.15, 0.22, 0.1),
            space_after=3)
    for p in b.text_frame.paragraphs[1:]:  # hängender Einzug, damit Folgezeilen unter dem Text stehen
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(0.22)))
        pPr.set("indent", str(-Inches(0.22)))

# ---------------------------------------------------------------- «Womit wir leben» nachziehen
bodies = [sh for sh in s_live.shapes if sh.has_text_frame and len(sh.text_frame.paragraphs) > 1]
assert len(bodies) == 2, f"Womit wir leben: {len(bodies)} Listen statt 2"
left, right = sorted(bodies, key=lambda sh: sh.left)
set_paras(left, [
    "Zugriff auf Julias Postfach (T5, Hoch): liegt nicht bei uns. Wir machen den Schaden kleiner (Storno rückgängig) und die Übernahme bemerkbar (Mail, Banner).",
    "Wer das Passwort kennt, ist für uns Julia (T16). Wir machen es bemerkbar, verhindern können wir es nicht.",
    "Die Hotline kann sich täuschen lassen (T15). Darum darf sie wenig: nur einen Code schicken.",
    "Horten mit echten Konten und vielen Adressen (T14): Spielraum bleibt, die Obergrenze je Grösse hilft.",
    "Schadsoftware auf Julias Gerät.",
])
set_paras(right, [
    "Zuerst die Regeln aus den Szenarien: T14 (Hoch), dann T12.",
    "Erste Version: ein Backend, eine Sitzung statt Token, kein Cache. Dann entfallen T7 bis T10.",
    "Token und Cache kommen dazu, sobald Konto und Reservierung getrennt laufen.",
    "Offen: Bleibt die Box nach einem Storno wirklich 48 Stunden frei?",
])
for sh in (left, right):
    for p in sh.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(15)

# ---------------------------------------------------------------- KI-Einsatz: statt Platzhalter drei Beispiele
ki_ph = [sh for sh in s_ki.shapes if sh.name == "Platzhalter KI-Einsatz"]
ki_line = [sh for sh in s_ki.shapes if sh.has_text_frame and sh.text_frame.text.startswith("Die Diagramme und Screenshots")]
assert len(ki_ph) == 1 and len(ki_line) == 1, "KI-Folie: Aufbau der Vorlage hat sich geändert"
ki_ph[0]._element.getparent().remove(ki_ph[0]._element)
ki_line[0].text_frame.paragraphs[0].runs[0].text = ("Threat Model, Diagramme und Folien entstanden als Entwurf mit KI (Claude). "
                                                    "Die Entscheidungen hat Julian getroffen.")
for r in ki_line[0].text_frame.paragraphs[0].runs[1:]:
    r.text = ""
KI_TILES = [
    ("Übernommen", GREEN, GREEN_T,
     ["Die Szenarien T12 bis T16.", "Günter wollte keine reinen Klassiker. Die KI schlug Szenarien vor, Julian wählte "
      "T12 bis T16 aus (7.12.). Aus T15 kam die Hotline als neuer Akteur ins Diagramm."]),
    ("Verworfen", RED, RED_T,
     ["Login über Google oder Apple.", "Der Anbieter erführe, wer bei uns Lagerraum mietet; bei einem Ausfall käme "
      "Julia nicht hinein; die Wiederherstellung bliebe unsere Aufgabe. Entscheidung von Julian: optionaler zweiter "
      "Faktor, für den Support Pflicht."]),
    ("Korrigiert", BLUE, BLUE_T,
     ["T10, Cache-Ausfall.", "«Ältere Token gelten nicht mehr» hatte keinen Mechanismus. Jetzt trägt der Cache einen "
      "Startmarker; fehlt er, lehnt der Reservierungs-Dienst alles mit Token ab. Den Mechanismus hat die KI "
      "vorgeschlagen, unabhängig geprüft ist er nicht."]),
]
for i, (head, col, tint, paras) in enumerate(KI_TILES):
    b = box(s_ki, 0.6 + i * 4.1, 2.45, 3.9, 2.9, fill=tint, radius=0.04)
    fill_tf(b.text_frame, [[(head, {"font": HEAD, "bold": True, "size": 20, "color": col})],
                           [(paras[0], {"font": HEAD, "bold": True, "size": 14})], paras[1]],
            size=13.5, margins=(0.25, 0.2, 0.25, 0.12), space_after=8)
text(s_ki, 0.6, 5.6, 12.1, 0.55, ["Je Beispiel steht mehr in der KI-Notiz. «[Gruppe bestätigen: Prüfung im Team, KI-Einsatz der "
                                   "anderen Mitglieder]»"], size=12, color=MUTED)
s_ki.notes_slide.notes_text_frame.text = (
    "Günters Frage: wofür KI, was übernommen, verworfen, korrigiert. Je ein Beispiel.\n\n"
    "Übernommen: die fünf Szenarien. Die KI hat sie vorgeschlagen, Julian hat ausgewählt.\n"
    "Verworfen: der Login über einen Identity Provider, aus drei Gründen: Datenschutz, Abhängigkeit, Wiederherstellung.\n"
    "Korrigiert: T10. Der Entwurf behauptete etwas ohne Mechanismus; das Review hat es gefunden.\n\n"
    "Wichtig: Eine KI, die eine KI prüft, ist keine unabhängige Prüfung. Alles Weitere steht in der KI-Notiz.")

# ---------------------------------------------------------------- SDLC-Folie
s_sdlc = deck.new_slide("SDLC: Massnahmen je Phase und Security Gates", OVERVIEW_NOTES)
draw_overview(s_sdlc)

# ---------------------------------------------------------------- Reihenfolge, Reserve ausblenden
for s in s_classic:
    s._element.set("show", "0")
deck.order([s_title, s_dfd, s_over, *scen_slides, s_table, s_live, s_sdlc, s_ki, *s_classic])
prs.core_properties.title = prs.core_properties.title.replace("Box-Check", "Abteil-Check")
prs.save(OUT)
print("wrote", OUT, "slides:", len(prs.slides), "hidden:", sum(1 for s in prs.slides if s._element.get("show") == "0"))
