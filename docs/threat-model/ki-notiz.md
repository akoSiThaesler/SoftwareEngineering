---
title: "KI-Notiz"
---

# KI-Notiz: Einsatz von KI im Threat Model

Gruppe D, TIF24B: Julian Thäsler, Dustin Siffringer, Luis Sayer, Leon Aissa. Vertiefung: Benutzerkonten und Login. Stand: 11.12.2026. Nach Günters Vorgabe (Folien 18 und 181): wofür wir KI eingesetzt haben, was wir übernommen, verworfen und korrigiert haben, jeweils mit einem Beispiel. Die Notiz nennt nur, was wir belegen können. Wo die Gruppe etwas bestätigen muss, steht **«[Gruppe bestätigen: …]»**.

> **KI-Nutzung:** Claude (Anthropic) in Claude Code, aufgerufen von Julian, hat die Entwürfe des Threat Models (T1 bis T16), des Datenflussdiagramms, der SDLC-Skizze und der beiden Präsentationen geschrieben und das Ergebnis in einem Review und einer Korrekturrunde am 11.12. mit mehreren KI-Durchgängen geprüft. Julian hat ausgewählt und entschieden (Beispiele unten). Eine Prüfung durch die ganze Gruppe: **«[Gruppe bestätigen: wann, wer, womit verglichen]»**.
> **Übernommen:** Die Szenarien T12 bis T16, ausgewählt von Julian. **Verworfen:** Login über einen externen Identity Provider (Entscheidung E1). **Korrigiert:** T10, der Mechanismus fehlte; die Priorisierung, die nur die Erreichbarkeit zählte.
> **Daten:** Eingaben waren Lehrmaterial, der erfundene Fall und unsere eigenen Dateien, keine echten Firmen- oder Kundendaten. **«[Gruppe bestätigen: gilt das für alle Sitzungen und alle Mitglieder?]»**

## 1. Wofür wurde KI eingesetzt?

- **Werkzeug:** Claude (Anthropic) in Claude Code, Sitzungen von Julian, zwischen dem 16.11. und dem 11.12.2026. **«[Gruppe bestätigen: genaue Modellbezeichnung je Sitzung]»**
- **Entwurf der Threat-Liste:** T1 bis T16 mit STRIDE, Priorität, Massnahme und Begründung (`index.md`).
- **Datenflussdiagramm:** ein Skript (`tools/gen_dfd.py`) zeichnet das Bild als SVG; Beschreibung und Pfeil-Tabelle dazu.
- **SDLC-Skizze:** Phasen, Gates G1 bis G6, Tests je Bedrohung (`sdlc.md`) und beide Präsentationen, die Skripte bauen (`tools/build_threat_deck.py`, `tools/build_sdlc_deck.py`).
- **Review:** Am 24.11. hat eine KI das Threat Model geprüft (Funde: T10 nicht umsetzbar, kein MFA, keine Verantwortlichen und kein Status, keine verworfenen Alternativen). Am 11.12. hat eine KI die Abgabe gegen Günters Anforderungen (Folien Version 4) abgeglichen; danach haben mehrere KI-Durchgänge die Korrekturen erledigt und gegeneinander geprüft.
- **Diese Notiz:** von der KI aus Repo und Sitzungsnotizen entworfen; keine Angabe, die wir nicht belegen können.
- **Eingaben:** Günters Folien (Text, Version 3 und 4), Fallsteckbrief, unser Repository, Julians Anweisungen und Günters Rückmeldung vom 7.12., die Julian weitergegeben hat. Der Fall und seine Personen sind erfunden. **«[Gruppe bestätigen: dass Günters Folien an einen externen KI-Dienst gegeben werden durften]»**
- **Gruppenarbeit «Kritische KI Reflexion» (Folie 186):** **«[Gruppe bestätigen: gemacht? Was kam heraus, was war falsch oder fehlte?]»**
- **Andere Mitglieder:** **«[Gruppe bestätigen: Haben Dustin, Luis und Leon selbst KI eingesetzt (Werkzeug, Schritt)? Wir tragen hier nichts für sie ein.]»**

## 2. Was haben wir übernommen?

- **Die Szenarien T12 bis T16.** Günter wollte nicht nur klassische Login-Bedrohungen, sondern solche, die aus unserem Produkt entstehen, mit Erklärung, wie es dazu kommt (Rückmeldung vom 7.12.). Die KI hat Szenarien vorgeschlagen; Julian hat T12 bis T16 gewählt, die elf Klassiker auf eine Grundschutz-Tabelle gekürzt und T12 zum Beispiel für den Vortrag gemacht. Aus T15 (Hotline) kam ein neuer Akteur ins Diagramm: Pfeil 11 und die fünfte Trust Boundary.
- **Die Form der Szenarien** («So kommt es dazu / Schwäche / Folge») nach Günters Folie 177, die Spalten Typ, Umsetzung und Status nach den Folien 164 und 180.
- **Die Funde des Reviews vom 24.11.** (kein MFA, keine Verantwortlichen, keine Alternativen) sind die Arbeitsliste der Korrekturrunde.

## 3. Was haben wir verworfen, und warum?

- **Login über Google oder Apple (OIDC).** Julian hat am 11.12. entschieden (E1 in `index.md`): Der Anbieter erführe, wer bei uns Lagerraum mietet; fällt er aus oder sperrt er das Konto, kommt Julia nicht mehr hinein; die Konto-Wiederherstellung bliebe trotzdem unsere Aufgabe. Ebenfalls verworfen: Pflicht-MFA für alle Kundinnen, weil das Konto freiwillig ist.
- **Das Szenario «Reservierungsnummer als Schlüssel»** (Julian, 7.12.) ist in T13 aufgegangen. **«[Gruppe bestätigen: verworfen oder in T13 aufgenommen, und warum?]»**
- **Der ältere Entwurf aus dem Arbeitsordner** (16.11., T1 bis T8, andere Nummerierung, zum Beispiel Host-Header-Poisoning): gehört zu einem anderen Prototyp-Stand und ist nicht Teil der Abgabe.
- **Je Bedrohung eine verworfene Alternative mit Grund** (Spalte in der Massnahmen-Tabelle, die KI hat sie vorgeschlagen). Beispiel T11: bcrypt verworfen, weil es nicht speicherhart ist und Passwörter ab 72 Byte abschneidet.
- **Allgemeine Web-Lücken wie SQL Injection** stehen unter «Bewusst weggelassen». **«[Gruppe bestätigen: Kam das von der KI oder von uns?]»**

## 4. Was haben wir korrigiert?

- **T10 (Cache-Ausfall).** Der Entwurf sagte «nach Cache-Neustart gelten ältere Token nicht mehr», nannte aber keinen Mechanismus: Ein leerer Cache trägt keine Information, an der man alte Token erkennt. Dazu stand «Ansehen bleibt möglich», obwohl der Reservierungs-Dienst ohne Cache die Sperrliste nicht prüfen kann. Das Review vom 24.11. hat es gefunden; am 11.12. steht jetzt ein Startmarker im Cache, jedes Token trägt seine Ausstellzeit, und der Reservierungs-Dienst lehnt ohne Marker alles mit Token ab. Den Mechanismus hat die KI vorgeschlagen. **«[Gruppe bestätigen: Mechanismus übernommen?]»**
- **Priorisierung.** Die erste Regel zählte nur die Erreichbarkeit: T9 und T11 (alle Konten) landeten bei Mittel wie T4 (ein Konto) ohne Begründung. Jetzt zwei Achsen (Wahrscheinlichkeit, Auswirkung) mit Matrix und Begründung für die Reihenfolge; dadurch sind T12, T15 und T16 von Mittel auf Hoch gerutscht, und bei der Durchsicht am 11.12. kam T5 dazu (Auswirkung Hoch). Die neue Einstufung stammt von der KI. **«[Gruppe bestätigen: Einstufung geprüft?]»**
- **Anmeldestärke.** Der Entwurf sah keinen zweiten Faktor vor. Julian hat entschieden: für Kundinnen optional (Passkey oder TOTP), für Support und Hotline Pflicht-MFA (verbindet T15 mit E1).
- **Status ehrlich.** «Geplant», ausser wo der Prototyp es wirklich zeigt (nur T5: Storno lässt sich rückgängig machen). Der Prototyp hat kein Backend.

## 5. Was haben wir selbst entschieden oder gegengeprüft?

- **Entscheidungen von Julian:** Auswahl der Szenarien (7.12.), E1 mit den zwei verworfenen Alternativen (11.12.), die Aufteilung des Vortrags auf die vier Mitglieder.
- **Gegenprüfung bisher:** Die Konsistenz von Stufen, Punkten und Rangtabelle in `index.md` hat ein Skript nachgerechnet; die beiden Präsentationen und die PDF-Fassungen wurden am 11.12.2026 beim Neubau mit `index.md` abgeglichen (Textsuche über die .pptx-Dateien und die PDFs auf die Stufen von T5, T12, T15 und T16), und KI-Durchgänge haben gegeneinander geprüft. Eine KI, die eine KI prüft, ist keine unabhängige Prüfung. Gate G1 (das Threat Model im Team prüfen) steht in `sdlc.md` als nächster offener Schritt. **«[Gruppe bestätigen: Teamprüfung, wann und wie; Abgleich mit der Vorlesung und dem HCD-Teil]»**
- **Wer erklärt welche Bedrohung ohne Notiz?** Leon Aissa ist als verantwortlich für die Sicherheitsanforderungen eingetragen. **«[Gruppe bestätigen: Person je Bedrohung, mindestens eine von der Bedrohung bis zur Massnahme je Person]»**

## 6. Grenzen und was wir nicht geprüft haben

- **Keine Wirkung nachgewiesen.** Der Prototyp hat kein Backend; kein Mechanismus (T10, E1, Limits aus T14) ist gebaut oder getestet.
- **Aus dem Allgemeinwissen der KI, nicht aus Günters Folien, gegen keine Quelle geprüft:** Argon2id statt bcrypt (Speicherhärte, 72-Byte-Grenze, OWASP-Empfehlung); Wegwerf-Adressen-Liste (Quelle offen); die Wirkung von Passkey gegen Phishing; die Einzelheiten von E1 (Faktor auch bei neuem Gerät, Adresswechsel und Reset, Wiederherstellungscodes); E2 (Cookie mit HttpOnly, Secure und SameSite=Strict, Anti-CSRF-Token, CSP) und die Zähler und das bekannte Gerät bei T1. Beides hat die KI vorgeschlagen. **«[Gruppe bestätigen: E2 und die T1-Zähler geprüft und übernommen?]»**
- **Entwurfswerte statt Messwerte:** 15 Minuten, 24, 48 und 72 Stunden, 2 offene Reservierungen, 10 Fehlversuche je IP in 10 Minuten, 100 Fehlversuche insgesamt in 10 Minuten, 90 Tage für das Geräte-Cookie, Aufbewahrungsdauern. Die Aufbewahrung des Audit-Logs ist offen.
- **Die Skala der Matrix** (Niedrig 1, Mittel 2, Hoch 3, multipliziert) ist unser Vorschlag, keine Vorgabe von Günter.
- **Die Stufen sind ein Urteil,** begründet, aber eine andere Gruppe könnte anders einstufen.
