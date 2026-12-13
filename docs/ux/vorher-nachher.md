---
title: "Vorher-Nachher"
---

# Vorher-Nachher: was nach dem Cognitive Walkthrough geändert wurde

> **Stand (12.12.2026):** Fünf Beispiele mit Bild, vier aus Walkthrough, Review und Redesign und eines aus dem Usability-Test ([Beispiel 5](#beispiel-5-das-dezimalkomma-beim-stepper-u-test-r3)), danach die übrigen sichtbaren Änderungen und was wir nicht umgesetzt haben. **v1** ist der Prototyp mit dem Commit `2d8b39e` (23.11.2026), den unser [Cognitive Walkthrough](cognitive-walkthrough.html) geprüft hat. **v2** ist der Stand im Branch `feature/hcd-v2` vom 25.11.2026; im Usability-Test lief eine **Alpha-Version** (Bilder im [Usability-Test](usability-test.html), Abschnitt 1). Die Befunde der Beispiele 1 bis 4 sind Experten-Urteile (Beispiel 1 mit einer Beobachtung); die Ergebnisse des Usability-Tests stehen in [Usability-Test](usability-test.html), Beispiel 5 ist der erste daraus umgesetzte Befund.

Die Bilder erzeugt `tools/vorher-nachher.mjs`: Es bringt v1 (per `git show`) und v2 in denselben Zustand (390 × 664 px) und schneidet beide auf dasselbe Rechteck, ohne die Tab-Leiste.

## Beispiel 1: Der Begriff "Box" (AB)

**Versionsstand:** v1 (Commit `2d8b39e`, 23.11.2026) → v2 (Branch `feature/hcd-v2`, 25.11.2026)

**Befund:** AB, Test durch ein Gruppenmitglied am 25.11.2026, Schweregrad Hoch, weil er in die Irre führt, was verkauft wird. Er las "Box" als Umzugskarton zum Kaufen und nicht als gemietete Lagerfläche. Das ist eine Beobachtung an einer Person, nicht nur eine Vermutung aus dem Walkthrough.

<div class="vn">
<figure><img src="img/vn/AB-vorher.png" alt="v1: Überschrift Box 1, darunter Karten mit Würfel-Zeichnungen für Grösse S, M und L"><figcaption>Abb. 1: Vorher (v1). "Box 1" und Würfel-Zeichnungen.</figcaption></figure>
<figure><img src="img/vn/AB-nachher.png" alt="v2: Überschrift Welches Abteil, Karten mit Rolltor-Abteil neben einer Person und Vergleichszeilen wie begehbarer Schrank"><figcaption>Abb. 2: Nachher (v2). "Welches Abteil?", Abteil mit Rolltor, Vergleichszeile.</figcaption></figure>
</div>

**Änderung:** Die Oberfläche sagt "Lagerabteil" und "Abteil" statt "Box" (z. B. "Passt dein Hausrat ins Lagerabteil?", "Zweites Abteil dazunehmen", "Deine Abteile sind ab … bereit"). Jede Grösse zeigt ein Abteil mit Rolltor neben der Person (1.62 m) und eine Vergleichszeile: "≈ begehbarer Schrank", "≈ kleines Kellerabteil", "≈ Kellerabteil", "≈ halbe Garage". Die Vergleiche gehen von der Grundfläche aus und sind unsere Annahme. Umzugskartons bleiben die Einheit für Mengen.

**Begründung:** Das Wort muss das meinen, was Julia mietet (Nielsen: Übereinstimmung zwischen System und realer Welt). Sie ist zum ersten Mal bei Self-Storage und denkt in Umzugskartons (Persona: "Ich kenne Umzugskartons, keine Kubikmeter"); für sie ist "Box" naheliegend ein Karton. Ein Rolltor und der Vergleich mit Keller und Garage geben ihr eine Vorstellung vom Raum. Wo wir den Fallsteckbrief zitieren, bleibt das Wort "Box".

**Ergebnis aus den Bögen:** Auf den Bögen steht «Box» in den Notizen (R1 «Boxenlimit», R2 «4 Boxen», R4 «Boxanzahl», R5 «perfekten Boxen»), R4 schreibt zugleich «Abteile sind egal».

## Beispiel 2: Der Hinweis zu "knapp" und die Reihenfolge der Lösungen (CW04)

**Versionsstand:** v1 (Commit `2d8b39e`, 23.11.2026) → v2 (Branch `feature/hcd-v2`, 25.11.2026)

**Befund:** CW04, eigener Cognitive Walkthrough, Schweregrad Mittel. "Vielleicht lohnt sich Nachmessen" setzt voraus, dass Julia gemessen hat. Ihre 14.0 m³ stammen aber aus dem Umzugsrechner der Spedition.

<div class="vn">
<figure><img src="img/vn/CW04-vorher.png" alt="v1: gelber Hinweis Knappes Ergebnis, Entscheidend ist der exakte Wert, Vielleicht lohnt sich Nachmessen"><figcaption>Abb. 3: Vorher (v1). 13.6 m³ bei 14.0 m³ Bedarf: Der Hinweis rät zum Nachmessen.</figcaption></figure>
<figure><img src="img/vn/CW04-nachher.png" alt="v2: roter Hinweis Fallen 0.4 m³ weg, reicht es. Prüf deine Liste; darunter Ergebnis teilen und So passt es"><figcaption>Abb. 4: Nachher (v2). Gleicher Fall: Der Hinweis nennt, was Julia prüfen kann.</figcaption></figure>
</div>

**Änderung:** Der Hinweis sagt in zwei kurzen Sätzen, was zu tun ist ("Fallen 0.4 m³ weg, reicht es. Prüf deine Liste: Ist etwas dabei, das nicht sicher mitkommt?"). Die Legende unter dem Lineal erklärt: "Hier kann eine Schätzung schon danebenliegen." Unter "So passt es" steht die kleinste Lösung zuerst, mit dem Mehrpreis ("Abteil 2 durch Grösse S ersetzen, +4 € pro Monat"); die Lösung mit Reserve folgt als "Mit Reserve".

**Begründung:** Julia hat 0.7 m³ offen (Waschmaschine, Teppich, Stehlampe), genau die Breite der Knappzone; "knapp" heisst für sie, ob die Waschmaschine mitkommt. Der Text spricht jetzt von dieser Lage statt von einer Messung (Nielsen: Übereinstimmung zwischen System und realer Welt). Zur Reihenfolge haben wir am 25.11.2026 entschieden: Die kleinste Lösung steht zuerst, weil Julia nicht mehr bezahlen will als nötig. Verworfen: die frühere Reihenfolge mit der grösseren Box zuerst.

**Ergebnis aus den Bögen:** Zur Ergebnisansicht notieren R5 («automatischer Vorschlag für einen Karton, der noch fehlt, um das Limit zu erreichen») und R2 («Prüfbild too much»).

## Beispiel 3: Unerwartete Antwort der Volumen-API (F1)

**Versionsstand:** v1 (Commit `2d8b39e`, 23.11.2026) → v2 (Branch `feature/hcd-v2`, 25.11.2026)

**Befund:** F1, Code-Review des Prototyps, Schweregrad Wichtig. Liefert die Volumen-API etwas Unerwartetes (hier der Text "13.98" statt der Zahl), bleibt die App auf "Wird geprüft …" stehen. Julia sieht keine Meldung und kann nur die Seite neu laden. Das Skript erzeugt den Zustand, indem es die Antwort der API im Test ersetzt.

<div class="vn">
<figure><img src="img/vn/F1-vorher.png" alt="v1: Knopf Wird geprüft ... bleibt grau und gesperrt, keine Meldung"><figcaption>Abb. 5: Vorher (v1). Nach 2.5 s steht der Knopf noch auf "Wird geprüft …".</figcaption></figure>
<figure><img src="img/vn/F1-nachher.png" alt="v2: rote Meldung Keine Verbindung, Deine Eingaben sind gespeichert, und der Knopf Nochmal prüfen"><figcaption>Abb. 6: Nachher (v2). Gleiche Antwort: Meldung und "Nochmal prüfen".</figcaption></figure>
</div>

**Änderung:** Die App akzeptiert nur eine endliche Zahl über 0 als Volumen. Jede andere Antwort führt zu "Keine Verbindung. Deine Eingaben sind gespeichert. Versuch es gleich nochmal." mit dem Knopf "Nochmal prüfen".

**Begründung:** Julia soll im Funkloch oder bei einem Serverfehler nichts verlieren (Persona, User Story US-5). Eine Seite ohne Rückmeldung verletzt "Sichtbarkeit des Systemstatus"; die Meldung sagt ihr, was sie tun kann (Nielsen: Hilfe beim Erkennen und Beheben von Fehlern).

**Ergebnis aus den Bögen:** Im Test nicht auslösbar, weil die API dort korrekt antwortete. Gezeigt wird der Fall in der Vorführung (Schalter "API-Fehler", siehe [Pflichtfälle vorführen](vorfuehrung.html)).

## Beispiel 4: Das neue Gesicht des Ergebnisses (Redesign)

**Versionsstand:** v1 (Commit `2d8b39e`, 23.11.2026) → v2 (Branch `feature/hcd-v2`, 25.11.2026)

**Befund:** Unser eigenes Urteil zu v2 vor dem Redesign: "nicht wirklich gut, etwas billig". Die Prüfung der Gestaltung nannte drei Warnsignale für ein einziges "knapp" (Band, Kasten mit Warnstreifen, gestreifter Balken), zwei Schriftstimmen und Kisten-Zeichnungen wie Clip-Art. Ein Critique- und Audit-Durchgang fand sieben Punkte mit Schweregrad Wichtig, darunter: Die Grössenwahl liegt am Start unter dem sichtbaren Bereich, und "Passt nicht, knapp" sieht aus wie "Passt nicht".

<div class="vn">
<figure><img src="img/vn/RD-vorher.png" alt="v1: Ergebnis 13.6 m³ mit rotem Vollbild-Band Passt nicht, knapp, Liste So könnte es passen und gelbem Hinweis mit Warnstreifen"><figcaption>Abb. 7: Vorher (v1). Rotes Band, Warnstreifen, drei Meldungsflächen.</figcaption></figure>
<figure><img src="img/vn/RD-nachher.png" alt="v2: Statuszeile Passt nicht, knapp, Satz Fast. Es fehlen etwa 5 Umzugskartons, Lineal mit Knappzone, Kartonraster"><figcaption>Abb. 8: Nachher (v2). Ein Satz in Kartons, ein Lineal mit der Knappzone, Kartonraster.</figcaption></figure>
</div>

**Änderung:** Eine Gestaltung, die wir aus drei Richtungen gewählt haben (Variante C mit dem Lineal aus A). Der Satz zuerst: Eine Statuszeile (Wort, Symbol, Farbe, Quadrat voll oder halb) und ein Satz in Kartons ("Fast. Es fehlen etwa 5 Umzugskartons."). Darunter die Lücke als grosse Zahl, das Lineal mit Bedarf und Knappzone (13.3 bis 14.7 m³), das Kartonraster je Abteil und die Rechnung eingeklappt. Eine Aktionsfarbe (Petrol), eine Schrift; Streifen und Vollbild-Bänder sind weg.

**Begründung:** Die Gruppe hat die Richtungen verglichen, unterstützt durch drei KI-Beurteilungen (Nutzerin, Handwerk, Prüfung).

- **Gewählt, C:** Julia denkt in Kartons und liest müde; C beantwortet in einem Satz und führt zu einer Handlung (Persona-Bewertung: 22 von 25 Punkten, vor B mit 21 und A mit 16). C entfernt jedes der genannten Warnsignale (Handwerk: Rang 1). Aus A, dem Favoriten der Prüfungs-Bewertung, übernehmen wir das Lineal und die grosse Lücke, weil sie bei den Pflichtfällen den genauen Wert gegen die Knappzone zeigen.
- **Verworfen, A "Schweizer Ruhe":** Ruhig und genau, aber die grosse Zahl steht in m³ und die Kartons klein darunter (Persona: 2 von 5 bei "ihre Einheit"); ohne Zeichnungen wirkt es karg.
- **Verworfen, B "Füllszene":** Am schnellsten zu lesen, aber es behält Warnstreifen und Vollbild-Bänder, also das, was billig wirkt; die Szene wirkt genauer, als die Regel ist (nur das Volumen zählt).

**Ergebnis aus den Bögen:** Zur Ergebnisansicht stehen R2 («‹Grosses Passt› lässt vermuten, dass Reservierung done ist»; «Prüfbild too much») und R3 («visuelle Anzeige vom Lager ist irreführend, da 2D»); beide beziehen sich auf die Alpha-Version.

## Beispiel 5: Das Dezimalkomma beim Stepper (U-Test R3)

**Versionsstand:** v2 (Branch `feature/hcd-v2`, Stand 25.11.2026) → v2 mit Korrektur (11.12.2026)

**Befund:** U-Test Runde 3 ([Usability-Test](usability-test.html), Befund B1), Beobachtung der Testperson: «15,5 wird zu 15.5 bei +/−». Impact hoch (Einordnung wie im Usability-Test, Befund B1): Der Wert bleibt gleich, aber das Feld wechselt das Format, während die Person damit arbeitet. Anders als die Beispiele 1 bis 4 stammt dieser Befund aus einem Test mit einer Person und nicht aus einem Experten-Urteil. Ursache: `stepNeed()` schrieb den Wert immer mit einem Punkt zurück, obwohl das Feld das Komma annimmt.

<div class="vn">
<figure><img src="img/vn/DK-vorher.png" alt="Bedarfsfeld nach Eingabe 15,5 und Tippen auf Plus: Das Feld zeigt 16.0 mit Punkt"><figcaption>Abb. 9: Vorher. Eingabe «15,5», ein Tipp auf «+»: das Feld zeigt «16.0».</figcaption></figure>
<figure><img src="img/vn/DK-nachher.png" alt="Bedarfsfeld nach Eingabe 15,5 und Tippen auf Plus: Das Feld zeigt 16,0 mit Komma"><figcaption>Abb. 10: Nachher. Gleiche Eingabe, das Feld zeigt «16,0».</figcaption></figure>
</div>

**Änderung:** Die Schrittknöpfe behalten das Trennzeichen, das die Person getippt hat: Mit Komma bleibt es beim Komma («15,5» → «16,0»), mit Punkt beim Punkt («15.5» → «16.0»). Wer nichts getippt hat, sieht wie bisher den Punkt. Eine Zeile in `stepNeed()` (`docs/app/index.html`); die Anzeige an anderen Stellen der App ist unverändert.

**Begründung:** Wer mit Komma tippt, soll nicht merken, dass die App anders rechnet oder schreibt (Nielsen: Übereinstimmung zwischen System und realer Welt, Konsistenz). Verworfen: überall auf das Komma umstellen; das ändert die Anzeige der Ergebnisse («14.0 m³») in der ganzen App und ist für einen Befund aus einer Runde zu viel.

**Geprüft:** `tests/flows.mjs` hat drei neue Prüfungen («U-Test R3 …»): Vor der Änderung schlugen die beiden mit dem Komma fehl (16.0 statt 16,0; 15.0 statt 15,0), danach bestehen alle; die Prüfung mit dem Punkt bestand vorher und nachher. Protokolle vom 12.12.2026: `tests/protokolle/2026-12-12-ohne-korrektur-B1.txt` (157 bestanden, 2 fehlgeschlagen) und `tests/protokolle/2026-12-12-v2.txt` (159 bestanden).

## Weitere Änderungen

| ID | Befund | Änderung |
|---|---|---|
| CW01 | Vorschlag "Grösse XL" steht vor jeder Eingabe. | Kein Vorschlag am Start; die Reserve-Option steht im Ergebnis unter "Mit Reserve". |
| CW02 | Die Figur neben den Karten sieht wie ein "i" aus. | Beschriftet mit "1.62 m". |
| CW03 | "Eigene Masse eingeben" steht erst nach vier grossen Karten; nach der Eingabe sagt die Leiste nur "Volumen nach dem Prüfen". | Jedes Abteil hat den Umschalter "Grösse wählen / Eigene Masse"; sind alle Werte gültig, steht sofort die Summe; ein fehlender Wert wird mit Abteil und Feld genannt ("Zum Feld"). |
| CW05 | "Trotzdem reservieren" klingt nach Abraten. | Immer "Reservieren", mit dem Monatspreis. |
| CW06 | Die Fehlerzeile im Formular bleibt nach dem Ausfüllen stehen (v1: "Bitte prüfen: Einlagern ab, Name, E-Mail"). | Zeile und Feldfehler verschwinden, sobald das Feld gültig ist. |
| CW07 | Datumsfeld im Browserformat ohne Hinweis. | Textfeld "TT.MM.JJJJ"; ein unmögliches Datum nennt das Format. |
| CW08 | "Neue Prüfung starten" und "Reservierung stornieren" sind gleich leise Links. | "Neue Berechnung, Reservierung bleibt bestehen"; Stornieren steht rot am Ende der Liste, die Rückfrage bleibt. |
| CW09 | Tab "Anmelden", obwohl kein Konto nötig ist. | Tab "Konto"; "Ein Konto ist freiwillig." |
| F9 | Die Differenz rundet auf eine Stelle (14.71 zeigt "Reserve 0.7"). | Zwei Stellen: "Reserve 0.71 m³"; bei 13.98 steht "Es fehlt weniger als 1 Umzugskarton". |
| F11 | Ein Tabwechsel löscht die laufende Eingabe. | Die Eingabe bleibt erhalten, auch nach einem Neuladen auf dem Ergebnis oder dem Formular. |
| U1 (U-Test R1, R2) | Nach einem übernommenen Vorschlag prüft die App neu, ohne zu sagen warum; «Passt» wirkt wie fertig. | Unter dem Urteil steht «Neu geprüft, weil wir mit dem genauen Wert rechnen.» (nur nach einem übernommenen Vorschlag, nicht nach der ersten Prüfung); ohne die Zeile schlagen die Prüfungen in `tests/flows.mjs` fehl. Kein Bildpaar. |
| Prüfung | Ein Ergebnis, das erst nach einem Tabwechsel eintrifft, riss Julia aus der Seite. | Hinweis "Ergebnis ist da: unter «Prüfen»", keine Umleitung. |
| Prüfung | Bei einer ungültigen Höhe stand "Grösse oder Masse fehlt noch". | Die Leiste nennt den Fehler ("Abteil 1: Höhe muss grösser als 0 sein") mit "Zum Feld". |
| Prüfung | Die Bestätigung nennt keinen Übergabeort und widerspricht sich bei der Frist. | Eine Aussage zur Frist; Übergabe mit Adresse, Zeiten und Telefon (erfunden); Kalendereintrag mit Ort. |

Technische Änderungen (lokale Schriften, gespeicherte Daten, Zugänglichkeit, Prüfungen) stehen im Code-Review und in der README.

## Nicht umgesetzt

| Befund | Grund |
|---|---|
| Bedarf änderbar und bis zu vier Abteile statt fester 14.0 m³ und 1 bis 2 Boxen (Wort des Fallsteckbriefs) | Wir haben es bewusst beibehalten. Julias 14.0 m³ sind eine Schätzung der Spedition, 0.7 m³ davon sind offen (Persona); der Bedarf muss sich deshalb ändern lassen, und die Knappzone folgt ihm. Die Abweichung ist im Walkthrough, im Testplan und in der README genannt. |
| Frage, ob 13.3 und 14.7 m³ als "knapp" zählen | Die Frage an die Dozierenden ist offen. Der Code zählt sie dazu; die automatischen Prüfungen halten das fest. |
| Beispiel-Markierungen in der Oberfläche | Entfernt, damit der Prototyp realistisch wirkt; die Kopfzeile zeigt "Prototyp". Die erfundenen Werte (Katalog, Preise, Übergabeort, 1 Karton = 0.08 m³) stehen in den Dokumenten. |
| Vorführungs-Schublade auf der veröffentlichten Seite | Bleibt hinter `?demo` und `?test`, weil wir die Pflichtfälle damit vorführen. |
| HE02 (heuristische Evaluation, klein): Zahlungsart zeigt ohne Konto gespeicherte Karten und Konten | Nicht geändert. Die Angaben sind Beispieldaten des simulierten Formulars; nichts wird gebucht und niemand zahlt. Die Änderung greift in das Reservierungsformular und die automatischen Prüfungen ein; dafür fehlt vor der Abgabe die Zeit (Annahme des Teams). **Risiko:** Es wirkt, als kenne die App Julias Zahlungsmittel, obwohl sie nicht angemeldet ist. **Gegenmassnahme:** bei der Vorführung sagen, dass die Zahlungsarten Beispieldaten sind; offener Vorschlag der Evaluation: ohne Konto nur «Rechnung per E-Mail». |
| HE03 (heuristische Evaluation, klein): Bei «Passt nicht, knapp» liegt die Lösung etwa 800 px unter dem Urteil; die einzige Schaltfläche heisst «Auswahl ändern» | Nicht geändert. Das Ergebnis hat seit dem Redesign (Beispiel 4) einen Satz, ein Lineal und eine Hauptaktion; eine zweite Schaltfläche verändert diese Ordnung und ist an niemandem erprobt (die Bögen sagen zum Weg zur Lösung nichts). Die Begründung ist eine Annahme des Teams. **Risiko:** Der wichtigste Weg der Vorführung braucht zwei Wischer. **Gegenmassnahme:** offen; Vorschlag der Evaluation ist ein Satz mit Link direkt unter dem Urteil. |
| HE09 (heuristische Evaluation, klein): Vorgewählt ist «Kleinste Lösung, knapp» mit 0.0 m³ Reserve | Nicht geändert. Das ist unsere Entscheidung vom 25.11.2026 (Beispiel 2): Die kleinste Lösung steht zuerst, weil Julia nicht mehr bezahlen will als nötig; «Mit Reserve» folgt darunter. Die Evaluation empfiehlt, sie neu zu bewerten; die Gruppe bleibt bei der Entscheidung. **Risiko:** Ein Tipp ohne Reserve kann Julia in das Problem führen, das sie vermeiden will (Persona: 0.7 m³ offen). |

## KI-Vermerk

Die Änderungen an der App, die Bilder und diesen Text haben wir mit einem KI-Assistenten erstellt, ausgehend von unserem eigenen Cognitive Walkthrough und einer Durchsicht des Prototyps. Die neue Gestaltung haben drei KI-Beurteilungen aus Sicht von Julia, der Gestaltung und der Prüfung verglichen; gewählt hat die Gruppe. Die Hinweistexte in v2 sind nicht an Menschen erprobt; die Umbenennung von "Box" in "Lagerabteil" geht auf die Beobachtung eines Gruppenmitglieds zurück. Geprüft wurde mit den 159 automatischen Browser-Prüfungen in `tests/flows.mjs` (Lauf vom 12.12.2026: alle bestanden, Protokoll `tests/protokolle/2026-12-12-v2.txt`) und einer Sichtkontrolle der Bildpaare durch den Assistenten. Beispiel 5 (Code, Test, Bildpaar) hat der Assistent am 11.12.2026 erstellt; der Befund stammt aus dem Test der Gruppe.
