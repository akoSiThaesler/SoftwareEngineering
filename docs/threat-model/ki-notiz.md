---
title: "KI-Notiz"
---

# KI-Notiz: Einsatz von KI im Threat Model

Gruppe D, TIF24B: Julian Thäsler, Dustin Siffringer, Luis Sayer, Leon Aissa. Vertiefung: Benutzerkonten und Login. Stand: 14.12.2026. Nach Günters Vorgabe (Folien 18 und 181): wofür wir KI eingesetzt haben, was wir übernommen, verworfen und korrigiert haben, jeweils mit einem Beispiel.

> **KI-Nutzung:** Claude (Anthropic) in der Anwendung Claude Code, eingesetzt von der Gruppe, hat Entwürfe des Threat Models (T1 bis T16), des Datenflussdiagramms, der SDLC-Skizze und der Präsentationen geschrieben. Ausgewählt und entschieden hat die Gruppe (Beispiele unten).
> **Übernommen:** Die Szenarien T12 bis T16, ausgewählt von der Gruppe. **Verworfen:** Login über einen externen Identity Provider und Pflicht-MFA für Kundinnen (Entscheidung E1). **Korrigiert:** die SDLC-Freigabe (niemand liest 10 000 Zeilen KI-Code), T10, der Mechanismus fehlte; die Priorisierung, die nur die Erreichbarkeit zählte.
> **Daten:** Eingaben waren Lehrmaterial, der erfundene Fall und unsere eigenen Dateien, keine echten Firmen- oder Kundendaten.

## 1. Wofür wurde KI eingesetzt?

- **Werkzeug:** Claude (Anthropic) in der Anwendung Claude Code, eingesetzt von der Gruppe zwischen dem 16.11. und dem 14.12.2026.
- **Entwurf der Threat-Liste:** T1 bis T16 mit STRIDE, Priorität, Massnahme und Begründung.
- **Datenflussdiagramm:** Entwurf der Elemente, Datenflüsse und Trust Boundaries; die Zeichnung entsteht aus einem Skript.
- **SDLC-Skizze:** Phasen, Massnahmen je Phase und die Gates G1 bis G3.
- **Präsentationen:** Entwürfe der Folien; Aufteilung und Vortrag macht die Gruppe.
- **Eingaben:** Günters Folien (Version 3 und 4), Fallsteckbrief, unser Repository, die Anweisungen der Gruppe und Günters Rückmeldung vom 7.12. Der Fall und seine Personen sind erfunden.

## 2. Was haben wir übernommen?

- **Die Szenarien T12 bis T16.** Günter wollte nicht nur klassische Login-Bedrohungen, sondern solche, die aus unserem Produkt entstehen, mit Erklärung, wie es dazu kommt (Rückmeldung vom 7.12.). Die KI hat Szenarien vorgeschlagen; die Gruppe hat T12 bis T16 gewählt, die elf Klassiker auf eine Grundschutz-Tabelle gekürzt und T12 zum Beispiel für den Vortrag gemacht. Aus T15 (Hotline) kam ein neuer Akteur ins Diagramm: Pfeil 11 und die fünfte Trust Boundary.
- **Die Form der Szenarien** («So kommt es dazu / Schwäche / Folge») nach Günters Folie 177, die Spalten Typ, Umsetzung und Status nach den Folien 164 und 180.

## 3. Was haben wir verworfen, und warum?

- **Login über Google oder Apple (OIDC).** Die Gruppe hat am 11.12. entschieden (E1): Der Anbieter erführe, wer bei uns Lagerraum mietet; fällt er aus oder sperrt er das Konto, kommt Julia nicht mehr hinein; die Konto-Wiederherstellung bliebe trotzdem unsere Aufgabe.
- **Pflicht-MFA für Kundinnen, vorerst.** Wir haben Pflicht-MFA für alle Konten erwogen und uns für Kundinnen dagegen entschieden, aus drei Gründen. *Erstens stoppt es unser wichtigstes Szenario nicht:* T12 passiert in einer offenen Sitzung am geteilten Rechner, der Angreifer ist schon angemeldet, ein zweiter Faktor beim Login wird gar nicht mehr gefragt. Wirksam ist dort, dass Adresse und Passwort nur nach erneuter Bestätigung geändert werden können und die alte Adresse eine Nachricht mit «Das war ich nicht» bekommt. *Zweitens kostet es genau die Nutzerin, für die wir bauen:* Julia bucht in einer 15-Minuten-Pause im Nachtdienst, oft einhändig, und mietet nur selten ein Abteil. Ein Pflicht-Faktor beim ersten Login kostet genau die Minuten, die sie nicht hat, und das Konto ist freiwillig: Wer abbricht, bucht als Gast oder gar nicht. *Drittens ist das Risiko pro Konto begrenzt:* Ein Kundenkonto enthält Reservierungen und eine Adresse, keine Zahlungsdaten; eine Stornierung lässt sich rückgängig machen. Stattdessen: Passkey oder TOTP für Kundinnen **optional**, **Pflicht-MFA** für Support und Hotline, weil dort ein Konto auf viele Kundinnen zugreift (T15). Wir prüfen die Entscheidung neu, sobald Kundenkonten Zahlungsdaten speichern oder das Monitoring Angriffe mit geleakten Passwörtern (T1) zeigt.
- **Das Szenario «Reservierungsnummer als Schlüssel»** kam aus der Gruppe (7.12.) und ist in T13 aufgegangen.
- **Je Bedrohung eine verworfene Alternative mit Grund** (die KI hat sie vorgeschlagen). Beispiel T11: bcrypt verworfen, weil es nicht speicherhart ist und Passwörter ab 72 Byte abschneidet.
- **Allgemeine Web-Lücken wie SQL Injection** stehen unter «Bewusst weggelassen»: Sie gelten für jede Web-App und sind keine Besonderheit unseres Produkts.

## 4. Was haben wir korrigiert?

- **SDLC: Niemand liest 10 000 Zeilen.** Der KI-Entwurf liess einen Menschen jeden Pull Request der KI freigeben, mit sechs Gates und vielen Fachbegriffen. Das haben wir verworfen: Niemand prüft einen Pull Request mit tausenden Zeilen gründlich. Jetzt legt ein Mensch vorher als Test fest, was nie passieren darf (G1), und die Pipeline prüft jede Zeile dagegen (G2, G3). Die Gates haben wir auf die drei wichtigsten gekürzt.
- **T10 (Cache-Ausfall).** Der Entwurf sagte «nach Cache-Neustart gelten ältere Token nicht mehr», nannte aber keinen Mechanismus: Ein leerer Cache trägt keine Information, an der man alte Token erkennt. Dazu stand «Ansehen bleibt möglich», obwohl der Reservierungs-Dienst ohne Cache die Sperrliste nicht prüfen kann. Jetzt steht ein Startmarker im Cache, jedes Token trägt seine Ausstellzeit, und der Reservierungs-Dienst lehnt ohne Marker alles mit Token ab.
- **Priorisierung.** Die erste Regel zählte nur die Erreichbarkeit: T9 und T11 (alle Konten) landeten bei Mittel wie T4 (ein Konto) ohne Begründung. Jetzt zwei Achsen (Wahrscheinlichkeit, Auswirkung) mit Matrix und Begründung für die Reihenfolge; dadurch sind T12, T15 und T16 von Mittel auf Hoch gerutscht, und T5 kam dazu (Auswirkung Hoch).
- **Anmeldestärke.** Der Entwurf sah keinen zweiten Faktor vor; die Gruppe hat ihn für Support und Hotline als Pflicht und für Kundinnen als Option ergänzt (siehe Abschnitt 3).
- **Status ehrlich.** «Geplant», ausser wo der Prototyp es wirklich zeigt (nur T5: Storno lässt sich rückgängig machen). Konto, Login und Reservierung sind im Prototyp nicht gebaut; nur die Volumen-API läuft im Docker-Stack.

## 5. Was haben wir selbst entschieden?

- **Entscheidungen der Gruppe:** Auswahl der Szenarien (7.12.), E1 mit den verworfenen Alternativen (11.12.), «Tests statt Zeilen» mit drei Gates (14.12.), die Aufteilung des Vortrags auf die vier Mitglieder.
- **Grundsatz:** Die KI schlägt vor, die Gruppe entscheidet. Eine KI, die eine KI prüft, ist keine unabhängige Prüfung; deshalb gibt in unserer SDLC-Skizze nie die KI ein Gate frei.
