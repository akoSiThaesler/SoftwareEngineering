# Lagerraum Abteil-Check

Prototyp und Dokumentation zum Programmentwurf im Modul Advanced Software Engineering (Wintersemester 2026). Fallstudie 7, Lagerraumplanung: Ein Self-Storage-Anbieter bietet ein Online-Tool, mit dem Kundinnen vor der Buchung prüfen, ob ihr Hausrat in das gewählte Lagerabteil oder die Kombination von Lagerabteilen passt.

**Dokumentation und Prototyp im Browser:** https://akosithaesler.github.io/SoftwareEngineering/

## Inhalt

| Ordner | Inhalt |
|---|---|
| `docs/app/` | Der Prototyp: eine einzelne HTML-Datei ohne Build-Schritt. Volumen-API und Reservierung sind simuliert. |
| `docs/ux/` | Persona und Szenario, eigener Cognitive Walkthrough mit Screenshots, Testplan für den Usability-Test, Vorher-Nachher von v1 zu v2 mit Bildern, Anleitung zum Vorführen der Pflichtfälle. |
| `docs/threat-model/` | Threat Model zum Schwerpunkt Benutzerkonten und Login: Datenflussdiagramm der fertigen App, fünf Szenarien aus unserem Produkt und elf klassische Bedrohungen mit Massnahmen, SDLC-Skizze, beide Präsentationen, dazu eine interaktive Fassung des Diagramms (noch ohne Hotline und T12 bis T16). |
| `docs/praesentation/` | Die Modulpräsentation vom 18.12.2026 als PDF (11 Folien). |
| `api/` | Docker-Stack, der den Prototyp mit der echten Volumen-API verbindet (Caddy davor). |
| `devops/traefik-poc/` | DevOps-Teil: Traefik als Reverse-Proxy vor der Volumen-API, mit TLS, Login, Rate-Limit und Prüfskript. Die API selbst liegt in [math-formulas](https://github.com/akoSiThaesler/math-formulas). |
| `tools/` | Skripte für Datenflussdiagramm, SDLC-Bild und beide Präsentationen (`deckkit.py` hält die gemeinsamen Bausteine), und die Beschreibung der interaktiven Fassung; `vorher-nachher.mjs` erzeugt die Bildpaare für Vorher-Nachher (v1 aus Commit `2d8b39e`, v2 aus dem Arbeitsstand). |
| `tests/` | Browser-Prüfungen des Prototyps mit Playwright. |

`docs/` ist die Quelle der GitHub-Pages-Seite.

## Prototyp lokal starten

```bash
python -m http.server 8000 --directory docs/app
```

Dann `http://localhost:8000/` öffnen. Mit `http://localhost:8000/?demo` (oder wie bisher `?test`) erscheint oben rechts der Griff "v2" der Vorführungs-Schublade: Jeder Pflichtfall (Normalfall, exakter Grenzwert, knapp darunter, knapp darüber, ungültige Eingabe, Rundung) füllt mit einem Tipp die Eingaben aus einem sauberen Start; geprüft wird danach mit dem echten "Prüfen". Dazu API-Fehler, langsame API (3 s), fehlschlagende Reservierung und "Demo zurücksetzen". Auf dem Handy klappt die Schublade nach dem Laden eines Falls zum Griff zusammen. Die Seite lädt nichts von fremden Servern; die Schriften liegen in `docs/app/fonts/` (SIL OFL 1.1).

## Prüfungen ausführen

```bash
npm install playwright
```

```bash
BASE_URL=http://localhost:8000/ node tests/flows.mjs screenshots
```

Die Prüfungen fahren jeden Ablauf durch (Pflichtfälle aus dem Fallsteckbrief über die Vorführungs-Schublade, die Ränder der Knappzone 13.3/14.7 gegen 13.29/14.71, Reservieren, Ändern, Stornieren, Konto, Fehlerfälle, ungültige API-Antworten) und legen Screenshots im angegebenen Ordner ab. Sie prüfen auch, dass keine Anfrage die Seite verlässt. Die Datumswerte rechnen vom heutigen Tag aus. Am Ende steht `SUMMARY: <n> PASS, <n> FAIL`; bei einem FAIL endet der Lauf mit Exit-Code 1.

## Diagramm neu erzeugen

```bash
python tools/gen_dfd.py docs/threat-model/ase-sec-threat-model-dfd.svg
```

Das SDLC-Bild der Seite `sdlc.md` (`docs/threat-model/sdlc.svg` und `sdlc.png`) entsteht aus `tools/gen_sdlc.py` als HTML-Datei; SVG und PNG (doppelte Auflösung) werden daraus im Browser exportiert:

```bash
python tools/gen_sdlc.py /tmp/sdlc.html
```

Die SDLC-Präsentation (`docs/threat-model/SDLC-Lagerraum.pptx`) zeichnet alle Folien als bearbeitbare Formen; Master, Farben und Schriften kommen aus der Threat-Model-Präsentation:

```bash
git show HEAD:docs/threat-model/Threat-Model-Lagerraum.pptx > /tmp/vorlage.pptx
uv run --with python-pptx python tools/build_sdlc_deck.py /tmp/vorlage.pptx docs/threat-model/SDLC-Lagerraum.pptx
```

Die Threat-Model-Präsentation entsteht aus demselben Commit-Stand: vorn die fünf Szenarien T12 bis T16 je mit eigener Folie, dann der Grundschutz T1 bis T11 als Tabelle und die SDLC-Folie; die elf Einzelfolien der Klassiker liegen ausgeblendet am Ende. Das Datenflussbild kommt als PNG dazu (aus dem SVG von `gen_dfd.py`, doppelte Auflösung):

```bash
uv run --with python-pptx python tools/build_threat_deck.py /tmp/vorlage.pptx docs/threat-model/Threat-Model-Lagerraum.pptx /tmp/dfd.png
```

Der Kurzvortrag zu Operate und Monitor (`docs/threat-model/Operate-Monitor.pptx`, allgemein, nach Günters Folien 12, 14, 136–140, 194, 215–222) hat ein eigenes Bildthema (Gebäudesicherheit: Fluchtplan, Feuerlöscher, Rauchmelder) und wird ausserhalb des Repos gebaut, mit Fotos von Wikimedia Commons und eingebetteten Schriften (Barlow, IBM Plex Mono). `tools/build_opsmon_deck.py` baut nur noch die erste, allgemeine Fassung im Vorlagen-Look und überschreibt die aktuelle Datei, wenn man es mit diesem Ausgabepfad aufruft.

Die Builder für SDLC und Threat Model nehmen die Präsentation aus dem letzten Commit als Vorlage, die mit den elf Einzelfolien. Nach einem Commit der neuen Fassung `git show <commit-davor>:...` verwenden.

## Stand und Grenzen

- Der Prototyp hat kein Backend. Die Architektur im Threat Model zeigt, wie die fertige App aussehen soll.
- Abweichungen vom Fallsteckbrief: Der Bedarf (Standard 14.0 m³) lässt sich ändern, und es lassen sich bis zu vier Abteile kombinieren (der Fallsteckbrief nennt sie "Boxen", in der Oberfläche heissen sie "Lagerabteil"). Die Fachregel ist unverändert: Es passt, wenn die Summe der Abteilvolumen mindestens dem Bedarf entspricht; «knapp» gilt im Bereich von ±0.7 m³.
- Grössenkatalog, Preise, Konto, Zahlungsarten, Haltefrist und Reservierungsnummer sind erfunden; die Oberfläche trägt nur die Kennzeichnung «Prototyp» in der Kopfzeile. Alle Personen sind fiktiv.
- Die UX-Dokumente stützen sich auf fünf Testrunden (docs/ux/usability-test.md); was die Unterlagen nicht hergeben, steht als «nicht notiert» oder «nicht dokumentiert» da; Testprotokolle in tests/protokolle/.
