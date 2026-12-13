---
title: "Heuristische Evaluation"
---

# Heuristische Evaluation: Prototyp "Lagerraum Abteil-Check" (v2)

> **Stand (7.12.2026):** Version v2 (Branch `feature/hcd-v2`, noch nicht committet). Methode: Experten-Review gegen die 10 Usability-Heuristiken von Nielsen (Namen wie im Kurs), durchgeführt von einem KI-Assistenten am laufenden Prototyp. Gerät: Handy-Viewport 390 × 664 px. Es haben keine Testpersonen mitgewirkt; alle Befunde sind Experten-Urteile. Schweregrad nach Nielsen: 0 kein Problem, 1 kosmetisch, 2 klein, 3 gross, 4 Katastrophe.

Geprüft wurden der Hauptablauf (Bedarf, Abteil wählen, zweites Abteil mit eigenen Massen, Ergebnis inklusive "knapp", reservieren, Reservierung ändern und stornieren, Konto) und alle sechs Pflichtfälle über `?demo` ([Pflichtfälle vorführen](vorfuehrung.html)). Der [Cognitive Walkthrough](cognitive-walkthrough.html) (CW01 bis CW09, auf v1) und das [Vorher-Nachher](vorher-nachher.html) werden nicht wiederholt. Hier steht, was in v2 noch auffällt.

## Befunde

Ergebnis: **kein Befund mit Schweregrad 3 oder 4**, drei kleine (2) und sieben kosmetische (1). Die Bilder stehen unter der Tabelle.

| ID | Heuristik | Befund (was, wo) | Schweregrad | Empfehlung | Bezug |
|---|---|---|---|---|---|
| HE01 | 4 Konsistenz und Standards | Eigene Masse, Hinweis unter den Feldern (Start, Abteil 1): "Länge 0.0 m ist sehr klein für eine **Lagerbox**" (Abb. 1). Überall sonst heisst es "Abteil" oder "Lagerabteil". | 1 kosmetisch | Text auf "Lagerabteil" ändern. Ein Gruppenmitglied hat "Box" als Umzugskarton gelesen. **Behoben am 11.12.2026** (drei Hinweise und ein Kommentar in `docs/app/index.html`; Abb. 1 zeigt den Stand davor). | Vorher-Nachher, Beispiel 1 (AB) |
| HE02 | 2 Übereinstimmung System und Realwelt | Formular "Reservierung abschliessen", Zahlungsart (Abb. 2): vorgewählt ist "Rechnung per E-Mail, Kein Zahlungsmittel hinterlegt". Darunter stehen "Kreditkarte, Endet auf 1234" und "Lastschrift, Konto endet auf 5678", obwohl Julia nicht angemeldet ist. Das wirkt, als kenne die App schon ihre Zahlungsmittel. | 2 klein | Ohne Konto nur "Rechnung per E-Mail" zeigen; gespeicherte Zahlungsarten erst nach der Anmeldung. Sonst Beispieldaten klar als solche kennzeichnen. | neu |
| HE03 | 8 Flexibilität und Effizienz | Ergebnis "Passt nicht, knapp" (Abb. 3): Das Urteil steht gleich oben, die einzige Schaltfläche heisst "Auswahl ändern". Die konkrete Lösung ("Abteil 2 durch Grösse S ersetzen, +4 € pro Monat") liegt etwa 800 px weiter unten unter "So passt es". Julia hat 15 Minuten und eine Hand. | 2 klein | Beste Lösung als zweite Schaltfläche neben "Auswahl ändern" oder einen Satz mit Link direkt unter dem Urteil. | CW04, Vorher-Nachher Beispiel 3 |
| HE04 | 4 Konsistenz und Standards | Das Formular "Reservieren" (Abb. 4) liegt unter dem Tab "Prüfen" (Tab hervorgehoben), obwohl es einen Tab "Reservierung" gibt. Nach dem Absenden springt die Hervorhebung zu "Reservierung". Der Tab sagt also nicht, wo Julia ist. | 1 kosmetisch | Beim Formular den Tab "Reservierung" markieren oder die Tab-Leiste dort ausblenden. | neu |
| HE05 | 10 Hilfe und Dokumentation | Konto (Abb. 5): Text und Formular bieten nur "Anmelden" an. Es gibt keinen Weg, ein Konto anzulegen, und kein "Passwort vergessen", obwohl "Mit Konto sind deine Angaben schon ausgefüllt" ein Konto bewirbt. Das E-Mail-Feld ist schon mit der Adresse der Persona gefüllt. | 1 kosmetisch | "Konto anlegen" ergänzen oder den Werbesatz streichen; Beispieladresse weglassen, sonst liest sie jede Testperson als ihre eigene. | CW09 (Tab-Name ist behoben) |
| HE06 | 5 Fehlerprävention | Start, Feld "Wie viel hast du?" (Abb. 6): "abc", "0", "-3" und leer lösen keine Meldung beim Verlassen des Felds aus; "Prüfen, ob es passt" bleibt aktiv. Erst das Tippen darauf zeigt "Bitte eine Zahl eingeben, z. B. 14 oder 12.5". Die Felder für eigene Masse melden Fehler schon beim Tippen. 500 m³ (≈ 6250 Kartons) nimmt das Feld ohne Hinweis an; bei den Massen warnt der Prototyp ("sehr gross"). | 1 kosmetisch | Gleiche Regeln wie bei den Massen: Meldung beim Verlassen, Plausibilitätshinweis ab etwa 100 m³. | neu |
| HE07 | 5 Fehlerprävention | Zweites Abteil ohne Wahl (Abb. 7): "Prüfen, ob es passt" bleibt aktiv, die Leiste sagt "Abteil 2: Grösse oder Masse fehlt noch". Mit nur einem Abteil und ohne Wahl ist die Schaltfläche dagegen grau ("Zuerst unten eine Grösse wählen"). Bei einer ungültigen Höhe bietet die Leiste "Zum Feld" an, hier nicht. | 1 kosmetisch | Gleiches Verhalten in beiden Fällen: Schaltfläche grau mit dem Grund, oder "Zum Feld" auch hier. | CW03 (laufende Summe ist behoben) |
| HE08 | 9 Ästhetisches und minimalistisches Design | Normalfall, 22.5 m³ (Abb. 8): Das Lineal zeigt trotzdem die schraffierte Knappzone und die Legende "Hier kann eine Schätzung schon danebenliegen". Der Wert liegt weit weg davon; die Skala springt auf 15 / 20, die Zone wird zu einem schmalen Block am linken Rand. | 1 kosmetisch | Bei "ausserhalb der Knappzone" Legende und Schraffur weglassen. [Gruppe prüfen: Die Vorführung nennt "kein Hinweisfeld"; das gilt für das Hinweisfeld, nicht für die Legende.] | Vorher-Nachher Beispiel 5 |
| HE09 | 5 Fehlerprävention | Ergebnis "Passt nicht, knapp" (Abb. 9): Farbig hervorgehoben ist "Kleinste Lösung, knapp" mit "14.0 m³, keine Reserve". Die App sagt bei genau dieser Lage selbst: "Das reicht nur bei genauer Schätzung" (Fall Exakter Grenzwert). Die Lösung "Mit Reserve" ist schlichter gestaltet. Julia hat 0.7 m³ offen; ein Tipp mit 0.0 m³ Reserve kann sie in genau das Problem führen, das sie vermeiden will. | 2 klein | Beide Lösungen gleich gewichten oder die Reserve-Variante hervorheben, sobald der Bedarf eine Schätzung ist. Die Entscheidung "kleinste zuerst" vom 25.11. bewusst neu bewerten. | CW04; Vorher-Nachher Beispiel 3 |
| HE10 | 8 Flexibilität und Effizienz; 2 Übereinstimmung System und Realwelt | Bestätigung, Übergabe-Block (Abb. 10): Die Telefonnummer ist ein Link, aber nur 101 × 18 px gross (gemessen); die Tippfläche der übrigen Zeilen ist 52 bis 56 px hoch. Der Text "auch ausserhalb der Hotline-Zeiten" erklärt die Hotline-Zeiten nicht, und "Zugangscode" kommt vorher nirgends vor. | 1 kosmetisch | Telefon als Zeile mit 48 px Höhe; Hotline-Zeiten nennen oder den Satz kürzen; sagen, woher der Zugangscode kommt. | neu |

![Abb. 1: HE01, "Lagerbox" im Hinweis (Stand vor der Korrektur)](img/he/HE01-lagerbox.png)
![Abb. 2: HE02, gespeicherte Zahlungsarten ohne Konto](img/he/HE02-zahlungsart.png)
![Abb. 3: HE03, Ergebnis ohne Lösung im ersten Bild](img/he/HE03-ergebnis-ohne-loesung.png)
![Abb. 4: HE04, Formular unter dem Tab "Prüfen"](img/he/HE04-reservieren-tab.png)
![Abb. 5: HE05, Konto nur mit Anmelden, Beispieladresse](img/he/HE05-konto.png)
![Abb. 6: HE06, Meldung zum Bedarf erst nach dem Tippen auf Prüfen](img/he/HE06-bedarf.png)
![Abb. 7: HE07, Abteil 2 leer, Schaltfläche aktiv](img/he/HE07-abteil2-fehlt.png)
![Abb. 8: HE08, Knappzone im Normalfall](img/he/HE08-normalfall-lineal.png)
![Abb. 9: HE09, vorgewählte Lösung ohne Reserve](img/he/HE09-vorauswahl.png)
![Abb. 10: HE10, Übergabe-Block mit Telefon und Hotline-Zeiten](img/he/HE10-uebergabe.png)

## Was klar erfüllt ist

| Heuristik | Beleg aus dem Prototyp |
|---|---|
| 1 Sichtbarkeit des Systemzustandes | Die Leiste zeigt schon beim Wählen "Gewählt: 13.6 m³ · Bedarf 14.0 m³". Bei der langsamen API steht "Wird geprüft …" mit Spinner und gesperrtem Knopf. Das Urteil steht bei allen sechs Pflichtfällen im ersten Bild. |
| 2 Übereinstimmung System und Realwelt | Mengen in Umzugskartons ("Es fehlen etwa 5 Umzugskartons") und Vergleiche ("≈ halbe Garage"). |
| 3 Benutzerkontrolle und Zufriedenheit | Stornieren fragt nach, danach steht "Reservierung LR-… storniert" mit "Rückgängig"; ein Tipp stellt sie wieder her. "Abbrechen" und "Zurück zum Abteil-Check" sind in jedem Fluss da. |
| 6 Hilfe beim Erkennen, Diagnostizieren und Beheben von Fehlern | "Keine Verbindung. Deine Eingaben sind gespeichert." mit "Nochmal prüfen"; bei der Reservierung "Nochmal senden", die Angaben bleiben. Bei -2.4 nennen Feld und Leiste dasselbe, "Zum Feld" springt hin. |
| 7 Erkennen ist besser als Erinnern | Wahl und Summe bleiben sichtbar; die Rechnung "10.0 + 3.98 = 13.98 m³" steht unter dem Lineal. Datumsformat im Label und als Platzhalter (behebt CW07). |
| 9 Ästhetisches und minimalistisches Design | Ein Urteil, ein Satz, ein Lineal; eine Aktionsfarbe. Der Rundungsfall zeigt 13.98 statt "14.0 von 14.0". |

Heuristik 10 ist weitgehend erfüllt, ohne Hilfeseite: Erklärungen stehen dort, wo sie gebraucht werden (Legende der Knappzone, "Geprüft wird das Volumen, nicht die Form deiner Möbel"). Befund dazu: HE05, HE10.

## Priorisierung

**Stand 11.12.2026: HE01 behoben; HE02, HE03 und HE09 nicht umgesetzt.** Wir hatten diese drei zuerst zur Behebung vorgesehen. Warum sie nicht umgesetzt sind und was dabei offen bleibt, steht in [Vorher-Nachher](vorher-nachher.html), «Nicht umgesetzt». Warum sie wichtig bleiben:

1. **HE09:** Der Kern des Szenarios ist "knapp". Die vorgewählte Lösung ohne Reserve kann Julia zur falschen Entscheidung führen. Sie ist zugleich eine Entscheidung der Gruppe vom 25.11.2026; die Evaluation empfiehlt, sie neu zu bewerten.
2. **HE03:** Der Weg vom Urteil "passt nicht, knapp" zur Lösung ist der wichtigste in der Vorführung. Heute braucht er zwei Wischer.
3. **HE02:** Gespeicherte Zahlungsarten ohne Konto widersprechen der Aussage "Ohne Konto" auf dem Start. Das fällt bei der Vorführung des Formulars auf.

**Bewusst lassen:** HE10 ist ein Einzeiler und kann beim Aufräumen mitgehen. HE04, HE05, HE06, HE07 und HE08 ändern keine Entscheidung und kosten Aufwand in der Oberfläche; wir nennen sie als offene Punkte.

## Grenzen

Ein Experten-Review ersetzt keinen Usability-Test. Er findet Verstösse gegen Regeln, aber er sagt nicht, ob Julia den Satz "Fast. Es fehlen etwa 5 Umzugskartons." richtig versteht, ob sie "knapp" in eigenen Worten erklären kann, wie lange sie wirklich braucht und ob sie die Lösung "Mit Reserve" oder die kleinste Lösung wählt. Das zeigt nur der [Usability-Test](testplan.html). Nicht geprüft: Bedienung auf einem echten Handy (einhändig, Daumen-Erreichbarkeit), Screenreader, andere Browser, "Ergebnis teilen" und "Termin in Kalender speichern" (im Headless-Browser zeigt "Ergebnis teilen" nur die Adresse in einer Meldung; auf dem Handy öffnet sich vielleicht das Teilen-Menü). Katalog und Buchung sind simuliert; Preise, Übergabeort und Kontodaten sind erfunden.

## KI-Vermerk

Ein KI-Assistent hat diese Evaluation erstellt. Er hat den Prototyp lokal in einem Browser bei 390 × 664 px bedient (Hauptablauf, die sechs Pflichtfälle, API-Fehler, langsame API, Reservierungsfehler, Ändern, Stornieren mit Rückgängig, Konto, ungültige Eingaben im Bedarfsfeld und in den Massen), die Texte und Tippflächen aus der Seite gelesen und die Bilder selbst angesehen und zugeschnitten. Jeder Befund beruht auf etwas, das in diesem Durchgang zu sehen war; es gibt keine Testpersonen und keine erfundenen Beobachtungen. Die Schweregrade sind seine Einschätzung. Kein Befund ist von Personen bestätigt; die Entscheidungen zu den Befunden stehen im [Usability-Test](usability-test.html), Abschnitt 6.
