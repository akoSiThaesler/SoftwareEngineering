---
title: "UX"
---

# UX-Teil

> **API-Anbindung.** Mit echter API läuft der Prototyp im Docker-Stack `api/docker-compose.yml`: Caddy liefert die App aus und leitet `/lagerraum-api/v1/cuboid/volume` an die Volumen-API des Kurses weiter (math-formulas, ein Aufruf pro Abteil); den Basic-Zugang ergänzt Caddy, der Browser sieht ihn nie. Start: `docker compose -f api/docker-compose.yml up`, dann http://localhost:8080/app/. Die Seite auf GitHub Pages ist statisch, hat keinen Server und simuliert deshalb die API (Fehlerfälle über das Vorführ-Panel). **Abweichung vom Fallsteckbrief:** Bedarf änderbar, bis zu 4 Abteile.

Fallstudie 7, Lagerraumplanung: Ein Self-Storage-Anbieter bietet ein Online-Tool, mit dem Kundinnen vor der Buchung die passende Grösse des Lagerabteils finden.

- [Persona und Szenario](persona.html): Julia Brandt, Nutzungskontext, Szenarien, User Journey, User Stories.
- [Cognitive Walkthrough](cognitive-walkthrough.html): eigener Walkthrough mit Screenshots und Befunden.
- [Testplan](testplan.html): Aufgaben, Testskript, Beobachtungsblatt.
- [Usability-Test](usability-test.html): Ergebnisse der fünf Runden, Priorisierung nach Impact und Häufigkeit, Befundtabelle, Beobachtungsbögen im Anhang.
- [Vorher-Nachher](vorher-nachher.html): fünf Beispiele mit Befund, Änderung und Begründung (das fünfte aus dem Usability-Test), die übrigen Änderungen und was nicht umgesetzt wurde.
- [Rollenzuordnung](rollenzuordnung.html): wer welchen der fünf HCD-Schritte federführend verantwortet.
- [KI-Vermerk](ki-vermerk.html): pro HCD-Schritt, wo KI eingesetzt wurde, was übernommen, verworfen und wie geprüft wurde.
- [Pflichtfälle vorführen](vorfuehrung.html): Anleitung für die Vorführungs-Schublade (`?demo`), eine Seite.
- [Prototyp öffnen](../app/)

**Stand:** Prototyp v2 (Branch `feature/hcd-v2`, 25.11.2026), 159 automatische Browser-Prüfungen. Die neue Gestaltung wurde aus drei Richtungen gewählt (A, B, C); Begründung und verworfene Alternativen stehen in [Vorher-Nachher](vorher-nachher.html). Die Ergebnisse der fünf Testrunden stehen in [Usability-Test](usability-test.html); welcher Stand getestet wurde, ist dort als offener Punkt vermerkt.
