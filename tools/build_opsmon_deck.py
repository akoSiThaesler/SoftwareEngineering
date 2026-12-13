"""Kurzvortrag Operate und Monitor: Sicherheitsmassnahmen im Betrieb, allgemein (nicht nur für unsere App).

Quelle ist Günters Foliensatz V4: Operate 215, Monitor 216, KI-Log-Analyse 217, RASP 218, Schwachstellenmanagement
219-222, A09 Logging 136-140, A03 Prävention 88, CRA 12, NIS2 14. Was nicht von dort kommt, sagen die Notizen.
Aussehen, Master und Schriften aus der Threat-Model-Präsentation; alle Folien sind bearbeitbare Formen.
usage: uv run --with python-pptx python tools/build_opsmon_deck.py <vorlage.pptx> <ausgabe.pptx>
"""
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit import (BLUE, BLUE_T, GREEN, GREEN_T, HEAD, INK, MUTED, PAPER_T, RED, RED_T, RULE,  # noqa: E402
                     YELLOW, YELLOW_T, Deck, arrow, box, fill_tf, label_box, phase_strip, source, text)

SRC, OUT = sys.argv[1], sys.argv[2]
prs = Presentation(SRC)
deck = Deck(prs)
deck.drop_all()
deck.rename_footer("Threat Model", "Operate und Monitor")
MONO = "Consolas"


def hang(tf, first=0, indent=0.2):
    """Hängender Einzug ab Absatz first, damit Folgezeilen unter dem Text stehen und nicht unter dem Punkt."""
    for p in tf.paragraphs[first:]:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(indent)))
        pPr.set("indent", str(-Inches(indent)))


def bullets(items, bold_lead=True):
    """items: str oder (fett, rest)."""
    out = []
    for it in items:
        if isinstance(it, tuple):
            out.append([("•\t", {}), (it[0], {"bold": bold_lead}), (it[1], {})])
        else:
            out.append([("•\t" + it, {})])
    return out


def column(s, x, y, w, h, head, sub, items, accent=INK, size=15.5):
    hb = box(s, x, y, w, 0.78, fill=accent, shape=MSO_SHAPE.RECTANGLE)
    fill_tf(hb.text_frame, [[(head, {"font": HEAD, "bold": True, "size": 19, "color": "FFFFFF"})],
                            [(sub, {"size": 12, "color": "E6E9ED"})]], margins=(0.2, 0.08, 0.15, 0.05),
            anchor=MSO_ANCHOR.MIDDLE)
    b = box(s, x, y + 0.78, w, h - 0.78, fill=PAPER_T, shape=MSO_SHAPE.RECTANGLE)
    fill_tf(b.text_frame, bullets(items), size=size, margins=(0.2, 0.16, 0.18, 0.1), space_after=7)
    hang(b.text_frame)
    return b


def tile(s, x, y, w, h, head, body, fill=PAPER_T, head_color=INK, size=13):
    b = box(s, x, y, w, h, fill=fill, radius=0.05)
    fill_tf(b.text_frame, [[(head, {"font": HEAD, "bold": True, "size": 16, "color": head_color})], body],
            size=size, color=INK, margins=(0.2, 0.13, 0.18, 0.08), space_after=4)
    return b


def quote(s, txt, y=6.0):
    b = box(s, 0.6, y, 12.13, 0.5, fill=YELLOW_T, shape=MSO_SHAPE.RECTANGLE)
    fill_tf(b.text_frame, [[("→  ", {"bold": True}), (txt, {"bold": True})]], size=14,
            anchor=MSO_ANCHOR.MIDDLE, margins=(0.2, 0, 0.2, 0))


def flow(s, steps, y, h, x0=0.6, x1=12.73, gap=0.3, fills=None, size=12.5):
    n = len(steps)
    w = (x1 - x0 - gap * (n - 1)) / n
    for i, (head, body) in enumerate(steps):
        x = x0 + i * (w + gap)
        f = fills[i] if fills else PAPER_T
        b = box(s, x, y, w, h, fill=f, radius=0.06)
        fill_tf(b.text_frame, [[(head, {"bold": True, "size": 14})], body], size=size,
                margins=(0.15, 0.1, 0.12, 0.06), space_after=3)
        if i < n - 1:
            arrow(s, x + w + 0.03, y + h / 2, x + w + gap - 0.03, y + h / 2, color=INK)
    return w


# ---------------------------------------------------------------- 1 Titel
s = deck.new_slide(dark=True, notes=(
    "Unser Teil ist das Ende des DevOps-Zyklus: Operate und Monitor. Das sind die zwei Phasen, die nie fertig sind. "
    "Alles davor endet mit einem Gate, diese zwei laufen dauernd.\n\n"
    "Grundlage sind Günters Folien 215 und 216 und alles, was er dazu an anderer Stelle sagt: Logging aus A09, "
    "Schwachstellenmanagement und die Meldepflichten aus CRA und NIS2.\n\n"
    "Etwa fünf Minuten, neun Folien."))
label_box(s, 0.8, 1.5, 3.3, 0.38, [[("SDLC · die letzten zwei Phasen", {"bold": True})]], YELLOW, radius=0.21,
          size=13, color=INK)
text(s, 0.8, 2.1, 11.5, 1.2, ["Operate und Monitor"], size=60, color="FFFFFF", font=HEAD, bold=True)
text(s, 0.8, 3.3, 11.5, 0.7, ["Sicherheit beginnt nach dem Deploy erst richtig"], size=30, color="FFFFFF",
     font=HEAD)
text(s, 0.8, 4.5, 9.5, 0.9, ["Vorbereitet sein, aktuell bleiben, sehen, was passiert, und das Gelernte zurück in "
                             "die Planung geben."], size=18, color=RULE)
text(s, 0.8, 6.6, 9.0, 0.4, ["Advanced Software Engineering · Gruppe D"], size=12, color=RULE)

# ---------------------------------------------------------------- 2 Einordnung
s = deck.new_slide("Zwei Phasen ohne Ende", notes=(
    "Bis Deploy hat jede Phase ein Gate. Operate und Monitor nicht: Sie laufen, solange die Software läuft.\n\n"
    "Operate heisst bei Günter «vorbereitet sein, aktuell bleiben»: Was tun wir, wenn etwas passiert, und wie "
    "halten wir die Umgebung sicher? Monitor heisst «sehen, was passiert»: Ohne Logs und Alarme merken wir einen "
    "Angriff erst, wenn ein Kunde anruft.\n\n"
    "Beide hängen zusammen: Monitor erkennt, Operate reagiert. Und was wir dabei lernen, geht zurück in Plan.\n\n"
    "Warum das nicht freiwillig ist: Der Cyber Resilience Act verlangt Security-Updates über den Support-Zeitraum, "
    "in der Regel fünf Jahre, und eine Meldung ausgenutzter Schwachstellen nach 24 und 72 Stunden."))
phase_strip(s, [6, 7])
bw, by, bh = 4.6, 2.25, 2.3
ox, mx = 0.6, 0.6 + bw + 2.93
for x, head, claim, body, fill in [
        (ox, "Operate", "vorbereitet sein, aktuell bleiben",
         "Incident-Plan, Patches, Geheimnisse wechseln, Backups, Ungenutztes abschalten", BLUE_T),
        (mx, "Monitor", "sehen, was passiert",
         "Logs sammeln, Ereignisse korrelieren und alarmieren, Integrität und neue Schwachstellen prüfen", BLUE_T)]:
    b = box(s, x, by, bw, bh, fill=fill, radius=0.05)
    fill_tf(b.text_frame, [[(head, {"font": HEAD, "bold": True, "size": 26, "color": BLUE})],
                           [(claim, {"bold": True, "size": 17})], body], size=14,
            margins=(0.3, 0.2, 0.25, 0.1), space_after=6)
cx0, cx1 = ox + bw + 0.15, mx - 0.15
arrow(s, cx0, by + 0.8, cx1, by + 0.8, color=INK, width=2)
arrow(s, cx1, by + 1.5, cx0, by + 1.5, color=INK, width=2)
text(s, cx0, by + 0.3, cx1 - cx0, 0.4, ["Monitor erkennt"], size=13, align=PP_ALIGN.CENTER, color=MUTED)
text(s, cx0, by + 1.58, cx1 - cx0, 0.4, ["Operate reagiert"], size=13, align=PP_ALIGN.CENTER, color=MUTED)
facts = [("Kein Gate", "Beide laufen dauernd, so lange die Software läuft."),
         ("Rückweg in Plan", "Jeder Fund und jeder Vorfall ändert das Threat Model."),
         ("Gesetzlich verlangt", "CRA: Security-Updates i. d. R. 5 Jahre, Meldung nach 24 h und 72 h.")]
for i, (h, t) in enumerate(facts):
    x = 0.6 + i * 4.11
    b = box(s, x, 4.85, 3.91, 1.15, fill=PAPER_T, radius=0.05)
    fill_tf(b.text_frame, [[(h, {"bold": True, "size": 15})], t], size=13, margins=(0.2, 0.12, 0.15, 0.08),
            space_after=3)
source(s, "Günter, Folien 215, 216 und 12 (CRA).")

# ---------------------------------------------------------------- 3 Operate
s = deck.new_slide("Operate: vorbereitet sein, aktuell bleiben", notes=(
    "Günter teilt Operate in drei Aufgaben.\n\n"
    "Incident Management: Ein Plan, wer was tut, wenn etwas passiert. Mit klaren Zuständigkeiten, und geübt.\n\n"
    "Umgebung aktuell halten: eine Patch Policy, also feste Fristen, und ein schneller Weg für kritische Lücken. "
    "Dazu gehört auch, Geheimnisse wie Schlüssel und Passwörter regelmässig zu wechseln.\n\n"
    "Sicherer Systemumgang: Backups, und alles abschalten, was niemand mehr braucht. Ein vergessener Testserver ist "
    "Angriffsfläche ohne Nutzen.\n\n"
    "Sein Merksatz unten ist der wichtigste: Ein Plan, der nie geübt wurde, funktioniert im Ernstfall nicht."))
cw = (12.13 - 2 * 0.25) / 3
for i, (head, sub, items) in enumerate([
        ("Incident Management", "Was tun, wenn es passiert?",
         [("Plan of Action: ", "Ablauf und Playbooks liegen fertig vor."),
          ("Verantwortlichkeiten: ", "Wer entscheidet, wer informiert, wer ist erreichbar?"),
          ("Incident Training: ", "Den Ablauf regelmässig üben.")]),
        ("Umgebung aktuell halten", "Bekannte Lücken schliessen",
         [("Patch Policy: ", "Feste Fristen je Kritikalität."),
          ("Schnell reagieren: ", "Notfallweg für kritische Lücken."),
          ("Geheimnisse rotieren: ", "Schlüssel, Tokens, Passwörter regelmässig und nach jedem Verdacht.")]),
        ("Sicherer Systemumgang", "Angriffsfläche klein halten",
         [("Backups: ", "Verschlüsselt, getrennt gelagert, Wiederherstellung getestet."),
          ("Ungenutztes deaktivieren: ", "Alte Server, Test-Konten, offene Ports, Altlasten in der Cloud."),
          ("Zugänge härten: ", "MFA und Least Privilege für Admins und Pipeline.")])]):
    column(s, 0.6 + i * (cw + 0.25), 1.4, cw, 3.95, head, sub, items)
quote(s, "Ein Incident-Plan, der nie geübt wurde, funktioniert im Ernstfall nicht.", y=5.6)
source(s, "Günter, Folie 215; «Zugänge härten» aus Folie 88 (A03), «getestete Backups» aus Folie 14 (NIS2).",
       y=6.2)

# ---------------------------------------------------------------- 4 Incident Management
s = deck.new_slide("Incident Management: der Plan steht, bevor es brennt", notes=(
    "Der Ablauf hier ist die übliche Gliederung der Incident Response; Günter nennt auf Folie 215 den «Plan of "
    "Action» und auf Folie 140 «Incident-Response-Pläne und Playbooks», die einzelnen Schritte stehen nicht auf "
    "seinen Folien.\n\n"
    "Erkennen kommt aus Monitor. Eindämmen heisst: den Schaden stoppen, bevor man die Ursache kennt, etwa ein "
    "Konto sperren oder einen Schlüssel zurückziehen. Beseitigen und Wiederherstellen: Lücke schliessen, sauberen "
    "Stand zurückspielen, deshalb braucht es getestete Backups. Lernen: Was ändern wir im Threat Model, welcher "
    "Test fehlte?\n\n"
    "Unten die zwei Dinge, an denen es in der Praxis scheitert: Niemand weiss, wer entscheidet, und niemand hat den "
    "Ablauf je durchgespielt."))
flow(s, [("1  Erkennen", "Alarm aus Monitor, Meldung von aussen. Ist es ein Vorfall?"),
         ("2  Eindämmen", "Schaden stoppen: Konto sperren, Schlüssel zurückziehen, System isolieren."),
         ("3  Beseitigen", "Ursache finden und schliessen, Spuren sichern."),
         ("4  Wiederherstellen", "Sauberen Stand zurückspielen, Dienst prüfen, beobachten."),
         ("5  Lernen", "Nachbesprechung ohne Schuldfrage. Threat Model und Tests anpassen.")],
     y=1.45, h=1.85, fills=[PAPER_T, RED_T, PAPER_T, PAPER_T, GREEN_T])
arrow(s, 12.73 - 1.1, 3.38, 12.73 - 1.1, 3.62, color=GREEN, width=1.5, head=False)
arrow(s, 12.73 - 1.1, 3.62, 1.7, 3.62, color=GREEN, width=1.5, head=False, dash=True)
arrow(s, 1.7, 3.62, 1.7, 3.36, color=GREEN, width=1.5, dash=True)
text(s, 4.5, 3.66, 4.4, 0.3, ["zurück in Plan: nächster Durchlauf"], size=12, color=GREEN,
     align=PP_ALIGN.CENTER)
for i, (h, items) in enumerate([
        ("Verantwortlichkeiten vorher festlegen",
         ["Wer darf entscheiden, ein System abzuschalten?", "Wer informiert Kunden, Behörden, Presse?",
          "Wer ist nachts und am Wochenende erreichbar?"]),
        ("Üben, nicht nur aufschreiben",
         ["Playbook je typischem Vorfall: Konto übernommen, Schlüssel geleakt, Ransomware.",
          "Tabletop-Übung: Szenario am Tisch durchspielen.", "Meldefristen sind Teil des Plans (24 h, 72 h)."])]):
    b = box(s, 0.6 + i * 6.17, 4.15, 5.96, 2.3, fill=PAPER_T, radius=0.05)
    fill_tf(b.text_frame, [[(h, {"font": HEAD, "bold": True, "size": 17})]] + bullets(items), size=13.5,
            margins=(0.22, 0.15, 0.2, 0.1), space_after=5)
    hang(b.text_frame, 1)
source(s, "Günter, Folien 215 und 140 (A09: Incident-Response-Pläne und Playbooks); Schritte: übliche "
          "Gliederung der Incident Response.")

# ---------------------------------------------------------------- 5 Aktuell und sicher betreiben
s = deck.new_slide("Aktuell halten und sicher betreiben", notes=(
    "Sechs Dinge, die im laufenden Betrieb immer wieder anfallen.\n\n"
    "Patch Policy: Nicht «wir patchen, wenn Zeit ist», sondern feste Fristen je Kritikalität. Die SBOM aus dem "
    "Build zeigt in Minuten, wo eine verwundbare Bibliothek steckt, siehe Log4Shell.\n\n"
    "Notfallweg: Für eine kritische Lücke wartet man nicht auf das nächste Release, aber auch der Notfall-Patch läuft "
    "durch Build und Test.\n\n"
    "Geheimnisse rotieren: regelmässig, und sofort, wenn ein Schlüssel im Log, im Repo oder bei einem Ex-Mitarbeiter "
    "gelandet sein könnte. Rotation geht nur, wenn sie automatisiert ist.\n\n"
    "Backups: Ein Backup, dessen Wiederherstellung nie getestet wurde, ist eine Hoffnung. NIS2 sagt ausdrücklich "
    "«getestete Backups». Und Backups enthalten dieselben sensiblen Daten wie die Produktion.\n\n"
    "Ungenutztes abschalten und Zugänge härten: Jeder vergessene Testserver und jedes alte Admin-Konto ist ein "
    "Einstieg. Admin- und Pipeline-Zugänge mit MFA und nur den nötigen Rechten."))
items = [("Patch Policy", "Feste Fristen je Kritikalität, zum Beispiel kritisch in Tagen statt Wochen. Die SBOM "
                          "zeigt, wo eine Komponente steckt.", BLUE),
         ("Notfallweg", "Kritische Lücke: sofort ausliefern, ohne auf das Release zu warten, aber nicht ohne Test.",
          BLUE),
         ("Geheimnisse rotieren", "Schlüssel, API-Keys, Passwörter regelmässig und sofort bei Verdacht wechseln. "
                                  "Automatisiert, aus einem Secret Store.", BLUE),
         ("Backups", "Verschlüsselt, getrennt vom System, wenige Leser. Die Wiederherstellung regelmässig testen.",
          GREEN),
         ("Ungenutztes deaktivieren", "Alte Server, Test- und Ex-Mitarbeiter-Konten, offene Ports, Features, die "
                                      "niemand nutzt.", GREEN),
         ("Zugänge härten", "MFA, Least Privilege, Vier-Augen-Prinzip für Admin-Konten und die CI/CD-Pipeline.",
          GREEN)]
tw, th = (12.13 - 2 * 0.22) / 3, 2.05
for i, (h, t, c) in enumerate(items):
    tile(s, 0.6 + (i % 3) * (tw + 0.22), 1.45 + (i // 3) * (th + 0.22), tw, th, h, t, head_color=c, size=15)
text(s, 0.6, 5.85, 6, 0.3, [[("■ ", {"color": BLUE}), ("Umgebung aktuell halten   ", {}),
                             ("■ ", {"color": GREEN}), ("Sicherer Systemumgang", {})]], size=12, color=MUTED)
source(s, "Günter, Folien 215, 88 (A03: Patch-Prozess, SBOM, MFA, Vier-Augen) und 14 (NIS2: getestete Backups).",
       y=6.25)

# ---------------------------------------------------------------- 6 Monitor
s = deck.new_slide("Monitor: sehen, was passiert", notes=(
    "Monitor hat bei Günter auch drei Teile.\n\n"
    "Logging: Webserver-Logs, Event-Logs der Systeme, DNS-Logs. DNS ist der Teil, den viele vergessen: Darüber "
    "sieht man zum Beispiel, wenn ein befallener Server nach aussen telefoniert.\n\n"
    "Sicherheitsereignisse überwachen: Einzelne Logzeilen sagen wenig. Erst wenn man sie korreliert, sieht man "
    "das Muster, und dann braucht es einen Alarm, der bei jemandem ankommt.\n\n"
    "Integrität und Aktualität: Stimmen Signaturen und Prüfsummen noch, ist der Dienst erreichbar, und gibt es neue "
    "Schwachstellen in Komponenten, die wir einsetzen? Dafür gleicht man neue CVEs mit der SBOM ab.\n\n"
    "Und alles, was wir hier sehen, geht zurück in Plan."))
for i, (head, sub, items) in enumerate([
        ("Logging", "Die Rohdaten",
         [("Webserver-Logs: ", "Anfragen, Statuscodes, Quell-IP."),
          ("Event-Logs: ", "Anmeldungen, Rechteänderungen, Admin-Aktionen."),
          ("DNS-Logs: ", "Zeigen, wenn ein System nach aussen telefoniert.")]),
        ("Sicherheitsereignisse", "Aus Daten wird ein Alarm",
         [("Korrelieren: ", "Logs aus allen Quellen zusammen auswerten (SIEM)."),
          ("Visualisieren: ", "Dashboards zeigen Ausreisser."),
          ("Alarmieren: ", "Klare Schwellen, klare Eskalation.")]),
        ("Integrität und Aktualität", "Ist noch alles, wie es sein soll?",
         [("Signaturen, Prüfsummen: ", "Wurde etwas verändert?"),
          ("Verfügbarkeit: ", "Läuft der Dienst?"),
          ("Neue Schwachstellen: ", "Neue CVEs mit der SBOM abgleichen.")])]):
    column(s, 0.6 + i * (cw + 0.25), 1.4, cw, 3.95, head, sub, items, accent=BLUE)
quote(s, "Erkenntnisse aus dem Betrieb fliessen zurück in die Plan-Phase.", y=5.6)
source(s, "Günter, Folie 216.", y=6.2)

# ---------------------------------------------------------------- 7 Logging richtig
s = deck.new_slide("Logging: genug, aber das Richtige", notes=(
    "Das ist A09 der OWASP Top 10:2025, Security Logging and Alerting Failures, Rang 9.\n\n"
    "Das Beispiel kommt von Günters Folien 137 und 138: Ein Login, der fehlgeschlagene Versuche gar nicht loggt. "
    "Dann sieht niemand, wenn jemand tausend Passwörter durchprobiert.\n\n"
    "Die Lösung: strukturiertes Logging mit Platzhaltern. Das schützt vor Log Injection, CWE-117, also davor, dass "
    "jemand über einen Benutzernamen falsche Logzeilen einschleust. Und nie das Passwort loggen, CWE-532.\n\n"
    "Rechts die drei Regeln: was ins Log gehört, was nie hineingehört, und wie man es speichert, nämlich zentral "
    "und so, dass ein Angreifer seine Spuren nicht löschen kann."))
cb = box(s, 0.6, 1.45, 6.35, 1.55, fill=RED_T, radius=0.04)
fill_tf(cb.text_frame, [[("Schlecht: Fehlversuch wird nicht geloggt", {"font": HEAD, "bold": True, "size": 14,
                                                                        "color": RED})],
                        [("if (user.ValidatePassword(req.Password))", {"font": MONO})],
                        [("    return Ok(\"Login successful.\");", {"font": MONO})],
                        [("return Unauthorized();   // niemand merkt etwas", {"font": MONO})]],
        size=11.5, margins=(0.2, 0.12, 0.15, 0.08), space_after=2)
gb = box(s, 0.6, 3.15, 6.35, 2.3, fill=GREEN_T, radius=0.04)
fill_tf(gb.text_frame, [[("Besser: strukturiert, mit Platzhaltern", {"font": HEAD, "bold": True, "size": 14,
                                                                      "color": GREEN})],
                        [("if (user.ValidatePassword(req.Password)) {", {"font": MONO})],
                        [("  _logger.LogInformation(", {"font": MONO})],
                        [("    \"Login succeeded for {User} from {IP}\", user.Id, ip);", {"font": MONO})],
                        [("  return Ok(\"Login successful.\"); }", {"font": MONO})],
                        [("_logger.LogWarning(\"Login failed for {User} from {IP}\",", {"font": MONO})],
                        [("    req.Username, ip);   // kein Passwort", {"font": MONO})]],
        size=11.5, margins=(0.2, 0.12, 0.15, 0.08), space_after=2)
text(s, 0.6, 5.55, 6.35, 0.6, ["Platzhalter statt String-Verkettung: Ein Benutzername mit Zeilenumbruch erzeugt "
                               "keine gefälschte Logzeile."], size=12, color=MUTED)
for i, (h, c, items) in enumerate([
        ("Was ins Log gehört", GREEN, ["An- und Abmeldungen, auch fehlgeschlagene", "Rechte- und Rollenänderungen",
                                       "Admin-Aktionen, Zugriff verweigert", "Zeit, Quelle, Benutzer-ID"]),
        ("Was nie ins Log gehört", RED, ["Passwörter, Tokens, Session-IDs", "API-Schlüssel, Kartendaten",
                                        "Mehr Personendaten als nötig (CWE-532)"]),
        ("Wie man es speichert", BLUE, ["Zentral, nicht nur auf dem Server selbst",
                                       "Manipulationssicher: Angreifer löschen sonst ihre Spuren",
                                       "Nicht zu viel: Rauschen versteckt den Angriff"])]):
    b = box(s, 7.2, 1.45 + i * 1.62, 5.53, 1.5, fill=PAPER_T, radius=0.05)
    fill_tf(b.text_frame, [[(h, {"font": HEAD, "bold": True, "size": 15, "color": c})]] + bullets(items),
            size=12.5, margins=(0.2, 0.1, 0.15, 0.06), space_after=1)
    hang(b.text_frame, 1, 0.18)
source(s, "Günter, Folien 136–140 (A09: Security Logging and Alerting Failures); Code aus Folien 137–138.")

# ---------------------------------------------------------------- 8 Erkennen und alarmieren
s = deck.new_slide("Vom Log zum Alarm, der ankommt", notes=(
    "Der Weg vom Log zum Menschen. Logs aus allen Quellen kommen in ein SIEM, also eine zentrale Auswertung wie "
    "Splunk, Elastic oder Sentinel. Regeln suchen darin Muster; Sigma ist ein offenes Format für solche Regeln, das "
    "in jedes SIEM übersetzt wird.\n\n"
    "Ein Alarm braucht eine klare Schwelle und eine klare Eskalation. Wer zu viele Alarme bekommt, ignoriert sie "
    "irgendwann, das ist Alarmmüdigkeit.\n\n"
    "Unten drei Ergänzungen von Günter. Honeytokens: ein Köder, etwa ein falscher API-Schlüssel, den niemand "
    "benutzen darf; wird er benutzt, ist sicher jemand drin. KI in der Log-Analyse findet Muster jenseits fester "
    "Regeln, halluziniert aber und hat ein Eingabelimit, also vorfiltern und eine klare Frage stellen. RASP sitzt in "
    "der Anwendung selbst und kann einen Angriff zur Laufzeit erkennen und stoppen."))
flow(s, [("Quellen", "Webserver, Events, DNS, Anwendung"),
         ("SIEM", "Sammeln, korrelieren, visualisieren"),
         ("Regel", "Muster erkennen, z. B. als Sigma-Regel"),
         ("Schwelle", "Ab wann ist es ein Alarm?"),
         ("Eskalation", "Wer wird geweckt, wer entscheidet?")],
     y=1.45, h=1.4, fills=[PAPER_T, PAPER_T, PAPER_T, YELLOW_T, RED_T], size=13)
cb = box(s, 0.6, 3.1, 5.6, 2.05, fill="F2F4F6", radius=0.04)
fill_tf(cb.text_frame, [[("Sigma-Regel (Vorlesungsbeispiel, gekürzt)", {"font": HEAD, "bold": True, "size": 13})]]
        + [[(ln, {"font": MONO})] for ln in [
            "title: Detect SQL Injection", "logsource:  category: webserver",
            "detection:", "  selection:  c-uri|contains: ['UNION ALL', '1=1']",
            "  condition: selection", "level: high"]], size=11, margins=(0.2, 0.1, 0.15, 0.06), space_after=1)
for i, (h, t) in enumerate([
        ("Honeytokens", "Köder, den niemand legitim benutzt, etwa ein falscher API-Schlüssel. Jede Nutzung ist "
                        "ein sicherer Alarm."),
        ("KI in der Log-Analyse", "Findet Muster jenseits fester Regeln. Aber: Eingabelimit, Halluzinationen. "
                                  "Vorfiltern, klare Frage stellen."),
        ("RASP", "Schutz in der Anwendung selbst: erkennt und stoppt Angriffe zur Laufzeit.")]):
    b = box(s, 6.45, 3.1 + i * 0.72, 6.28, 0.64, fill=PAPER_T, radius=0.08)
    fill_tf(b.text_frame, [[(h + ":  ", {"bold": True}), (t, {})]], size=12, anchor=MSO_ANCHOR.MIDDLE,
            margins=(0.18, 0.03, 0.15, 0.03))
quote(s, "Ein Alarm, den niemand liest, ist kein Monitoring. Klare Schwelle, klare Zuständigkeit.", y=5.4)
source(s, "Günter, Folien 139–140 (Sigma, Schwellen, Eskalation, Honeytokens), 217 (KI-Log-Analyse), 218 (RASP).",
       y=6.05)

# ---------------------------------------------------------------- 9 Schwachstellen und Meldepflichten
s = deck.new_slide("Vom Fund zurück in Plan, und wer gewarnt werden muss", notes=(
    "Wenn Monitor eine Schwachstelle in unserer eigenen Software findet, beginnt das Schwachstellenmanagement. "
    "Günter: intern dokumentieren mit eigener ID, angelehnt an CVE, und einer Bewertung, etwa CVSS oder DREAD.\n\n"
    "Wann gefixt wird, hängt von vier Dingen ab: Kritikalität, Ressourcen, Recht und wer zuständig ist. Und zwei "
    "Fragen werden oft vergessen: Welche alten Versionen bekommen den Fix noch? Und wie kommunizieren wir, intern "
    "und extern?\n\n"
    "Vorsicht beim Kommunizieren: Ein Patch verrät die Lücke. Angreifer vergleichen alte und neue Version, das "
    "nennt man Patch-Reversing; darum darf eine Release-Note nicht schon den Angriff beschreiben.\n\n"
    "Rechts die Fristen. CRA: 24 Stunden Frühwarnung, 72 Stunden Meldung an ENISA bzw. CSIRT, für ausgenutzte "
    "Schwachstellen. NIS2: 24 Stunden, 72 Stunden und ein Monat ans BSI, für erhebliche Vorfälle."))
flow(s, [("Finden", "Monitor, Meldung von aussen, Pentest"),
         ("Bewerten", "Eigene ID, Kritikalität nach CVSS oder DREAD"),
         ("Entscheiden", "Kritikalität, Ressourcen, Recht, Zuständigkeit"),
         ("Beheben", "Fix ausliefern. Welche alten Versionen noch?"),
         ("Kommunizieren", "Intern und extern: an wen, wann?")],
     y=1.45, h=1.35, size=13)
fw = (12.13 - 4 * 0.3) / 5
lx, fx = 12.73 - fw / 2, 0.6 + fw / 2
arrow(s, lx, 2.84, lx, 3.08, color=GREEN, width=1.5, head=False)
arrow(s, lx, 3.08, fx, 3.08, color=GREEN, width=1.5, head=False, dash=True)
arrow(s, fx, 3.08, fx, 2.84, color=GREEN, width=1.5, dash=True)
text(s, 4.4, 3.12, 4.5, 0.3, ["zurück in Plan: Threat Model, neuer Test"], size=12, color=GREEN,
     align=PP_ALIGN.CENTER)
for i, (h, t) in enumerate([
        ("Oft vergessen", "Welche alten Versionen bekommen den Fix noch? Und wie wird kommuniziert, an wen und "
                          "wann?"),
        ("Patch-Reversing", "Ein Fix verrät die Lücke: Angreifer vergleichen alte und neue Version. Die "
                            "Release-Note beschreibt den Fix, nicht den Angriff.")]):
    tile(s, 0.6 + i * 4.0, 3.65, 3.85, 2.45, h, t, fill=PAPER_T, size=14)
mb = box(s, 8.6, 3.65, 4.13, 2.45, fill=RED_T, radius=0.04)
fill_tf(mb.text_frame, [[("Meldepflichten", {"font": HEAD, "bold": True, "size": 16, "color": RED})],
                        [("CRA", {"bold": True}), (" (ausgenutzte Lücke im Produkt): ", {}),
                         ("24 h", {"bold": True}), (" Frühwarnung, ", {}), ("72 h", {"bold": True}),
                         (" Meldung an ENISA/CSIRT", {})],
                        [("NIS2", {"bold": True}), (" (erheblicher Vorfall beim Betreiber): ", {}),
                         ("24 h / 72 h / 1 Monat", {"bold": True}), (" an das BSI", {})],
                        [("Die Frist läuft ab Kenntnis: Monitor muss es zuerst merken.", {"italic": True})]],
        size=13, margins=(0.22, 0.14, 0.2, 0.08), space_after=5)
source(s, "Günter, Folien 220–223 (Schwachstellenmanagement, Patch-Reversing), 12 (CRA Art. 14), 14 (NIS2 Art. 23).",
       y=6.3)

# ---------------------------------------------------------------- 10 Merksätze
s = deck.new_slide("Das Wichtigste in sieben Sätzen", notes=(
    "Zum Schluss das, was man sich merken sollte. Wenn nur ein Satz hängen bleibt: Ein Plan, der nie geübt wurde, "
    "funktioniert im Ernstfall nicht, und ein Alarm, den niemand liest, ist kein Monitoring."))
points = [("Operate", "Der Incident-Plan steht vorher, mit Rollen, und wird geübt."),
          ("Operate", "Patches nach festen Fristen, kritische Lücken über einen Notfallweg."),
          ("Operate", "Geheimnisse rotieren, Backups testen, Ungenutztes abschalten."),
          ("Monitor", "Loggen, was sicherheitsrelevant ist, nie Passwörter oder Tokens."),
          ("Monitor", "Korrelieren und alarmieren, mit klarer Schwelle und klarer Eskalation."),
          ("Monitor", "Neue CVEs mit der SBOM abgleichen, Integrität prüfen."),
          ("Beide", "Jeder Fund geht zurück in Plan, Meldefristen 24 h und 72 h beachten.")]
for i, (tag, t) in enumerate(points):
    y = 1.45 + i * 0.68
    col = {"Operate": INK, "Monitor": BLUE, "Beide": GREEN}[tag]
    label_box(s, 0.6, y + 0.1, 1.25, 0.4, [[(tag, {"bold": True})]], col, radius=0.2, size=12, color="FFFFFF")
    text(s, 2.05, y, 10.6, 0.6, [[(f"{i + 1}  ", {"bold": True, "color": MUTED}), (t, {})]], size=18,
         anchor=MSO_ANCHOR.MIDDLE)
    if i < len(points) - 1:
        arrow(s, 2.05, y + 0.64, 12.73, y + 0.64, color="E3E6EA", width=0.75, head=False)
source(s, "Günter, Folien 12, 14, 136–140, 215–222.", y=6.5)

# ---------------------------------------------------------------- 11 Reserve: Fragen
s = deck.new_slide("Reserve: Fragen, die kommen können", notes=(
    "Ausgeblendet. Antworten für das Fachgespräch."))
qa = [("Warum haben Operate und Monitor kein Gate?",
       "Sie sind nie fertig. Ihr Ergebnis ist ein neuer Durchlauf ab Plan, kein Übergang in eine nächste Phase."),
      ("Ein Signierschlüssel ist geleakt. Was tut ihr?",
       "Eindämmen: Schlüssel sperren und rotieren, alle damit ausgestellten Tokens ungültig. Dann Ursache, dann "
       "Lernen: Secret-Scan, kürzere Rotation."),
      ("Wie verhindert ihr Alarmmüdigkeit?",
       "Wenige Alarme mit klarer Schwelle und Zuständigkeit; alles andere ins Dashboard, nicht aufs Handy."),
      ("Was darf nie ins Log?",
       "Passwörter, Tokens, Session-IDs, Schlüssel (CWE-532). Und Eingaben nur über Platzhalter (CWE-117)."),
      ("Wann setzt ihr KI für Logs ein?",
       "Als Hilfe nach dem Vorfiltern, mit klarer Frage. Nicht als einzige Erkennung: Halluzinationen, Eingabelimit."),
      ("Warum Backups testen?",
       "Erst die Wiederherstellung zeigt, ob das Backup taugt. NIS2 verlangt getestete Backups.")]
for i, (q, a) in enumerate(qa):
    x, y = 0.6 + (i % 2) * 6.17, 1.45 + (i // 2) * 1.6
    b = box(s, x, y, 5.96, 1.45, fill=PAPER_T, radius=0.05)
    fill_tf(b.text_frame, [[(q, {"bold": True, "size": 14})], a], size=12.5, margins=(0.2, 0.12, 0.18, 0.08),
            space_after=3)
s._element.set("show", "0")

prs.save(OUT)
print("wrote", OUT, "slides:", len(prs.slides))
