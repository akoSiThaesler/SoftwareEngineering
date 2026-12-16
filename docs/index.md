---
title: Übersicht
---

# Lagerraum Abteil-Check

<p class="lead">Passt der Hausrat ins Lagerabteil? Ein Prototyp für einen Self-Storage-Anbieter, mit der Dokumentation aus dem UX- und dem Security-Teil des Programmentwurfs.</p>

<p><a class="btn" href="{{ '/app/' | relative_url }}">Prototyp öffnen</a></p>

Der Prototyp läuft im Browser und ist für das Handy gebaut. Die Volumen-API und die Reservierung sind simuliert, es wird nichts gebucht. Mit <a href="{{ '/app/?demo' | relative_url }}">Vorführung</a> lassen sich die Pflichtfälle laden und Fehler auslösen.

## Dokumentation

<ul class="cards">
  <li><a href="{{ '/ux/persona.html' | relative_url }}"><strong>Persona und Szenario</strong><span>Julia Brandt, Nutzungskontext, Ist- und Soll-Szenario, User Journey, User Stories.</span></a></li>
  <li><a href="{{ '/ux/cognitive-walkthrough.html' | relative_url }}"><strong>Cognitive Walkthrough</strong><span>Eigener Walkthrough in fünf Schritten mit Screenshots und neun Befunden.</span></a></li>
  <li><a href="{{ '/ux/testplan.html' | relative_url }}"><strong>Testplan</strong><span>Drei neutrale Aufgaben, Testskript, Beobachtungsblatt und Auswertung.</span></a></li>
  <li><a href="{{ '/ux/usability-test.html' | relative_url }}"><strong>Usability-Test</strong><span>Ergebnisse der fünf Testrunden: Befunde, Priorisierung nach Impact und Häufigkeit, Entscheidungen und die Beobachtungsbögen.</span></a></li>
  <li><a href="{{ '/ux/vorher-nachher.html' | relative_url }}"><strong>Vorher-Nachher</strong><span>Sechs Beispiele von v1 zu v2 mit Befund, Änderung und Begründung, darunter die neue Gestaltung mit den verworfenen Alternativen; dazu die übrigen Änderungen und was nicht umgesetzt wurde.</span></a></li>
  <li><a href="{{ '/ux/rollenzuordnung.html' | relative_url }}"><strong>Rollenzuordnung</strong><span>Wer welchen der fünf HCD-Schritte federführend verantwortet.</span></a></li>
  <li><a href="{{ '/ux/ki-vermerk.html' | relative_url }}"><strong>KI-Vermerk</strong><span>Pro HCD-Schritt: wo KI eingesetzt wurde, was übernommen, verworfen und wie geprüft wurde.</span></a></li>
  <li><a href="{{ '/ux/vorfuehrung.html' | relative_url }}"><strong>Pflichtfälle vorführen</strong><span>Eine Seite: Schublade öffnen, die sechs Pflichtfälle und die Fehlerfälle mit erwartetem Ergebnis.</span></a></li>
  <li><a href="{{ '/threat-model/' | relative_url }}"><strong>Threat Model</strong><span>Benutzerkonto und Login: Datenflüsse, Trust Boundaries, Bedrohungen und was die fertige App dagegen tut.</span></a></li>
  <li><a href="{{ '/threat-model/sdlc.html' | relative_url }}"><strong>SDLC-Skizze</strong><span>Was der KI-Agent macht, was die Pipeline prüft und was ein Mensch entscheidet, mit drei Gates.</span></a></li>
  <li><a href="https://github.com/akoSiThaesler/SoftwareEngineering/tree/main/devops/traefik-poc"><strong>DevOps: Traefik-PoC</strong><span>Reverse-Proxy vor der Volumen-API, mit Konfiguration, Prüfskript und Beleg.</span></a></li>
  <li><a href="{{ '/praesentation/Modulpraesentation.pdf' | relative_url }}"><strong>Präsentation</strong><span>Die Folien vom 18.12.2026 als PDF.</span></a></li>
</ul>

## Stand

- **Prototyp:** v2 (Branch `feature/hcd-v2`, 25.11.2026), überarbeitet nach dem Cognitive Walkthrough und einem Code-Review, mit neuer Gestaltung. Ablauf von der Wahl des Lagerabteils bis zur Reservierung, mit Konto, Ändern und Stornieren. 159 automatische Browser-Prüfungen laufen durch, darunter die Pflichtfälle aus dem Fallsteckbrief (Normalfall, Grenzwert, knapp darunter und darüber, ungültige Eingabe, API-Fehler, Rundung) und die Ränder der Knappzone. Mit `?demo` erscheint die Vorführungs-Schublade, die jeden Pflichtfall mit einem Tipp lädt.
- **Abweichungen vom Fallsteckbrief:** Der Steckbrief setzt den Bedarf auf 14.0 m³ fest und nennt 1 oder 2 Boxen. Der Prototyp lässt den Bedarf ändern und bis zu vier Abteile kombinieren. Grössenkatalog, Preise, Konto, Zahlungsarten, Haltefrist und Reservierungsnummer sind erfunden; die Kopfzeile zeigt "Prototyp".
- **Gestaltung:** Aus drei Richtungen (A: ruhiges Lineal, B: gezeichnete Füllszene, C: Antwort als Satz in Umzugskartons) haben drei KI-Beurteilungen und Julian Thäsler C gewählt, ergänzt um das Lineal aus A. Begründung und verworfene Alternativen: [Vorher-Nachher](ux/vorher-nachher.html).
- **Begriff:** Der Fallsteckbrief nennt die Mieteinheiten "Boxen"; in der Oberfläche heissen sie "Lagerabteil", weil "Box" im Test als Umzugskarton verstanden wurde.
- **UX-Dokumente:** Die Ergebnisse der fünf Testrunden stehen im [Usability-Test](ux/usability-test.html). Die Persona selbst ist noch nicht mit Zielpersonen validiert: «[Gruppe bestätigen: Interviews durchgeführt?]»
- **Threat Model:** Stand 14.12.2026. Konto, Login und Reservierung sind im Prototyp nicht gebaut, nur die Volumen-API läuft im Docker-Stack `api/`; die Architektur der fertigen App ist eine Annahme.
