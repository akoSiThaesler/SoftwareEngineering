---
title: "Threat Model"
---

# Threat Model: Konto und Login

Die SDLC-Folie liegt als eigene Datei bei.

Konto, Login und Reservierung sind im Prototyp nicht gebaut; nur die Volumen-API läuft im Docker-Stack api/. Die Massnahmen beschreiben die fertige App. Was schon im Prototyp steht und was geplant ist, zeigt die Spalte «Status» in der Massnahmen-Tabelle.

## Allgemeine Informationen

| | |
|---|---|
| **Teilnehmende** | Julian Thäsler, Dustin Siffringer, Luis Sayer, Leon Aissa (Advanced SE, TIF24B, Gruppe D) |
| **Verantwortlich für Sicherheitsanforderungen** | Security Champion der Gruppe; die Zuordnung zu einer Person ist nicht dokumentiert |
| **Vertiefung** | Benutzerkonten und Login (Folie 22 der Vorlesung: TT01; Moodle-Wahlliste: TT03) |
| **Produkt** | Lagerraumplanung: Julia prüft, ob ihr Hausrat in ein bis vier Boxen passt, und reserviert |
| **Stand** | 14.12.2026 |

**Datenbeschreibung.** Welche Daten wohin fliessen, steht in der Tabelle unter dem Bild («Welche Daten wohin fliessen»); die Pfeil-Nummern sind die des Diagramms.

## Worum es geht

Schwerpunkt **TT01, Benutzerkonten und Login**. In unserer App reserviert Julia eine Lagerbox. Mit einem Konto kann sie die Reservierung später ansehen, ändern und stornieren, und sie kann ihr Passwort per Mail zurücksetzen. Das Konto ist freiwillig.

Was wir schützen: Julias Reservierung. Wer in ihr Konto kommt, kann die Box kurz vor dem Umzug stornieren.

Wer es versuchen könnte: jemand aus dem Internet mit geleakten Passwörtern oder einem Skript, jemand mit Zugriff auf Julias Postfach, die nächste Person am geteilten Rechner im Pausenraum, jemand aus ihrem Umfeld (Umzugshelfer, Ex-Partner), oder ein Anrufer bei unserer Hotline.

## So sieht die fertige App aus

![Datenflussdiagramm: Konto und Login in der fertigen App](dfd-v3.svg)
*Figure: Datenflüsse für Konto und Login. Rechteck: Person oder fremdes System; Kreis: unser Prozess; zwei Linien: Datenspeicher; gestrichelt: Trust Boundary. Die Punkte zeigen, wo die Szenarien T12 bis T16 ansetzen; die Klassiker T1 bis T11 stehen grau an ihrem Pfeil.*

Kurz erklärt:

- **Konto-Dienst.** Legt Konten an, prüft E-Mail-Adresse und Passwort (und, wenn eingerichtet, den zweiten Faktor, siehe Entscheidung E1), gibt Julia danach ein Token in einem Cookie (siehe Entscheidung E2), ändert Kontaktdaten und setzt Passwörter zurück. Das Token ist ein unterschriebener Ausweis mit Ausstellzeit, der 15 Minuten gilt.
- **Reservierungs-Dienst.** Legt Reservierungen an, ändert und storniert sie. Er prüft das Token selbst (Unterschrift, Ablauf). Beim Konto-Dienst fragt er nicht nach, nur im Cache: dort liest er die Sperrliste und den Startmarker (siehe T10).
- **Cache.** Ein schneller Zwischenspeicher für drei Dinge: wie oft sich jemand falsch angemeldet hat; welche Token gesperrt sind (einzelne Token, und «alle Token dieses Kontos, die vor Zeitpunkt X ausgestellt wurden»); und ein Startmarker «Cache gestartet um …», den der Konto-Dienst hineinschreibt. Er hält keine Kopien aus der Datenbank. Darum braucht es keinen Message Broker, der Kopien aktuell hält; die Einträge laufen von selbst ab.
- **E-Mail-Dienst.** Ein fremder Anbieter, der unsere Mails verschickt, für beide Dienste mit je eigenem API-Schlüssel: vom Konto-Dienst den Link zum Bestätigen der Adresse und den Link zum Zurücksetzen des Passworts, vom Reservierungs-Dienst die Links zum Ansehen, Ändern, Stornieren und Hinzufügen einer Reservierung.
- **Hotline.** Hilft Anrufern über ein Support-Tool, das Kontodaten ändern kann. Damit kommen auch Menschen an ein Konto, nicht nur Julia.

Die Pfeile im Bild:

| Nr. | Was fliesst | Wie | Als wer |
|---|---|---|---|
| 1 | E-Mail-Adresse und Passwort, zum Anmelden oder zum Anlegen eines Kontos; zurück kommt ein Token. Mit Token auch Kontaktdaten ändern. | HTTPS | noch anonym, zum Ändern Julia mit Token |
| 2 | Reservieren, ansehen, ändern, stornieren, eine Reservierung ohne Konto ins Konto holen | HTTPS | Julia, mit Token. Neu reservieren geht auch ohne Konto. Eine Reservierung ohne Konto ansehen, ändern oder stornieren geht nur über einen einmal gültigen Link (15 Minuten) an die E-Mail der Reservierung; Nummer und E-Mail allein weisen die Reservierung nur bei der Schlüsselübergabe oder an der Hotline aus und genehmigen nie eine Änderung aus der Ferne (T13). |
| 3 | Reset anfordern, neues Passwort setzen | HTTPS | anonym, dann mit dem Link aus der Mail |
| 4 | Konten und Passwort-Hash | SQL | Konto-Dienst |
| 5 | Fehlversuche zählen, Token sperren, Startmarker setzen | internes Netz | Konto-Dienst |
| 6 | Ist dieses Token gesperrt? Ist der Startmarker da, und ist das Token jünger? | internes Netz | Reservierungs-Dienst |
| 7 | Reservierungen | SQL | Reservierungs-Dienst |
| 8 | Mail mit Link, zum Bestätigen oder Zurücksetzen (Konto) und zum Ansehen, Ändern, Stornieren oder Hinzufügen einer Reservierung | HTTPS | Konto-Dienst und Reservierungs-Dienst, jeweils mit eigenem API-Schlüssel |
| 9 | Die Mail | SMTP | E-Mail-Dienst |
| 10 | Julia öffnet den Link aus der Mail | Mail-Programm | Julia. Der Link führt je nach Mail zum Konto-Dienst (Bestätigen, Reset) oder zum Reservierungs-Dienst (Ansehen, Ändern, Stornieren, Hinzufügen) |
| 11 | Konto ändern für einen Anrufer | HTTPS | Mitarbeiterin der Hotline, mit Support-Login (Pflicht-MFA, E1) |

Die fünf gestrichelten Rahmen zeigen, wo die Kontrolle wechselt (Trust Boundary):

- **Julias Gerät.** Gehört ihr, nicht uns. Es kann ein geteilter Rechner sein. Allem, was von dort kommt, trauen wir erst nach einer Prüfung.
- **Unser Server.** Hier läuft unser Code und liegen die Daten. Jede Anfrage wird hier geprüft.
- **Drittanbieter.** Der E-Mail-Dienst verschickt unsere Mails. Ab hier haben wir den Link nicht mehr in der Hand.
- **Mail-Anbieter.** Julias Postfach liegt bei ihrem Anbieter. Wer es ausser ihr liest, sehen wir nicht.
- **Hotline.** Hier arbeiten Menschen für Anrufer am Konto. Wer anruft, sehen sie nicht; sie hören nur, was er weiss.

### Welche Daten wohin fliessen

| Daten | Gespeichert wo | Fliesst über (Pfeil) | Wie lange |
|---|---|---|---|
| E-Mail-Adresse, Name | Datenbank (Konto), Reservierung | 1, 4, 7; die Adresse sieht auch der E-Mail-Dienst (8, 9) | solange das Konto besteht, in der Reservierung bis zum Mietende |
| Passwort | nur als Argon2id-Hash mit Salt in der Datenbank | im Klartext nur auf Pfeil 1 und 3 (HTTPS), nie gespeichert | solange das Konto besteht |
| Zweiter Faktor (optional): Passkey-Schlüssel oder TOTP-Geheimnis, Wiederherstellungscodes | Datenbank (Konto) | 1, 4 | bis Julia ihn entfernt |
| Token | nur im Browser, in einem HttpOnly-Cookie (E2); der Konto-Dienst unterschreibt es | 1, 2 | 15 Minuten |
| Sperrliste, Startmarker, Fehlversuchs-Zähler | Cache | 5, 6 | Sperrliste bis das Token abläuft, Zähler laufen von selbst ab, der Startmarker bleibt |
| Reservierung: Boxen, Zeitraum, Reservierungsnummer, Umzugstag; Wohnadresse erst ab Mietbeginn (T16) | Datenbank (Reservierung) | 2, 7 | bis zum Mietende |
| Link aus einer Mail: Bestätigen und Reset (Konto-Dienst) oder Ansehen, Ändern, Stornieren und Hinzufügen einer Reservierung (Reservierungs-Dienst) | der jeweilige Dienst, versandt über den E-Mail-Dienst | 8, 9, 10 | 15 Minuten, einmal einlösbar |
| Support-Aktionen mit Mitarbeiter-ID | Audit-Log des Support-Tools | 11 | nicht festgelegt |

Die Dauern sind Entwurfswerte der fertigen App; der Prototyp speichert nichts auf einem Server.

## Bedrohungen

Die elf Klassiker weiter unten hat jeder Login. Fünf Szenarien entstehen erst durch Funktionen unserer App: Kontaktdaten ändern, reservieren ohne Konto und teilen, kostenlos reservieren, die Hotline, und die Lage unserer Persona, die umzieht. Oft sind es zwei harmlose Schritte hintereinander. Jedes Szenario sagt, wie es überhaupt dazu kommt, welche Schwäche es ausnutzt und an welchem Schritt die App es stoppt (Günter, Folie 177: wer, was, an welchem Fluss, wegen welcher Schwäche, mit welcher Folge).

«W» ist die Eintrittswahrscheinlichkeit, «A» die Auswirkung; die Skala steht unter «Priorisierung».

### Fünf Szenarien aus unserem Produkt

| Nr. | Wo | STRIDE | Was passiert | W | A | Priorität |
|---|---|---|---|---|---|---|
| T12 | Pfeil 1, dann 3 | S, T | Mit einem offenen Token die E-Mail ändern, dann «Passwort vergessen»: Julia ist ausgesperrt. | Mittel | Hoch | **Hoch** |
| T13 | Pfeil 2, Datenbank | E, I | Mit Nummer und E-Mail aus der geteilten Nachricht Julias Reservierung ins eigene Konto holen. | Mittel | Mittel | **Mittel** |
| T14 | Pfeil 2, Datenbank | D | Mit Wegwerf-Konten alle knappen Abteile zum Monatsende reservieren, am Vortag stornieren. | Hoch | Hoch | **Hoch** |
| T15 | Pfeil 11 | S, R | Mit Name und Nummer die Hotline bitten, die E-Mail zu ändern. | Mittel | Hoch | **Hoch** |
| T16 | Pfeil 1, 2 | S, I | Der Ex kennt das Passwort, meldet sich an und sieht die neue Wohnadresse. | Mittel | Hoch | **Hoch** |

#### T12 Neue Adresse, dann Übernahme

- **So kommt es dazu.** Julia prüft am geteilten PC im Pausenraum ihre Reservierung und schliesst nur den Tab; das Cookie mit dem Token bleibt, bis das Token nach 15 Minuten abläuft (T4, E2). Ein Kollege öffnet den Browser und ändert unter «Kontakt ändern» die E-Mail auf seine Adresse. Dann fordert er «Passwort vergessen» an, und der Link geht zu ihm.
- **Schwäche.** Die Adresse lässt sich ohne Passwort ändern, und die alte Adresse erfährt nichts davon.
- **Folge.** Julia ist dauerhaft ausgesperrt. Bestätigungen und Stornos gehen an ihn.
- **Priorität Hoch, und warum.** Wahrscheinlichkeit Mittel: braucht ein offenes Token (T4 oder T7) oder den Umweg über T15. Auswirkung Hoch: Die Übernahme ist dauerhaft, und Julia kann sie nicht selbst rückgängig machen.
- **Massnahme (mitigieren), stoppt Schritt 1.** Adresse ändern nur mit Passwort, und mit dem zweiten Faktor, wenn Julia ihn eingerichtet hat (E1). Die alte Adresse bekommt eine Mail mit «Das war ich nicht»; der Link sperrt das Konto und holt die alte Adresse zurück. 48 Stunden nach einem Adresswechsel geht kein Reset an die neue Adresse.

#### T13 Fremde Reservierung ins eigene Konto

- **So kommt es dazu.** Julia reserviert ohne Konto und schickt die Bestätigung per «Reservierung teilen» in die Gruppe ihrer Umzugshelfer; der Text enthält die Reservierungsnummer (so heute im Prototyp). Jemand aus der Gruppe legt ein eigenes Konto an, wählt «Reservierung hinzufügen» und gibt Julias Nummer und ihre E-Mail ein.
- **Schwäche.** Nummer und E-Mail gelten als Beweis, kennen aber viele.
- **Folge.** Die Reservierung liegt in seinem Konto. Er sieht Umzugstag und Adresse und kann stornieren.
- **Priorität Mittel, und warum.** Wahrscheinlichkeit Mittel: braucht die geteilte Nachricht und Julias E-Mail, nicht automatisierbar. Auswirkung Mittel: begrenzt auf eine Reservierung; Umzugstag und Adresse kennt ein Umzugshelfer meist ohnehin, und er sucht Julia nicht gezielt (dritte Hoch-Regel greift nicht).
- **Massnahme (mitigieren und eliminieren), stoppt Schritt 2.** Hinzufügen nur über einen Bestätigungslink an die E-Mail der Reservierung. «Teilen» schickt einen Nur-Lesen-Link ohne Nummer und Adresse: Was nicht im Text steht, kann niemand benutzen. Julia bekommt eine Mail, sobald ihre Reservierung einem Konto zugeordnet wird. Ohne Konto lässt sich eine Reservierung nur über einen einmal gültigen Link (15 Minuten) an die E-Mail der Reservierung ansehen, ändern oder stornieren: Nummer und E-Mail allein identifizieren sie nur bei der Schlüsselübergabe oder an der Hotline und genehmigen nie eine Änderung aus der Ferne. Sonst umginge man den Link mit Nummer und E-Mail. Die Nummer ist kein Geheimnis; Ziel ist ein Zufallswert aus einem CSPRNG mit mindestens 10 Stellen, der Prototyp erzeugt 6 Ziffern mit `Math.random` (`docs/app/index.html`, Zeile 1244).
- **Abgrenzung zu T3.** Dort legt jemand ein Konto auf Julias Adresse an, was die Bestätigung der Adresse verhindert. Hier benutzt er sein eigenes, sauber bestätigtes Konto.

#### T14 Abteile horten

- **So kommt es dazu.** Ende Monat ist Umzugszeit, XL-Abteile sind knapp, und Reservieren ist kostenlos und unverbindlich. Ein Konkurrent, oder jemand, der Abteile teurer weitervermittelt, lässt ein Skript mit Wegwerf-Adressen 30 Konten anlegen. Das Skript reserviert alle freien XL-Abteile für den 30. und 31. und storniert am Vortag.
- **Schwäche.** Keine Grenze für offene Reservierungen, und Reservieren kostet nichts.
- **Folge.** Julia findet zum Umzug kein Abteil. Der Standort verliert die Mieten dieser Woche.
- **Priorität Hoch, und warum.** Wahrscheinlichkeit Hoch: aus dem Internet, ohne Vorwissen, automatisch. Auswirkung Hoch: trifft nicht ein Konto, sondern alle Kundinnen des Standorts in der wichtigsten Woche, und der Schaden (verlorene Mieten, kein Abteil) bleibt.
- **Massnahme (mitigieren), stoppt Schritt 2.** Höchstens 2 offene Reservierungen je Konto, Gerät und IP. Wegwerf-Adressen ablehnen. Knappe Grössen gelten ohne Bestätigung nur bis 72 Stunden vor Beginn. Alarm, wenn sich Reservierungen und Stornos aus einer Quelle häufen.

#### T15 Die Hotline hilft dem Falschen

- **So kommt es dazu.** Die Hotline-Nummer steht auf jeder Bestätigung, Name und Reservierungsnummer stehen in der geteilten Nachricht. Jemand ruft an: «Ich komme nicht mehr in mein Postfach, bitte ändern Sie meine E-Mail.» Name und Nummer stimmen, die Mitarbeiterin ändert die Adresse im Support-Tool. Weiter wie T12.
- **Schwäche.** Die Hotline prüft Wissen, das auch andere haben.
- **Folge.** Konto übernommen, ohne jeden technischen Angriff. Später kann niemand belegen, wer die Adresse geändert hat (darum auch R, Repudiation).
- **Priorität Hoch, und warum.** Wahrscheinlichkeit Mittel: braucht Namen und Nummer, nicht automatisierbar, ein Konto pro Anruf. Auswirkung Hoch: gleiches Endergebnis wie T12, dauerhaft und für Julia nicht umkehrbar.
- **Massnahme (eliminieren und mitigieren), stoppt Schritt 2.** Das Support-Tool kann keine Adresse ändern; die Hotline schickt nur einen Code an die Adresse im Konto. Jede Aktion im Support-Tool steht mit Mitarbeiter-ID im Audit-Log, und Julia bekommt eine Mail. Der Support-Login braucht Pflicht-MFA (E1). Schulung: Die Reservierungsnummer ist kein Ausweis.

#### T16 Der Ex kennt das Passwort

- **So kommt es dazu.** Julia zieht nach einer Trennung aus. Ihr Ex kennt das Passwort, es war auch das fürs gemeinsame Streaming. Er meldet sich auf seinem Handy an; für die App ist das eine ganz normale Anmeldung.
- **Schwäche.** Eine Anmeldung auf einem neuen Gerät bleibt unbemerkt, und im Konto steht die Rechnungsadresse, also die neue Wohnung.
- **Folge.** Er weiss, wohin sie zieht und wann, und kann die Box am Vortag stornieren.
- **Priorität Hoch, und warum.** Wahrscheinlichkeit Mittel: braucht das Passwort und trifft ein Konto. Auswirkung Hoch: Die Folge: Jemand, der Julia kennt und sie gezielt sucht (hier der Ex), erfährt Wohnort und Umzugstermin, und was er einmal gesehen hat, lässt sich nicht zurücknehmen.
- **Massnahme (eliminieren und mitigieren), stoppt Schritt 2.** Die neue Wohnadresse fragen wir erst bei Mietbeginn ab und speichern sie vorher nicht: Was nicht da ist, kann nicht verraten werden. Mail bei Anmeldung auf einem neuen Gerät, mit «Das war ich nicht» und «überall abmelden». Hat Julia einen zweiten Faktor eingerichtet, braucht ein neues Gerät auch ihn (E1). Ein Storno kann Julia 48 Stunden lang rückgängig machen (wie T5).

### Grundschutz: elf klassische Bedrohungen

Das hat jeder Login. Einige sind Bausteine der Szenarien: T4 und T7 liefern das offene Token für T12.

| Nr. | Wo | STRIDE | Was passiert (Schwäche kursiv) | W | A | Priorität |
|---|---|---|---|---|---|---|
| T1 | Pfeil 1 | S | Jemand probiert automatisch Passwörter aus Datenlecks durch und kommt in Konten, deren Passwort Julia auch woanders benutzt. *Schwäche: ein einziger Faktor, und ein wiederverwendetes Passwort.* | Hoch | Mittel | **Hoch** |
| T2 | Pfeil 3 | S | Jemand errät den Link zum Zurücksetzen und setzt ein fremdes Passwort neu. *Schwäche: ein erratbarer Link.* | Hoch | Mittel | **Hoch** |
| T3 | Pfeil 1 | S | Jemand legt mit Julias E-Mail-Adresse ein Konto an, bevor sie es tut. Ihre ohne Konto gemachte Reservierung landet dann bei ihm. *Schwäche: ein Konto gilt ohne Bestätigung der Adresse. Reservieren ohne Konto erlauben wir bewusst.* | Mittel | Mittel | **Mittel** |
| T4 | Julias Gerät (Pfeil 2) | S | Julia vergisst am geteilten Rechner im Pausenraum das Abmelden. Die nächste Person storniert ihre Box. *Schwäche: Das Token gilt weiter, auch wenn Julia weg ist.* Die Kette zu T12 bewerten wir unter T12, nicht doppelt. | Mittel | Mittel | **Mittel** |
| T5 | Postfach (Pfeile 9, 10) | S | Jemand mit Zugriff auf Julias Postfach fordert einen neuen Link an und übernimmt das Konto; die Übernahme ist dauerhaft, Julia kann sie nicht selbst rückgängig machen. *Schwäche: Das Postfach ist der einzige Beweis, dass Julia Julia ist.* | Mittel | Hoch | **Hoch** |
| T6 | Pfeil 3 | I | Das Formular «Passwort vergessen» verrät, ob eine E-Mail-Adresse bei uns Kundin ist. *Schwäche: unterschiedliche Antworten.* | Hoch | Niedrig | **Niedrig** |
| T7 | Pfeil 2 | S | Jemand kopiert Julias Token, entweder über ein in die Seite eingeschleustes Skript (XSS) oder aus dem Browser-Profil des geteilten Rechners. Es gilt weiter, auch nachdem sie sich abgemeldet hat, weil der Reservierungs-Dienst nur die Unterschrift prüft. Die Kette zu T12 bewerten wir unter T12, nicht doppelt. | Mittel | Mittel | **Mittel** |
| T8 | Pfeil 2 | S | Jemand fälscht ein Token auf Julias Namen, und der Reservierungs-Dienst nimmt es an, weil er die Unterschrift nicht richtig prüft. | Hoch | Hoch | **Hoch** |
| T9 | Konto-Dienst | S | Der geheime Schlüssel, mit dem Token unterschrieben werden, könnte im Repository landen (z. B. versehentlich eingecheckt). Wer ihn liest, stellt Token für jedes Konto aus. Das Repository ist privat; lesen kann den Schlüssel nur, wer dort einbricht. | Niedrig | Hoch | **Mittel** |
| T10 | Cache (Pfeile 5, 6) | D | Der Cache fällt aus oder wird geleert. Gesperrte Token gelten wieder, und Fehlversuche werden nicht mehr gezählt. *Schwäche: Die Sperrliste lebt nur im Cache.* | Mittel | Mittel | **Mittel** |
| T11 | Datenbank (Pfeil 4) | I | Jemand kommt an die Datenbank, zum Beispiel über ein Backup, und knackt die Passwörter, weil sie mit einem schnellen Verfahren gespeichert sind. | Niedrig | Hoch | **Mittel** |

STRIDE sortiert Bedrohungen nach ihrer Art. S = Spoofing: Jemand gibt sich als Julia aus. T = Tampering: Daten werden verändert. R = Repudiation: Niemand kann belegen, wer etwas getan hat. I = Information Disclosure: Etwas wird verraten. D = Denial of Service: Etwas fällt aus. E = Elevation of Privilege: Jemand bekommt Rechte, die ihm nicht zustehen. Bei den Klassikern ist fast alles S, das passt zum Schwerpunkt Login. Die Szenarien bringen T, R und E dazu, weil sie über Funktionen unseres Produkts laufen.

## Priorisierung

Wir bewerten jede Bedrohung auf zwei Achsen (Günter, Folie 179), und zwar ohne die Massnahme mitzurechnen: Die Stufe sagt, wie dringend die Bedrohung ist, nicht, wie gut wir sie schon abgefangen haben. Dieselbe Skala gilt für alle 16.

**Wahrscheinlichkeit (W).**

- **Hoch:** aus dem Internet, ohne Vorwissen, automatisierbar.
- **Mittel:** Der Angreifer braucht vorher etwas Konkretes: das Gerät, das Postfach, ein Token, das Passwort, Name und Nummer, oder die Nähe zu Julia.
- **Niedrig:** Der Angreifer braucht vorher einen Einbruch an anderer Stelle, zum Beispiel ins Repository oder in die Datenbank.

**Auswirkung (A).**

- **Hoch:** trifft alle Konten oder alle Kundinnen des Standorts mit bleibendem Schaden; oder ist dauerhaft und Julia kann es nicht selbst rückgängig machen; oder jemand, der Julia kennt und sie gezielt sucht, erfährt Wohnort oder Umzugstermin.
- **Mittel:** ein Konto oder eine Reservierung, umkehrbar oder begrenzt.
- **Niedrig:** ändert nichts, verrät nur.

**Matrix.** Wir zählen Niedrig = 1, Mittel = 2, Hoch = 3 und multiplizieren: ab 6 Hoch, 3 bis 5 Mittel, bis 2 Niedrig. Eine Ausnahme: Ist die Auswirkung Niedrig, bleibt die Priorität Niedrig. Etwas, das nichts ändert, ist allein nie dringend; es zählt über das, was es füttert (T6 liefert Ziele für T1 und T3).

| W \ A | Niedrig | Mittel | Hoch |
|---|---|---|---|
| **Hoch** | Niedrig (3, Ausnahme) | **Hoch** (6) | **Hoch** (9) |
| **Mittel** | Niedrig (2) | Mittel (4) | **Hoch** (6) |
| **Niedrig** | Niedrig (1) | Niedrig (2) | Mittel (3) |

**Reihenfolge.** Innerhalb einer Stufe gilt für jedes Paar dieselbe Liste, von oben nach unten; die erste Regel, die einen Unterschied macht, entscheidet:

1. **Punkte.** Mehr Punkte zuerst.
2. **Dauerhafte vor umkehrbarer Folge.** Dauerhaft: Julia kann es nicht selbst rückgängig machen, oder Gesehenes bleibt gesehen und betrifft Julia gezielt (Wohnort, Umzugstermin). Umkehrbar: ein Konto oder eine Reservierung (Auswirkung Mittel), oder etwas, das wir von unserer Seite zurückdrehen können (einen Schlüssel tauschen).
3. **Eigene Geschäftslogik vor Bibliothek.** Zuerst, was in einer Regel unseres Produkts sitzt, denn kein Werkzeug findet oder schliesst es für uns. Danach, was eine bewährte Bibliothek, ein Werkzeug oder der Betrieb mit Standard-Massnahmen schliesst (Token-Prüfung, Zufallswerte, Passwort-Hash, Secret-Scan, Ausfallschutz).
4. **Automatisierbar vor manuell.** Zuerst, was ein Skript ohne Handarbeit gegen viele Konten fährt; danach, was Anwesenheit, eine geteilte Nachricht oder einen Anruf braucht.

Bleibt nach Regel 4 ein Gleichstand, stehen die Bedrohungen gleichrangig und haben in der Tabelle denselben Rang; einen Unterschied erfinden wir nicht. Dass eine Massnahme billig ist, gehört nicht in die Priorität, sondern in die Bauordnung (Spalte «Aufwand», Abschnitt «In welcher Reihenfolge wir bauen»).

**So fällt die Reihenfolge aus.**

- **Hoch, 9 Punkte: T14 vor T8.** Beide Folgen bleiben (T14: verlorene Mieten; T8: was ein gefälschtes Token gesehen oder getan hat). Regel 3 entscheidet: T14 liegt in unserer Geschäftslogik, T8 schliesst eine bewährte Bibliothek.
- **Hoch, 6 Punkte: T5, T12, T15 und T16 vor T1 und T2.** Die vier haben Auswirkung Hoch und eine dauerhafte Folge (Regel 2); T1 und T2 haben Auswirkung Mittel, ein Konto je Treffer, umkehrbar. Unter den vier gibt Regel 3 keinen Unterschied (alle in unserer Logik) und Regel 4 auch nicht (alle manuell): Sie sind gleichrangig. T12, T15 und T5 enden in derselben Übernahme, T16 verrät Wohnort oder Umzugstermin an jemanden, der Julia kennt und sie gezielt sucht.
- **Hoch, 6 Punkte: T1 vor T2.** T1 hat Auswirkung Mittel, nicht Hoch wie T16: Wer Passwörter aus Datenlecks durchprobiert, ist anonym und arbeitet in Masse, sucht nicht Julia, und die Wohnadresse ist vor Mietbeginn gar nicht gespeichert (Massnahme T16), also erfährt er nichts, was Julia gezielt trifft. Beide umkehrbar und automatisierbar; Regel 3 entscheidet: Die Verzögerung bei Fehlversuchen ist unsere Logik, den erratbaren Link schliesst eine Bibliothek für Zufallswerte.
- **Mittel, 4 Punkte.** Alle umkehrbar. Regel 3: T3, T7, T13 und T4 sitzen in unserer Logik, T10 ist ein Ausfall, den der Betrieb mit Standard-Massnahmen abfängt: T10 zuletzt. Regel 4: T3 (Skript mit Adressliste) und T7 (Token aus der Ferne) lassen sich automatisieren, T13 (braucht die geteilte Nachricht) und T4 (braucht das Gerät) nicht. T3 und T7 sind gleichrangig, ebenso T13 und T4.
- **Mittel, 3 Punkte: T11 vor T9.** Beide hängen an Bibliotheken oder Werkzeugen. Regel 2 entscheidet: Geknackte Passwörter nimmt niemand zurück; einen Schlüssel tauschen wir.

| Rang | Nr. | W | A | Punkte | Priorität | Warum an dieser Stelle |
|---|---|---|---|---|---|---|
| 1 | T14 | Hoch | Hoch | 9 | **Hoch** | Regel 3: eigene Logik. Alle Kundinnen, bleibender Schaden. |
| 2 | T8 | Hoch | Hoch | 9 | **Hoch** | Regel 3: Eine Bibliothek schliesst es. Jedes Konto. |
| 3 | T5 | Mittel | Hoch | 6 | **Hoch** | Regel 2: dauerhafte Übernahme; gleichrangig mit T12, T15, T16. |
| 3 | T12 | Mittel | Hoch | 6 | **Hoch** | Regel 2: dauerhafte Aussperrung; gleichrangig mit T5, T15, T16. |
| 3 | T15 | Mittel | Hoch | 6 | **Hoch** | Regel 2: gleiches Endergebnis wie T12; gleichrangig. |
| 3 | T16 | Mittel | Hoch | 6 | **Hoch** | Regel 2: jemand, der Julia kennt und sie gezielt sucht, erfährt Wohnort oder Umzugstermin; Gesehenes bleibt gesehen; gleichrangig. |
| 7 | T1 | Hoch | Mittel | 6 | **Hoch** | Regel 2: ein Konto je Treffer, umkehrbar; anonym, in Masse, sucht nicht Julia, Wohnadresse vor Mietbeginn nicht gespeichert (anders als T16). Regel 3 vor T2: eigene Logik. |
| 8 | T2 | Hoch | Mittel | 6 | **Hoch** | Regel 3 hinter T1: eine Bibliothek für Zufallswerte schliesst es. |
| 9 | T3 | Mittel | Mittel | 4 | Mittel | Regel 4: automatisierbar (Skript mit Adressliste); gleichrangig mit T7. |
| 9 | T7 | Mittel | Mittel | 4 | Mittel | Regel 4: Token lässt sich aus der Ferne stehlen; gleichrangig mit T3. |
| 11 | T13 | Mittel | Mittel | 4 | Mittel | Regel 3 vor T10; Regel 4 nach T3 und T7: braucht die geteilte Nachricht. Gleichrangig mit T4. |
| 11 | T4 | Mittel | Mittel | 4 | Mittel | Regel 3 vor T10; Regel 4 nach T3 und T7: braucht Anwesenheit am Gerät. Gleichrangig mit T13. |
| 13 | T10 | Mittel | Mittel | 4 | Mittel | Regel 3: Ausfall, kein Fehler unserer Regeln; der Betrieb fängt ihn mit Standard-Massnahmen ab. |
| 14 | T11 | Niedrig | Hoch | 3 | Mittel | Regel 2 vor T9: geknackte Passwörter nimmt niemand zurück. |
| 15 | T9 | Niedrig | Hoch | 3 | Mittel | Regel 2 hinter T11: Den Schlüssel tauschen wir; braucht aber vorher einen Einbruch. |
| 16 | T6 | Hoch | Niedrig | 3 | Niedrig | Verrät nur, ändert nichts (Ausnahme der Matrix). |

Gleicher Rang heisst gleichrangig. Hoch sind acht Bedrohungen (T14, T8, T5, T12, T15, T16, T1, T2), Mittel sieben (T3, T7, T13, T4, T10, T11, T9), Niedrig eine (T6).

**T9 und T11 gegen T4.** T9 und T11 betreffen alle Konten, T4 nur eines, und alle drei sind Mittel. Der Grund steht in den Achsen: T4 braucht nur Anwesenheit am Gerät (Wahrscheinlichkeit Mittel) und trifft eine Reservierung, die sich zurückholen lässt (Auswirkung Mittel). T9 und T11 brauchen vorher einen Einbruch ins Repository oder die Datenbank (Wahrscheinlichkeit Niedrig), richten dann aber alles an (Auswirkung Hoch). Gleiche Stufe, unterschiedliche Gründe; darum stehen T11 und T9 (Rang 14 und 15) hinter T4 (Rang 11) und werden mit Zugriffsschutz statt mit Funktionen gelöst.

## Massnahmen

Jede der 16 Bedrohungen hat eine Antwort, eine Rolle, die sie umsetzt, einen Status und eine verworfene Alternative mit Grund.

**Typ** (Folie 180): mitigieren = Kontrolle einbauen, die das Risiko senkt; eliminieren = Funktion weglassen oder anders bauen; transferieren = an einen geprüften Dienst abgeben; akzeptieren = bewusst, begründet, mit Verantwortlichem. Transferieren wählen wir bei keiner der 16 Bedrohungen; die Anmeldung an einen Identity Provider abzugeben haben wir verworfen (E1).

**Rollen.** «Entwicklung», «Betrieb» und «Hotline-Leitung» sind Rollen der fertigen App, keine Namen aus der Gruppe. Security Champion und Reviewer sind Rollen der Gruppe; die Zuordnung zu Personen ist nicht dokumentiert.

**Aufwand.** Grobe Schätzung der Entwicklung, keine Messung: klein = eine Funktion oder Konfiguration; mittel = mehrere Teile (Dienst, Frontend, Mail); gross = dazu Betrieb und laufende Pflege. Er fliesst in die Bauordnung ein, nicht in die Priorität.

**Status.** «geplant» heisst: im Prototyp nicht vorhanden, weil Konto, Login und Reservierung dort nicht gebaut sind. «Umgesetzt im Prototyp» steht nur dort, wo der Code es zeigt.

| Nr. | Massnahme | Typ | Umsetzende Rolle | Aufwand | Status | Verworfene Alternative |
|---|---|---|---|---|---|---|
| T1 | Fehlversuche zählen: je Paar aus Konto und Quelle, je IP über alle Konten und insgesamt; die Wartezeit wächst bis höchstens 15 Minuten; ein bekanntes Gerät oder ein gültiger zweiter Faktor überspringt sie; scheitern in 10 Minuten viele verschiedene Konten, verlangen wir für unbekannte Geräte ein Captcha oder Step-up; Alarm im Monitor; kurze und geleakte Passwörter ablehnen; optionaler zweiter Faktor (E1). Zähler, Schwellen und «bekanntes Gerät»: siehe unten. | mitigieren | Entwicklung Konto-Dienst | mittel | geplant | **Verworfen:** harte Sperre nach n Fehlversuchen, weil Dritte Julias Konto absichtlich sperren könnten und echte Kundinnen draussen blieben. Die Wartezeit trifft die Quelle des Angreifers (und wer hinter derselben IP sitzt), endet nach höchstens 15 Minuten und gilt nicht für ein bekanntes Gerät oder mit zweitem Faktor; Julia sperrt sie nicht aus. |
| T2 | Reset-Link mit langem Zufallswert, 15 Minuten, einmal einlösbar. | mitigieren | Entwicklung Konto-Dienst | klein | geplant | **Verworfen:** Code per Mail statt Link, weil er im selben Postfach landet (T5) und nur Tippfehler dazukommen. |
| T3 | Ein Konto gilt erst nach Bestätigung der Adresse über einen Link. | mitigieren | Entwicklung Konto-Dienst | klein | geplant | **Verworfen:** Konto ohne Bestätigung mit eingeschränkten Rechten, weil auch ein eingeschränktes Konto auf Julias Adresse ihre Reservierung bekäme. |
| T4 | Token läuft nach 15 Minuten ab; vor dem Stornieren fragt die App das Passwort noch einmal. | mitigieren | Entwicklung Konto-Dienst und Frontend | klein | geplant (der Prototyp fragt nur «Ja, stornieren?», nicht das Passwort) | **Verworfen:** «angemeldet bleiben» oder längere Token, weil am geteilten Rechner genau das T4 dauerhaft machte. |
| T5 | Begrenzt den Schaden, verhindert die Übernahme nicht: Storno 48 Stunden rückgängig, die Box bleibt frei; wer einen zweiten Faktor eingerichtet hat, braucht ihn auch beim Reset (E1). Bemerkbar machen: Nach jedem Reset geht eine Mail an die Adresse des Kontos, und beim nächsten Anmelden zeigt ein Banner «Passwort wurde am … zurückgesetzt»; jeder Reset enthält «überall abmelden». Wie Julia bei verlorenem Postfach wieder ins Konto kommt: siehe den Vorschlag unter [Bewusst offen](#bewusst-offen). Den Rest nehmen wir in Kauf. | mitigieren, Rest akzeptieren | Entwicklung Reservierungs-Dienst und Konto-Dienst; Owner des Restrisikos: Security Champion | mittel | teils umgesetzt im Prototyp (Storno lässt sich rückgängig machen, ohne 48-Stunden-Frist), Rest geplant | **Verworfen:** zweiter Faktor für alle Kundinnen Pflicht, weil das Konto freiwillig ist und wer einmal im Jahr reserviert, abbräche (E1). |
| T6 | Immer dieselbe Antwort: «Wenn es ein Konto gibt, ist eine Mail unterwegs.» Auch bei «Konto anlegen». | mitigieren | Entwicklung Konto-Dienst | klein | geplant | **Verworfen:** ehrliche Meldung «Adresse schon vergeben», weil sie die Bedienung verbessert, aber Kundinnen verrät und Ziele für T1 und T3 liefert. |
| T7 | Beim Abmelden kommt das Token auf die Sperrliste; nach Reset oder «überall abmelden» gelten ältere Token des Kontos nicht mehr; der Reservierungs-Dienst schaut nach (Pfeil 6). Gegen eingeschleuste Skripte (XSS): Content-Security-Policy und Output-Encoding für alles, was Nutzerinnen eingeben; das Token liegt im HttpOnly-Cookie (E2). Bis zu 15 Minuten Restfenster akzeptieren. | mitigieren, Rest akzeptieren | Entwicklung Konto- und Reservierungs-Dienst; Owner des Restrisikos: Security Champion | mittel | geplant | **Verworfen:** Token kürzer als 15 Minuten, weil sich Julia beim Ausfüllen des Formulars ständig neu anmelden müsste. Die Server-Sitzung statt Token gilt nur für die erste Version (siehe E2 und «In welcher Reihenfolge wir bauen»). |
| T8 | Eine bewährte Bibliothek prüft Unterschrift und Ablaufzeit; wir schreiben das nicht selbst. | mitigieren | Entwicklung Reservierungs-Dienst | klein | geplant | **Verworfen:** eigene Prüfung, weil Kryptografie nicht selbst zu schreiben ist; eine Bibliothek haben viele Augen geprüft. |
| T9 | Der Schlüssel liegt als Geheimnis auf dem Server, nicht im Repository; nur der Konto-Dienst kennt den privaten Teil, der Reservierungs-Dienst hat nur den öffentlichen zum Prüfen. Secret-Scan (Suche nach Passwörtern und Schlüsseln im Code) an Gate G2. | mitigieren | Betrieb; Reviewer (Gate G2) | klein | geplant | **Verworfen:** ein gemeinsamer geheimer Schlüssel in beiden Diensten, weil dann auch der Reservierungs-Dienst Token ausstellen könnte und ein Leck doppelt so viele Stellen träfe. |
| T10 | Startmarker im Cache: Der Reservierungs-Dienst lehnt jede Anfrage mit Token ab, solange der Marker fehlt oder der Cache nicht erreichbar ist, und sonst jedes Token, das vor dem Marker ausgestellt wurde (Mechanismus: siehe unten). | mitigieren, Rest akzeptieren | Entwicklung Konto- und Reservierungs-Dienst; Owner des Restrisikos: Security Champion | mittel | geplant | **Verworfen:** Sperrliste in der Datenbank statt im Cache, weil bei getrennten Diensten der Reservierungs-Dienst die Konto-Datenbank lesen müsste (Kopplung) und jede Anfrage dort nachfragte, was der Cache sparen soll; und «fail open» (bei Ausfall weiterarbeiten), weil gesperrte Token wieder gälten. |
| T11 | Passwörter nur als Argon2id-Hash mit eigenem Salt, nie im Klartext. | mitigieren | Entwicklung Konto-Dienst | klein | geplant | **Verworfen:** bcrypt, weil es nicht speicherhart ist (Grafikkarten rechnen billiger) und Passwörter ab 72 Byte abschneidet; Argon2id ist die Empfehlung von OWASP für neue Systeme. |
| T12 | Adresse ändern nur mit Passwort (und zweitem Faktor, falls eingerichtet); Mail an die alte Adresse mit «Das war ich nicht»; 48 Stunden kein Reset an die neue Adresse. | mitigieren | Entwicklung Konto-Dienst | mittel | geplant | **Verworfen:** Bestätigung an beide Adressen statt Passwort, weil sie Julia aussperrt, wenn ihr altes Postfach wirklich weg ist (der Fall aus T15; Vorschlag für den Ausweg unter «Bewusst offen»). |
| T13 | Hinzufügen nur über Bestätigungslink an die Adresse der Reservierung; «Teilen» schickt einen Nur-Lesen-Link ohne Nummer und Adresse; Mail an Julia bei Zuordnung; ohne Konto Ansehen, Ändern und Stornieren nur über einen einmal gültigen Link (15 Minuten) an die Reservierungs-E-Mail, Nummer und E-Mail allein genehmigen nichts aus der Ferne; Nummer als CSPRNG-Wert mit mindestens 10 Stellen. | eliminieren (Nummer nicht mehr im Text) und mitigieren | Entwicklung Reservierungs-Dienst und Frontend | mittel | geplant (der Prototyp teilt heute die Nummer und erzeugt sie mit 6 Ziffern aus `Math.random`) | **Verworfen:** die Funktion «Reservierung ins Konto holen» weglassen, weil wer erst ohne Konto reserviert und dann eins anlegt, seine Reservierung sonst nicht mehr verwalten könnte. |
| T14 | Höchstens 2 offene Reservierungen je Konto, Gerät und IP; Wegwerf-Adressen ablehnen (Liste pflegt der Betrieb); knappe Grössen ohne Bestätigung nur bis 72 Stunden vor Beginn; Alarm bei gehäuften Stornos. Umgehung und Rest siehe unten. Den Spielraum für echte Konten nehmen wir in Kauf. | mitigieren, Rest akzeptieren | Entwicklung Reservierungs-Dienst; Betrieb (Liste, Alarm); Owner des Restrisikos: Security Champion | gross | geplant | **Verworfen:** Anzahlung oder Gebühr, weil Reservieren kostenlos und unverbindlich sein soll, eine Gebühr echte Kundinnen abschreckt und Zahlung bewusst ausserhalb dieses Modells liegt. |
| T15 | Das Support-Tool kann keine Adresse ändern; die Hotline schickt nur einen Code an die Adresse im Konto; Audit-Log mit Mitarbeiter-ID; Mail an Julia; Pflicht-MFA für den Support-Login (E1); Schulung. | eliminieren und mitigieren | Entwicklung Konto-Dienst (Support-Tool); Hotline-Leitung (Schulung, Support-Konten) | mittel | geplant | **Verworfen:** mehr Wissensfragen am Telefon, weil Wissen sich ausspähen lässt und ein Mensch am Telefon sich überreden lässt. |
| T16 | Wohnadresse erst bei Mietbeginn abfragen und vorher nicht speichern; Mail bei neuem Gerät mit «Das war ich nicht» und «überall abmelden»; Storno 48 Stunden rückgängig; zweiter Faktor für neue Geräte, falls eingerichtet (E1). | eliminieren und mitigieren | Entwicklung Reservierungs-Dienst (Adresse), Entwicklung Konto-Dienst (Mail) | mittel | geplant (die Adresse steht im Prototyp noch im Konto) | **Verworfen:** Gerätebindung (nur registrierte Geräte), weil Kundinnen, die einmal im Jahr mit wechselnden Geräten kommen, ausgesperrt würden; wir machen stattdessen jedes neue Gerät bemerkbar. |

**T1: Zähler und bekanntes Gerät.** Alle Zahlen sind Entwurfswerte, keine Messwerte.

- **Zähler 1, je Paar aus Konto und Quelle.** Bremst, wer ein Konto wiederholt versucht. Die Wartezeit wächst bis höchstens 15 Minuten. Er sieht Stuffing mit einem Versuch je Konto nie.
- **Zähler 2, je IP über alle Konten.** Zählt jeden Fehlversuch einer IP, gleich für welches Konto. Ab 10 Fehlversuchen einer IP in 10 Minuten wächst auch hier die Wartezeit.
- **Zähler 3, global.** Fehlversuche aller Konten und IPs zusammen. Alarm im Monitor ab 100 Fehlversuchen in 10 Minuten; die übliche Rate kennen wir erst im Betrieb, der Wert wird dann angepasst.
- **Viele Konten scheitern.** Scheitern innerhalb von 10 Minuten 10 oder mehr verschiedene Konten, verlangen wir für unbekannte Geräte ein Captcha oder Step-up (Code per Mail). Bekannte Geräte und Konten mit zweitem Faktor sind davon ausgenommen.
- **Bekanntes Gerät.** Ein zufälliger Geräte-Cookie, den der Konto-Dienst nach einer erfolgreichen Anmeldung ausstellt: HttpOnly, Secure, an das Konto gebunden (er gilt nur für dieses Konto), Laufzeit 90 Tage. Wer ihn nicht hat, ist ein unbekanntes Gerät, auch für «neues Gerät» in T16 und E1. Er ist kein Anmeldenachweis; er überspringt nur die Wartezeit.

**T10: wie der Cache-Ausfall abgefangen wird.**

- **Was der Cache trägt.** Die Sperrliste (einzelne Token und «Konto X: Token vor Zeitpunkt Y ungültig»), die Fehlversuchs-Zähler und einen Startmarker «Cache gestartet um Z». Jedes Token trägt seine Ausstellzeit.
- **Prüfung bei jeder Anfrage mit Token.** Der Reservierungs-Dienst prüft Unterschrift und Ablauf, dann die Sperrliste, dann: Ist der Startmarker da, und wurde das Token nach dem Marker ausgestellt? Nein heisst abgelehnt.
- **Cache kommt leer zurück.** Der Marker fehlt. Der Reservierungs-Dienst lehnt jede Anfrage mit Token ab, auch das Ansehen, denn auch dafür prüft er die Sperrliste. Der Konto-Dienst findet den fehlenden Marker, setzt ihn atomar auf die jetzige Zeit und stellt bis dahin keine Token aus. Alle älteren Token sind damit ungültig, auch die, deren Sperr-Einträge verloren gingen. Alle melden sich einmal neu an.
- **Cache nicht erreichbar.** Der Reservierungs-Dienst kann die Sperrliste nicht prüfen und lehnt ab (fail closed). Damit entfällt der frühere Widerspruch «Ansehen bleibt möglich»: Ohne Cache geht nichts mit Token. Reservieren ohne Konto braucht kein Token und bleibt möglich.
- **Was bleibt.** Die fehlgeschlagenen Anmeldungen sind nach einem leeren Cache wieder bei null; das nehmen wir in Kauf (siehe «Womit wir leben»).
- **Einstufung.** Ausfall ohne Angreifer: W nach geschätzter Ausfallhäufigkeit gesetzt (Mittel).

**T14: Umgehung und Rest.**

- **Umgehung.** Wer viele IPs und echte Postfächer hat, bleibt unter «2 je Konto, Gerät und IP» und kann trotzdem einen Teil der Abteile reservieren; die Liste der Wegwerf-Adressen kennt nicht jede Adresse.
- **Dagegen.** Eine Obergrenze für unbestätigte Reservierungen je Grösse und Standort, unabhängig von der Quelle; eine Reservierung, deren Bestätigungslink innerhalb von 24 Stunden nicht angeklickt wird, wird freigegeben; und der Alarm, wenn sich Reservierungen und Stornos aus einer Quelle häufen. Die Höhe der Obergrenze ist offen (siehe «Bewusst offen»).
- **Rest.** Wer viele echte Postfächer hat und die Links anklickt, kann trotzdem einen Teil der Abteile binden; das nehmen wir in Kauf (siehe «Womit wir leben»).

## Entscheidung E1: Anmeldestärke

Beantwortet die Frage «Reicht ein Passwort?». Gilt für T1, T5, T12, T15 und T16; Phishing ist kein eigener Eintrag, wird aber vom Passkey (an die Adresse der Seite gebunden, also phishing-resistent) abgedeckt, nicht vom TOTP-Code.

| | |
|---|---|
| **Entscheidung** | **Kundinnen:** Passwort plus optionaler zweiter Faktor (Passkey oder TOTP-App). Wer ihn einrichtet, braucht ihn für die Anmeldung auf einem neuen Gerät, für einen Adresswechsel und für den Abschluss eines Passwort-Resets. Beim Einrichten gibt es einmalige Wiederherstellungscodes. **Mitarbeitende und Hotline:** Pflicht-MFA für alle Support-Konten. Einrichten, Ändern und Entfernen des zweiten Faktors und das Einlösen eines Wiederherstellungscodes verlangen das Passwort und, falls vorhanden, den bisherigen Faktor; jede solche Änderung schickt eine Mail mit «Das war ich nicht»; TOTP-Codes gelten einmal und zählen Fehlversuche wie T1. |
| **Gewählt wegen** | Ein Konto ist freiwillig (so steht es im Prototyp), und wer einmal im Jahr ein Abteil reserviert, bräche bei einem Pflichtfaktor ab. Support-Konten dagegen sind wenige, bekannte Personen, und ein gestohlenes Support-Passwort ist der Einstieg in T15. |
| **Verworfene Alternative 1** | **Externer Identity Provider (Google oder Apple per OIDC).** Datenschutz: Der Anbieter erfährt, wer bei uns Lagerraum mietet. Abhängigkeit: Fällt der Anbieter aus oder sperrt er das Konto, kommt Julia nicht mehr hinein. Konto-Wiederherstellung bliebe trotzdem unsere Aufgabe. |
| **Verworfene Alternative 2** | **Pflicht-MFA für alle Kundinnen.** Zu viel Reibung für eine freiwillige Funktion; die Gefahr trifft vor allem Konten, die Julia ohnehin schützen will. |
| **Schützt gegen** | T1 (ein geleaktes Passwort reicht nicht mehr), T5 (das Postfach reicht nicht mehr für den Reset), T12 (Adresswechsel braucht den Faktor), T15 nur teilweise: der Support-Login ist nicht mit einem gestohlenen Passwort nutzbar; den Anruf selbst stoppt die Regel, dass das Support-Tool keine Adresse ändert, T16 (der Ex mit Passwort kommt auf dem neuen Gerät nicht weiter). |
| **Grenze** | Gilt nur für Kundinnen, die ihn einrichten; die anderen bleiben bei den Massnahmen oben. |
| **Status, Rolle** | geplant; Entwicklung Konto-Dienst; Owner: Security Champion. |

## Entscheidung E2: Token statt Server-Sitzung

Beantwortet die Frage «Wie weiss der Reservierungs-Dienst, wer anfragt, und wo liegt der Ausweis?». Gilt für T4, T7, T8, T9, T10 und T12.

| | |
|---|---|
| **Entscheidung** | Der Konto-Dienst gibt nach der Anmeldung ein unterschriebenes Token aus, 15 Minuten gültig. Es liegt in einem Cookie mit HttpOnly, Secure und SameSite=Strict, das der Konto-Dienst setzt, nicht in localStorage. Das Cookie läuft mit dem Token ab. Der Reservierungs-Dienst prüft Unterschrift und Ablauf selbst. |
| **Warum zwei Dienste** | Passwort-Hashes, Reset und der Signierschlüssel liegen nur im Konto-Dienst. Der Reservierungs-Dienst kennt nur den öffentlichen Schlüssel (T9) und kann kein Token ausstellen; ein Fehler in der Reservierung öffnet so keine Konten. |
| **Warum Cookie statt localStorage** | Ein Skript, das in die Seite gelangt (XSS), kann ein HttpOnly-Cookie nicht lesen und das Token nicht kopieren; localStorage liest jedes Skript der Seite. Es kann nur noch aus dem offenen Browser in Julias Namen Anfragen schicken. Dagegen helfen Content-Security-Policy und Output-Encoding (T7). |
| **Verworfene Alternative** | **Serverseitige Sitzung.** Beide Dienste bräuchten einen gemeinsamen Sitzungsspeicher, und jede Anfrage fragte dort nach (Kopplung; fällt er aus, steht beides). Für die erste Version mit einem Backend gilt sie trotzdem (siehe «In welcher Reihenfolge wir bauen»). |
| **Kosten** | **CSRF:** Der Browser schickt das Cookie von selbst mit. Dagegen SameSite=Strict und ein Anti-CSRF-Token bei jeder Anfrage, die etwas ändert. Ein Link aus einer Mail öffnet die Seite beim ersten Aufruf ohne Cookie; Reset- und Bestätigungslinks tragen ihr eigenes Einmal-Token und brauchen es nicht. |
| **Tab schliessen (T12)** | Das Cookie überlebt das Schliessen eines Tabs, aber nicht den Ablauf des Tokens nach 15 Minuten. Abmelden löscht es und setzt das Token auf die Sperrliste. |
| **Status, Rolle** | geplant; Entwicklung Konto-Dienst und Frontend; Owner: Security Champion. |

## Womit wir leben

Akzeptierte Restrisiken, bewusst und mit Verantwortlichem. Die Annahme zeichnet der Security Champion ab; der Reviewer prüft sie am Gate G1 ([SDLC-Skizze](sdlc.html)).

| Risiko | Warum wir es annehmen | Typ | Owner |
|---|---|---|---|
| **Zugriff auf Julias Postfach (T5, Priorität Hoch).** Wer ihre Mails liest, kann das Konto dauerhaft übernehmen. | Das Postfach liegt nicht bei uns. Wir machen den Schaden kleiner (Storno rückgängig, zweiter Faktor für den Reset) und die Übernahme bemerkbar (Mail und Banner nach jedem Reset, «überall abmelden»), verhindern sie aber nicht: Wer das Postfach liest, liest die Mail auch. Ohne zweiten Faktor kann Julia die Übernahme nicht selbst rückgängig machen; zurück kommt sie nur über die Wiederherstellung, die unter «Bewusst offen» steht. | akzeptieren | Security Champion |
| **Ein gestohlenes Token gilt bis zu 15 Minuten (T7),** wenn Julia den Diebstahl nicht bemerkt und sich nicht abmeldet. | Kürzer wäre sicherer, aber sie müsste sich ständig neu anmelden. | akzeptieren | Security Champion |
| **Der E-Mail-Dienst sieht jeden Link.** | Wir vertrauen ihm; ein Link gilt nur 15 Minuten und einmal. Den Versand überlassen wir bewusst dem Anbieter. | akzeptieren | Security Champion |
| **Gezielte Verzögerung für Julia (T1).** Wer aus demselben Netz wie sie (gleiche IP, neues Gerät) absichtlich falsche Passwörter versucht, verzögert ihre Anmeldung bis zu 15 Minuten. | Eine harte Sperre wäre schlimmer (Julia bliebe draussen); die Wartezeit ist je Paar aus Konto und Quelle gedeckelt, und ein bekanntes Gerät oder der zweite Faktor überspringt sie. | akzeptieren | Security Champion |
| **Verteiltes Credential Stuffing mit richtigen Passwörtern (T1).** Viele IPs, ein Versuch je Konto, das Passwort stimmt. | Die Anmeldung gelingt, darum sehen Zähler und Alarm es spät oder gar nicht. Nur der zweite Faktor und die Prüfung gegen Leak-Listen beim Setzen des Passworts stoppen es; wer keinen zweiten Faktor eingerichtet hat und ein wiederverwendetes, nicht gelistetes Passwort nutzt, bleibt offen. | akzeptieren | Security Champion |
| **Wer das Passwort kennt, ist für uns Julia (T16),** solange sie keinen zweiten Faktor eingerichtet hat. | Wir machen eine Anmeldung auf einem neuen Gerät bemerkbar und halten die neue Adresse zurück; verhindern können wir es nicht. | akzeptieren | Security Champion |
| **Die Hotline kann sich täuschen lassen (T15).** | Darum darf sie wenig: nur einen Code an die Adresse im Konto schicken. | akzeptieren | Hotline-Leitung (Schulung), Security Champion (Restrisiko) |
| **Horten mit echten Konten (T14) und verteiltes Horten.** Viele IPs und echte Postfächer umgehen die Grenze je Konto, Gerät und IP. | Zwei offene Reservierungen je Konto lassen etwas Spielraum; den nehmen wir in Kauf, damit Familien zwei Abteile reservieren können. Gegen verteiltes Horten bleiben die Obergrenze je Grösse und Standort, die Freigabe nach 24 Stunden ohne Bestätigung und der Alarm; ganz verhindern können wir es nicht. | akzeptieren | Security Champion |
| **Fehlversuchs-Zähler nach leerem Cache (T10).** Ein Angreifer bekommt seine Versuche einmal zurück. | Der Cache ist kein Angriffsziel an sich, die Passwortliste gegen bekannte Lecks wirkt weiter, und der Zähler baut sich sofort neu auf. | akzeptieren | Security Champion |
| **Phishing.** Julia gibt Passwort oder Code auf einer gefälschten Seite ein. | Mails nur mit Links auf unsere Domain, nie Passwort oder Code in einer Mail, wir raten zum Passkey; verhindern können wir es nicht, solange der Faktor freiwillig ist. | akzeptieren | Security Champion |
| **Schadsoftware auf Julias Gerät.** | Dagegen kann die App nichts tun. | akzeptieren | Security Champion |

## Bewusst weggelassen

Die Volumenprüfung selbst (sie braucht kein Konto), Zahlung, mehrere Rollen (wäre TT02), der Betrieb des Servers. Allgemeine Web-Lücken wie SQL Injection deckt das Framework ab; sie gehören nicht in eine Liste zu unserem Schwerpunkt.

## In welcher Reihenfolge wir bauen

Zuerst die Regeln aus den Szenarien, weil sie in unserer eigenen Geschäftslogik sitzen und kein Werkzeug sie findet: T14, dann T12. Bei gleicher Priorität bauen wir zuerst, was wenig Aufwand kostet (Spalte «Aufwand»); die Billigkeit einer Massnahme steht nicht in der Priorität. Die erste Version kommt mit weniger aus: ein einziges Backend statt zwei Diensten, kein Cache, und der Server merkt sich die Anmeldung selbst (Sitzung), statt ein Token auszugeben (E2). Dann entfallen T7 bis T10; T8 steht darum in der Priorität weit vorn (Rang 2), in der Bauordnung aber hinten, denn ohne Token gibt es nichts zu fälschen. Bei T4 läuft die Sitzung statt des Tokens nach 15 Minuten ab, und die Fehlversuche aus T1 zählt das Backend in der Datenbank. Token und Cache kommen dazu, sobald Konto und Reservierung getrennt laufen sollen.

## Bewusst offen

- Welcher E-Mail-Dienst und welche Datenbank gebaut werden, ist nicht entschieden; das Modell hängt nicht davon ab.
- Bleibt die Box nach einem Storno wirklich 48 Stunden frei (T5, T16)? Das kostet den Anbieter etwas.
- Reichen 2 offene Reservierungen je Konto (T14), oder brauchen Firmenkunden mehr?
- Darf die Hotline gar keine Adresse ändern (T15), auch wenn Julia ihr Postfach wirklich verloren hat? Dann braucht es einen anderen Weg.
  - **Vorschlag, nicht entschieden: Wiederherstellung bei verlorenem Postfach.** Entweder persönlich am Standort mit Ausweis, oder ein verzögerter Adresswechsel, bei dem die alte Adresse benachrichtigt wird und widersprechen kann.
- Wie hoch ist die Obergrenze für unbestätigte Reservierungen je Grösse und Standort (T14)? Entwurfswert noch offen.
