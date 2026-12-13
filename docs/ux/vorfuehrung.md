---
title: "Pflichtfälle vorführen"
---

# Pflichtfälle vorführen

Eine Seite für die Vorführung des Prototyps (Stand v2, Branch `feature/hcd-v2`, 25.11.2026). Die Fälle unterscheiden sich nur in den Eingaben und im Ergebnis; erklärt wird nichts im Prototyp selbst, sondern hier und mündlich.

## Öffnen

- Prototyp mit **`/app/?demo`** öffnen (`?test` geht ebenfalls). Oben rechts in der Kopfzeile steht der Griff "v2"; er öffnet die Schublade "Vorführung". Auf dem Desktop ist sie schon offen und liegt neben dem Handy-Rahmen.
- Ein Tipp auf einen Pflichtfall füllt nur die Eingaben aus einem sauberen Start aus und schaltet alle Schalter aus. Dann **das echte "Prüfen, ob es passt" tippen**. Auf dem Handy (unter 860 px Breite) klappt die Schublade nach dem Laden zu.
- Für den Usability-Test die Adresse **ohne** `?demo` öffnen; dann gibt es keine Schublade.
- Bedarf ist immer 14.0 m³, die Knappzone reicht von 13.3 bis 14.7 m³. Das Ergebnis liest sich von oben nach unten: Statuszeile mit dem Urteil, ein Satz in Umzugskartons, die Summe gegen den Bedarf ("13.6 von 14.0 m³"), dann die grosse Zahl mit dem Lineal.

## Die sechs Pflichtfälle

| Schublade | Eingaben (Abteile) | Das Ergebnis auf dem Bildschirm | Worauf zeigen |
|---|---|---|---|
| Normalfall | Abteil 1 XL 3.0 × 2.5 × 2.4 m, Abteil 2 M 1.5 × 1.5 × 2.0 m | "Passt". "Ja. Dazu passen noch etwa 106 Umzugskartons." 22.5 von 14.0 m³, 8.5 m³ Reserve, "ausserhalb der Knappzone" | Weit ausserhalb der Knappzone: kein Hinweisfeld. Hauptaktion "Reservieren · 257 € pro Monat" |
| Exakter Grenzwert | Abteil 1 L 2.0 × 2.0 × 2.5 m, Abteil 2 S 2.0 × 1.0 × 2.0 m | "Passt, aber knapp". "Ja, aber auf Kante. Kein Platz für einen weiteren Karton." 14.0 von 14.0 m³, 0.0 m³ Reserve, "Genau auf der Grenze" | 14.0 reicht, weil die Regel "mindestens" lautet. "knapp" steht für die Reserve 0.0 und die Lage im Lineal |
| Knapp darunter | Abteil 1 L, Abteil 2 eigene Masse 1.8 × 1.0 × 2.0 m | "Passt nicht, knapp". "Fast. Es fehlen etwa 5 Umzugskartons." 13.6 von 14.0 m³, 0.4 m³ fehlen, "in der Knappzone" | Fehlmenge in Umzugskartons; im Lineal liegt der Punkt im Streifen links vom Bedarf. Hinweis "Fallen 0.4 m³ weg, reicht es." Unter "So passt es" steht die kleinste Lösung zuerst |
| Knapp darüber | Abteil 1 L, Abteil 2 M 1.5 × 1.5 × 2.0 m | "Passt, aber knapp". "Ja, aber knapp. Dazu passen nur noch etwa 6 Umzugskartons." 14.5 von 14.0 m³, 0.5 m³ Reserve, "in der Knappzone" | Reserve 0.5 m³ liegt im Streifen rechts vom Bedarf (bis 14.7): passt, aber nicht mit Sicherheit. Hauptaktion "Reservieren · 183 € pro Monat" |
| Ungültige Eingabe | Abteil 1 eigene Masse 3.0 × 2.5 × -2.4 m | Bleibt auf dem Start. Am Feld: "Höhe: Muss grösser als 0 sein". In der Leiste unten: "Abteil 1: Höhe muss grösser als 0 sein" mit "Zum Feld" | Beide Stellen nennen denselben Fehler; "Zum Feld" springt zum Feld. Es geht keine Anfrage an die API, die anderen Eingaben bleiben |
| Rundung | Abteil 1 L, Abteil 2 eigene Masse 1.99 × 1.0 × 2.0 m | "Passt nicht, knapp". "Fast. Es fehlt weniger als 1 Umzugskarton." **13.98** von 14.0 m³, 0.02 m³ fehlen | Hier gibt es keine gerundete Anzeige, und das ist der Punkt: Der genaue Wert 13.98 entscheidet und wird auch so gezeigt. Ein auf eine Stelle gerundeter Wert würde "14.0 von 14.0 m³" neben "Passt nicht" schreiben. v1 rundete so in der Differenzzeile (14.71 zeigte "Reserve 0.7", siehe F9 in [Vorher-Nachher](vorher-nachher.html)); v2 zeigt zwei Stellen: "Reserve 0.71 m³" |

Die Knappzone ist inklusive: 13.3 und 14.7 m³ gelten als knapp, 13.29 und 14.71 nicht (von den automatischen Prüfungen festgehalten; die Frage an die Dozierenden ist offen). Die Rechnung ("10.0 + 3.98 = 13.98 m³") steht eingeklappt unter dem Lineal.

## Fehler und Zustände

| Schublade | So vorführen | Auf dem Bildschirm | Worauf zeigen |
|---|---|---|---|
| API-Fehler (Schalter) | Zuerst einen Fall laden, dann den Schalter setzen, "Prüfen" tippen | "Keine Verbindung. Deine Eingaben sind gespeichert. Versuch es gleich nochmal." und der Knopf "Nochmal prüfen" | Eingaben bleiben. Schalter lösen, dann "Nochmal prüfen": Das Ergebnis kommt |
| Langsame API (3 s) | Fall laden, Schalter setzen, "Prüfen" tippen | Knopf "Wird geprüft …" mit Spinner, für 3 s gesperrt | Der Wartezustand ist sichtbar |
| Reservierung schlägt fehl | Fall prüfen, "Reservieren", Formular füllen (Datum als TT.MM.JJJJ), Schalter setzen, "Jetzt reservieren" | "Keine Verbindung: Die Reservierung wurde nicht gesendet. Deine Angaben sind noch da." und "Nochmal senden" | Nichts ist verloren; Schalter lösen und "Nochmal senden": "Reserviert" |
| Demo zurücksetzen | Knopf unten in der Schublade | Sauberer Start, alle Schalter aus, Reservierung und Konto gelöscht | Zwischen zwei Durchgängen und vor der Vorführung drücken |

Im Docker-Stack (`api/`, http://localhost:8080/app/) ist die Volumen-API echt (math-formulas), auf GitHub Pages simuliert; die Schalter «API-Fehler» und «Langsame Antwort» greifen in beiden Fällen vor dem Aufruf. Katalog und Buchung sind simuliert: Es wird nichts gebucht. Das gehört zur Vorführung: erfundene Werte, die Kopfzeile zeigt "Prototyp".
