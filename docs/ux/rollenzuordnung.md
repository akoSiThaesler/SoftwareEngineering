---
title: "Rollenzuordnung"
---

# Rollenzuordnung

> **Stand 12.12.2026, Zuordnung nach Vortragsteil.** Aufgabenbeschreibung vom 22.11.2026, Abschnitt 4: «Wer ist für welchen der fünf HCD-Schritte federführend verantwortlich? Mehrfachzuordnungen sind möglich; alle tragen die Gruppenleistung gemeinsam.» Die Einzelfragen im Fachgespräch richten sich nach dieser Tabelle. **Federführend heisst bei uns: Diese Person beantwortet die Einzelfrage zu diesem Schritt.** Mitarbeiten dürfen alle.

## Tabelle

| Schritt | Inhalt | Dokumente | Federführend | Mit dabei |
|---|---|---|---|---|
| 1 | Anforderungen erheben und dokumentieren: Persona, User Journey, User Scenarios, Anforderungen | [Persona und Szenario](persona.html) | Dustin Siffringer | |
| 2 | UX-Konzept: Interaktion, Information, Entscheidungen mit verworfenen Alternativen | [Vorher-Nachher](vorher-nachher.html) (Beispiel 4, Alternativen A, B, C) | Dustin Siffringer | |
| 3 | API, Fehler und Systemverhalten: Pflichtfälle, Fehlertexte, Rundung | [Pflichtfälle vorführen](vorfuehrung.html), [Vorher-Nachher](vorher-nachher.html) (Beispiel 3) | Leon Aissa | Luis Sayer (stellt die Pflichtfälle im Vortrag vor) |
| 4 | Interaktiver Prototyp mit API-Anbindung (math-formulas im Docker-Stack `api/`) | [Prototyp](../app/), `tests/flows.mjs` | Julian Thäsler | Luis Sayer (zeigt die Demo im Vortrag) |
| 5 | Evaluieren und iterieren: Cognitive Walkthrough, heuristische Evaluation, Usability-Test | [Cognitive Walkthrough](cognitive-walkthrough.html), [Heuristische Evaluation](heuristische-evaluation.html), [Usability-Test](usability-test.html) | Luis Sayer | Dustin Siffringer (beobachtete drei der fünf Testrunden, siehe Beobachtungsbögen) |

Jede Person steht mindestens einmal in der Spalte «Federführend»: Dustin Schritte 1 und 2, Leon Schritt 3, Julian Schritt 4, Luis Schritt 5.

## Begründung

- **Dustin, Schritte 1 und 2:** Die Schritte bauen aufeinander auf (Persona und Journey liefern die Anforderungen, die das UX-Konzept begründet). Dustin stellt sie im Vortrag vor (Titel, Persona, Journey, UX-Entscheidung).
- **Leon, Schritt 3:** Luis stellt die Pflichtfälle im Vortrag vor und kann den Schritt ebenfalls erklären.
- **Julian, Schritt 4:** technische Umsetzung des Prototyps und der automatischen Prüfungen.
- **Luis, Schritt 5:** Luis beobachtete zwei der fünf Testrunden und stellt die Evaluation im Vortrag vor (Prototyp, Demo, Usability-Test).

## Regeln für alle

- Jede Person kann zu jedem anderen Schritt in zwei Sätzen sagen: Entscheidung, verworfene Alternative, ein Pro und ein Contra. Anker- und Transferfrage gehen an die ganze Gruppe.
- Wer federführend ist, kennt den [KI-Vermerk](ki-vermerk.html) seines Schritts und kann ein Beispiel für eine verworfene oder korrigierte KI-Aussage nennen.
