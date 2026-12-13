"""SDLC-Skizze als Diagramm: acht DevOps-Phasen als Rundlauf mit den Security Gates G1-G6.

Schreibt eine eigenständige HTML-Datei mit Inline-SVG (diagram-design-Grammatik).
usage: python3 gen_sdlc.py <out.html>
"""
import sys
from html import escape

OUT = sys.argv[1]

PAPER, INK, MUTED, RULE = "#FFFFFF", "#171B20", "#515A65", "#D6DADF"
ACCENT, TINT = "#1F4E8C", "#EAF1FB"
SANS = "'Segoe UI', 'Noto Sans', system-ui, sans-serif"
MONO = "'Cascadia Mono', Consolas, 'Noto Sans Mono', ui-monospace, monospace"

W, H = 1280, 512
BOX_W, BOX_H, GAP_X = 216, 128, 112
TOP_Y, BOT_Y = 40, 280
COL_X = [40, 368, 696, 1024]

# (name, keyword line 1, keyword line 2, Bezug)
TOP = [
    ("Plan", "Threat Model", "Abuse Cases, Tests", "T1–T16"),
    ("Code", "Regeln im Backend", "Bibliotheken, kein Secret", "T2 T8 T9 T11 T12–16"),
    ("Build", "Abhängigkeiten prüfen", "SAST, SBOM", "T8 T11"),
    ("Test", "Tests, auch Ketten", "DAST", "T1–T16"),
]
# bottom row runs right to left: Release sits under Test
BOTTOM = [
    ("Release", "Nur signierte Builds", "TM nachziehen", "T1–T16"),
    ("Deploy", "Schlüssel getrennt", "Cache, DB nur intern", "T9 T10 T11"),
    ("Operate", "Schlüssel, Updates", "Hotline: nur ein Code", "T5 T9 T11 T15"),
    ("Monitor", "Alarm: Fehlversuche,", "Adresswechsel, Horten", "T1 T2 T10 T12 T14"),
]
GATES_TOP = [("G1", "TM GEPRÜFT"), ("G2", "REVIEW + SCAN"), ("G3", "0 HOHE FUNDE")]
GATE_DOWN = ("G4", "TESTS GRÜN")
GATES_BOT = [("G5", "FREIGABE"), ("G6", "SMOKE-TEST"), None]

out = []
a = out.append


def mono_w(text, size):
    return len(text) * size * 0.6


def label(x, y, text, anchor="middle", size=12, color=MUTED):
    """Arrow label in mono caps on an opaque paper mask."""
    w = mono_w(text, size) + 12
    rx = {"middle": x - w / 2, "end": x - w + 6, "start": x - 6}[anchor]
    a(f'<rect x="{rx:.0f}" y="{y - size}" width="{w:.0f}" height="{size + 8}" fill="{PAPER}"/>')
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="{size}" '
      f'font-weight="500" letter-spacing="0.04em" fill="{color}">{escape(text)}</text>')


def gate_tag(cx, cy, gid):
    a(f'<rect x="{cx - 20}" y="{cy - 12}" width="40" height="24" rx="2" fill="{INK}"/>')
    a(f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-family="{SANS}" font-size="14" '
      f'font-weight="700" fill="#FFFFFF">{gid}</text>')


def box(x, y, name, k1, k2, refs, focal=False):
    fill, stroke = (TINT, ACCENT) if focal else (PAPER, RULE)
    name_color = ACCENT if focal else INK
    sw = 1.5 if focal else 1
    a(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" fill="{PAPER}"/>')
    a(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" rx="6" fill="{fill}" stroke="{stroke}" '
      f'stroke-width="{sw}"/>')
    a(f'<text x="{x + 16}" y="{y + 32}" font-family="{SANS}" font-size="20" font-weight="700" '
      f'fill="{name_color}">{escape(name)}</text>')
    a(f'<text x="{x + 16}" y="{y + 62}" font-family="{SANS}" font-size="16" fill="{INK}">{escape(k1)}</text>')
    a(f'<text x="{x + 16}" y="{y + 84}" font-family="{SANS}" font-size="16" fill="{INK}">{escape(k2)}</text>')
    a(f'<text x="{x + 16}" y="{y + 112}" font-family="{MONO}" font-size="13" fill="{MUTED}">{escape(refs)}</text>')


slug = "sdlc"
a(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
  f'aria-labelledby="{slug}-title {slug}-desc">')
a(f'<title id="{slug}-title">SDLC: Massnahmen je Phase und Security Gates</title>')
a(f'<desc id="{slug}-desc">Die acht DevOps-Phasen von Plan bis Monitor als Rundlauf, je Phase zwei '
  f'Sicherheitsmassnahmen für Konto und Login mit den Bedrohungen T1 bis T16, dazwischen die Gates G1 bis G6, '
  f'und Funde aus Monitor führen zurück in Plan.</desc>')
a('<defs>'
  f'<marker id="{slug}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
  f'<polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>'
  '</defs>')
a(f'<rect width="100%" height="100%" fill="{PAPER}"/>')

# arrows first
cy_top, cy_bot = TOP_Y + BOX_H // 2, BOT_Y + BOX_H // 2
line = f'stroke="{MUTED}" stroke-width="1.5" fill="none" marker-end="url(#{slug}-arrow)"'
for i in range(3):  # top row, left to right
    x1, x2 = COL_X[i] + BOX_W, COL_X[i + 1]
    a(f'<line x1="{x1}" y1="{cy_top}" x2="{x2 - 2}" y2="{cy_top}" {line}/>')
for i in range(3, 0, -1):  # bottom row, right to left
    x1, x2 = COL_X[i], COL_X[i - 1] + BOX_W
    a(f'<line x1="{x1}" y1="{cy_bot}" x2="{x2 + 2}" y2="{cy_bot}" {line}/>')
x_test = COL_X[3] + BOX_W // 2
a(f'<line x1="{x_test}" y1="{TOP_Y + BOX_H}" x2="{x_test}" y2="{BOT_Y - 2}" {line}/>')
x_plan = COL_X[0] + BOX_W // 2
a(f'<line x1="{x_plan}" y1="{BOT_Y}" x2="{x_plan}" y2="{TOP_Y + BOX_H + 2}" stroke="{MUTED}" '
  f'stroke-width="1.5" stroke-dasharray="5,4" fill="none" marker-end="url(#{slug}-arrow)"/>')

# gates and labels on the arrows
for i, (gid, text) in enumerate(GATES_TOP):
    cx = COL_X[i] + BOX_W + GAP_X // 2
    gate_tag(cx, cy_top, gid)
    label(cx, cy_top + 36, text)
for i, g in enumerate(GATES_BOT):  # between col 3-2, 2-1, 1-0
    if g is None:
        continue
    cx = COL_X[2 - i] + BOX_W + GAP_X // 2
    gate_tag(cx, cy_bot, g[0])
    label(cx, cy_bot + 36, g[1])
mid_y = (TOP_Y + BOX_H + BOT_Y) // 2
gate_tag(x_test, mid_y, GATE_DOWN[0])
label(x_test - 32, mid_y + 5, GATE_DOWN[1], anchor="end")
label(x_plan + 16, mid_y + 5, "FUNDE → PLAN", anchor="start")

# one editorial callout in the loop's interior (shift left)
a(f'<text x="{W // 2}" y="{mid_y - 4}" text-anchor="middle" font-family="{SANS}" font-size="16" '
  f'font-style="italic" fill="{MUTED}">Je früher ein Fehler auffällt, desto billiger: etwa Faktor 10 pro Phase.</text>')
a(f'<text x="{W // 2}" y="{mid_y + 18}" text-anchor="middle" font-family="{SANS}" font-size="16" '
  f'font-style="italic" fill="{MUTED}">Darum beginnt Security in Plan (Shift Left).</text>')

# boxes
for i, row in enumerate(TOP):
    box(COL_X[i], TOP_Y, *row, focal=(i == 0))
for i, row in enumerate(BOTTOM):
    box(COL_X[3 - i], BOT_Y, *row)

# legend strip
ly = H - 32
a(f'<line x1="40" y1="{ly - 28}" x2="{W - 40}" y2="{ly - 28}" stroke="{RULE}" stroke-width="1"/>')
gate_tag(60, ly - 5, "G")
a(f'<text x="92" y="{ly}" font-family="{SANS}" font-size="14" fill="{MUTED}">Gate: ohne diese Bedingung '
  f'beginnt die nächste Phase nicht</text>')
a(f'<line x1="536" y1="{ly - 5}" x2="576" y2="{ly - 5}" stroke="{MUTED}" stroke-width="1.5" '
  f'stroke-dasharray="5,4"/>')
a(f'<text x="588" y="{ly}" font-family="{SANS}" font-size="14" fill="{MUTED}">Rückweg: Funde gehen '
  f'zurück in Plan</text>')
a(f'<text x="900" y="{ly}" font-family="{MONO}" font-size="13" fill="{MUTED}">T1–T16</text>')
a(f'<text x="960" y="{ly}" font-family="{SANS}" font-size="14" fill="{MUTED}">Bedrohungen im Threat Model</text>')
a('</svg>')
svg = "\n".join(out)

html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SDLC: Massnahmen je Phase und Security Gates</title>
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:{SANS};background:{PAPER};color:{INK};padding:2rem}}
.frame{{max-width:1280px;margin:0 auto}}
.diagram-container{{width:100%;overflow-x:auto}}
svg{{width:100%;min-width:{W}px;display:block}}
@media print{{.diagram-container{{overflow-x:visible}}svg{{min-width:0}}}}
</style>
</head>
<body>
<div class="frame">
<div class="diagram-container">
{svg}
</div>
</div>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(html)
print("wrote", OUT)
