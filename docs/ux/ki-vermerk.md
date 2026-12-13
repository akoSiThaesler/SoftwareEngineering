---
title: "KI-Vermerk"
---

# KI-Vermerk pro Schritt

> **Stand (12.12.2026).** Aufgabenbeschreibung vom 22.11.: Bewertet wird nicht, wie viel oder wie wenig wir KI nutzen, sondern ob wir erklären können, welche Rolle sie in einem Schritt gespielt hat und wie wir die Qualität sichergestellt haben. Dieser Vermerk nennt nur, was wir belegen können.

**Eingesetzte KI:** Claude (Anthropic) in der Anwendung Claude Code, eingesetzt von der Gruppe. Jede Prüfung durch dieselbe KI ist **keine unabhängige Prüfung**; was wir selbst nachgerechnet, gelesen oder getestet haben, steht je Schritt unter «Wie geprüft».

## Schritt 1: Anforderungen erheben und dokumentieren

- **Wo eingesetzt:** Am 16.11.2026 hat Claude im Arbeitsentwurf der Anforderungsdokumentation Persona-Vertiefung, Journey-Zellen, Szenarien und Anforderungen entworfen (Arbeitsordner der Gruppe, nicht im Repo). Wer welche Teile von Persona, Szenario und Journey danach überarbeitet hat, ist nicht einzeln dokumentiert.
- **Übernommen:** die Persona-Felder und Journey-Zeilen als Struktur, die Fakten des Fallsteckbriefs unverändert.
- **Verworfen:** das Hauptszenario genau auf 14.00 m³ (wirkt konstruiert: niemand tippt zufällig den Grenzwert; das knappe Verfehlen ist der realistischere Fall; Hauptszenario liegt bei 13.60 m³).
- **Angepasst:** die Persona-Vertiefung (Erstkundin, abends am Handy, Preis, kein Konto) war nicht belegt; sie gilt als Annahme, nicht als Befund. «Der halbe Kubikmeter» wurde zu den letzten 0.7 m³, weil die Knappzone ±0.7 m³ beträgt.
- **Wie geprüft:** jede Anforderung auf ihre Herkunft (Persona, Journey-Zelle, Szenario) gelesen, Zahlen nachgerechnet. **Nicht geprüft:** ob echte Menschen wie Julia denken.

## Schritt 2: UX-Konzept

- **Wo eingesetzt:** Gestaltungsvarianten mit Mockups, Pro und Contra und die Entscheidungen. Für v2 hat die Gruppe die neue Gestaltung aus drei Richtungen (A ruhiges Lineal, B gezeichnete Füllszene, C Antwort als Satz in Umzugskartons) gewählt; drei KI-Beurteilungen (aus Sicht von Julia, der Gestaltung und der Prüfung) haben sie vorab verglichen. Gewählt hat die Gruppe: C, ergänzt um das Lineal aus A ([Vorher-Nachher](vorher-nachher.html), Beispiel 4).
- **Übernommen:** C als Grundlage, das Lineal und die grosse Lücke aus A.
- **Verworfen:** A und B als Ganzes (A: die Zahl steht in m³, die Kartons klein darunter; B: Warnstreifen und Vollbild-Bänder wirken billig, die Szene wirkt genauer, als die Regel ist). Im Arbeitsentwurf ausserdem: Box-Katalog mit widersprüchlichen Namen (L kleiner als M) und Schweizer Schreibung in den Mockups.
- **Wie geprüft:** Die Bewertungen (Persona 22 / 21 / 16 Punkte) sind KI-Urteile, kein Test. Die Gestaltung von v2 ist an keiner Person erprobt: Der [Usability-Test](usability-test.html) lief mit der Alpha-Version.

## Schritt 3: API, Fehler und Systemverhalten

- **Wo eingesetzt:** Tabelle der sechs Pflichtfälle, Zuordnung von Fehlerzuständen zu Texten, Rundungs- und Anzeigeregel, Code des Prototyps für Fehler und Rundung.
- **Übernommen:** Anzeigeregel «nie über 14.0 runden»: Die Summe wird mit so vielen Stellen angezeigt, dass Anzeige und Urteil nicht widersprechen (13.996 wird nie zu «14.0»). Fehlerzustand «Keine Verbindung» mit «Nochmal prüfen» ([Vorher-Nachher](vorher-nachher.html), Beispiel 3).
- **Verworfen:** ein Rundungsbeispiel, das den Pflichtfall gar nicht zeigte (13.96 mit zwei Stellen: berechneter und angezeigter Wert sind gleich); direkter Vergleich von Fliesskommazahlen (1.0 × 1.0 × 2.6 + 1.0 × 3.0 × 3.8 ergibt 13.999999999999998 und meldete «passt nicht»).
- **Wie geprüft:** Summen der Pflichtfälle mit Python nachgerechnet; die Pflichtfälle laufen als Vorführ-Presets und sind in `tests/flows.mjs` geprüft (Lauf vom 13.12.2026: 159 von 159 bestanden, Protokoll `tests/protokolle/2026-12-13-v2.txt`). Die echte API: Lauf vom 13.12.2026 gegen den Docker-Stack (`api/`), alle fünf Pflichtfall-Presets mit richtigem Urteil aus math-formulas, Protokoll `tests/protokolle/2026-12-13-live-api.txt`. Dabei fiel auf, dass die API mit double rechnet (3.0 × 3.8 = 11.399999999999999); die App rundet jedes Volumen auf 6 Nachkommastellen, bevor sie summiert, damit ein exakter Grenzwert nicht unter 14.0 kippt.

## Schritt 4: Interaktiver Prototyp

- **Wo eingesetzt:** Der Code von v2 (`docs/app/index.html`), die Vorführungs-Schublade, die automatischen Prüfungen und die Korrekturen (Walkthrough-Befunde CW01 bis CW09, Review-Befunde F1 bis F15, am 11.12. der Dezimalkomma-Fehler) hat Claude geschrieben, jeweils auf Anweisung der Gruppe.
- **Übernommen:** ein einzelnes HTML-Frontend; Entscheidung der Gruppe vom 24.11.2026: Bedarf änderbar und bis zu vier Abteile bleiben. Seit 13.12.2026 ruft es im Docker-Stack (`api/`) die echte Volumen-API auf; Caddy hält den Zugang. Auf GitHub Pages und in den automatischen Tests ist die API simuliert.
- **Verworfen:** ein Backend in der veröffentlichten App (Zugang wäre im Browser lesbar); im Review der Gestaltung die «Vollbild-Bänder» und Kisten-Zeichnungen von v1.
- **Wie geprüft:** 159 automatische Browser-Prüfungen in `tests/flows.mjs` (Lauf vom 12.12.2026: alle bestanden; mit zurückgenommener Korrektur B1 schlagen genau die zwei Komma-Prüfungen fehl, Protokolle in `tests/protokolle/`), Sichtkontrolle der Bildpaare durch die KI. **Nicht geprüft:** Bedienung auf einem echten Handy.

## Schritt 5: Evaluieren und iterieren

- **Wo eingesetzt:** Die heuristische Evaluation nach Nielsen hat ein KI-Assistent erstellt (HE01 bis HE10, 7.12.2026; Vermerk in [Heuristische Evaluation](heuristische-evaluation.html)). Cognitive Walkthrough und Usability-Test hat die Gruppe durchgeführt, mit Testpersonen aus anderen Gruppen. Erst danach kam KI zum Einsatz: Aus den Befunden der Menschen hat sie Verbesserungsvorschläge entworfen und die Korrektur B1 (Code und Test) umgesetzt; die Priorisierung hat die Gruppe entschieden.
- **Übernommen:** aus den Vorschlägen die Korrektur B1 (Dezimalkomma) und die Erklärzeile unter dem Urteil (U1).
- **Verworfen oder offen gelassen:** Ein Vorschlag zu U3 ging von einer «Schaltfläche ohne Hinweis» aus; der Abgleich mit dem Code zeigte, dass am Limit eine Zeile steht, also verworfen. Über U2, U3 und U6 entscheidet die Gruppe; bis zur Abgabe sind sie nicht umgesetzt.
- **Wie geprüft:** Vorschläge gegen die Befunde und den Code gelesen, B1 mit und ohne Korrektur mit `tests/flows.mjs` ausgeführt (Protokolle in `tests/protokolle/`). Beobachtungen und Befunde stammen von der Gruppe und den Testpersonen aus anderen Gruppen.

## Was die Gruppe im Fachgespräch sagen können muss

- Welche Entscheidung die KI vorgeschlagen hat und warum wir sie übernommen, geändert oder verworfen haben, mindestens ein Beispiel pro Person aus dem eigenen Schritt ([Rollenzuordnung](rollenzuordnung.html)).
- Warum eine KI-Prüfung durch dieselbe KI keine unabhängige Prüfung ist und was wir stattdessen getan haben (nachrechnen, Code lesen, Tests ausführen, Test mit Personen).
