---
title: "SDLC-Skizze"
---

# SDLC-Skizze: Konto und Login

Günters Vorgabe für die SDLC-Skizze: eine Folie mit den Massnahmen je Phase, dazu die Security Gates. Sie bringt keine Punkte, ist aber Grundlage für die Fragen im Fachgespräch. Seit Version 4 seiner Folien (Folie 224) gehören auf die Folie: wenige Massnahmen je Phase, die zum Produkt passen; Gates mit Kriterium und Konsequenz; phasenübergreifende Massnahmen getrennt von den Phasen; der Bezug zum Threat Model.

Die Folie steht in der [Threat-Model-Präsentation](Threat-Model-Lagerraum.pptx) vor «KI-Einsatz» (gebaut mit `tools/build_threat_deck.py`). Die eigene [SDLC-Präsentation](SDLC-Lagerraum.pptx) (17 Folien, davon 8 sichtbar, gebaut mit `tools/build_sdlc_deck.py`) zeigt die Schleife mit den Gates, die Gate-Tabelle, T12 als Beispiel und den Stand heute; ihre Folie 2 ist die eine Folie nach Folie 224. Dahinter liegt ausgeblendet die Reserve: die Phasen im Detail mit je einem Gate, die phasenübergreifenden Massnahmen und die Fragen im Fachgespräch. Diese Seite hält die Details fest.

Die Phasen sind die aus Günters Folie «DevOps Lebenszyklus». Die Skizze gilt, wie das [Threat Model](./), für die fertige App mit Konto-Dienst, Reservierungs-Dienst, Cache und E-Mail-Dienst. T1 bis T11 sind die Klassiker von dort (Grundschutz), T12 bis T16 die Szenarien aus unserem Produkt, A01 bis A10 die OWASP Top 10:2025. «Folie» meint Günters Foliensatz, Version 4 (Folien 1 bis 187 sind dieselben wie in Version 3; 188 bis 226 sind neu und behandeln die Phasen einzeln).

![SDLC: acht Phasen als Rundlauf, Gates G1 bis G6](sdlc.svg)
*Figure: Oben läuft die Entwicklung von Plan bis Test, unten der Betrieb von Release bis Monitor. Die schwarzen Marken sind die Gates. Was Monitor findet, geht zurück in Plan.*

## Massnahmen je Phase

| Phase | Was wir für Konto und Login tun | Gegen | Folie |
|---|---|---|---|
| **Plan** | Threat Model nach STRIDE. Anforderungen als User Stories, zum Beispiel «Als Julia will ich, dass das Formular *Passwort vergessen* nicht verrät, ob ich Kundin bin.» Abuse Cases aus unserem Produkt: Adresse mit fremdem Token ändern (T12), fremde Reservierung mit Nummer und E-Mail ins eigene Konto holen (T13), Abteile mit Wegwerf-Konten horten (T14), Hotline um eine neue Adresse bitten (T15), Anmeldung mit bekanntem Passwort aus dem eigenen Haushalt (T16). Die neue Wohnadresse fragen wir erst bei Mietbeginn ab (T16, eliminieren). Für jede Bedrohung ein Sicherheitstest (siehe unten). Für jede Massnahme eine verantwortliche Person. | T1–T16, A06 | 161, 118 |
| **Code** | Die Anforderungen aus Plan umsetzen, zum Beispiel Fehlversuche je Konto und IP im Cache zählen (T1) und die Sperrliste für Token (T7). Die Regeln aus den Szenarien sitzen im Backend: Adresse ändern nur mit Passwort (T12), Reservierung hinzufügen nur per Bestätigungslink (T13), höchstens 2 offene Reservierungen (T14), das Support-Tool ändert keine Adressen (T15), Mail bei Anmeldung auf neuem Gerät (T16). Bewährte Bibliotheken für das Prüfen der Token (Unterschrift und Ablaufzeit), für Argon2id und für Zufallswerte (CSPRNG). Nichts davon schreiben wir selbst. Der Signierschlüssel steht nie im Repository. Logs enthalten weder Passwort noch Token. KI-Review des Diffs vor der Zweitfreigabe (er ersetzt die zweite Person nicht); Review durch eine zweite Person, auch für Konfiguration und Pipeline; Branch Protection auf `main`. | T1, T2, T7, T8, T9, T11, T12–T16, A01, A04, A07, A08 | 94, 124, 135, 188 |
| **Build** | Gebaut wird nur auf dem Build-Service, nicht auf einem Entwicklerrechner. Lockfile und bewusst gewählte Versionen. Abhängigkeiten laufend auf bekannte Schwachstellen prüfen (SCA, zum Beispiel OWASP Dependency-Check), vor allem die Bibliotheken für Token und Passwort-Hash. Statische Code-Analyse (SAST). Das Artefakt wird signiert, dazu eine SBOM, also eine Stückliste der Komponenten. | T8, T11, A03 | 88, 12, 197, 202 |
| **Test** | Die Sicherheitstests aus der Plan-Phase laufen bei jedem Build mit. Dazu ein DAST-Lauf mit ZAP gegen die Testumgebung. Bei den Szenarien testen wir die ganze Kette, nicht nur einen Schritt. Logikfehler wie T13 und T14 findet ZAP nicht; die decken unsere eigenen Tests ab. Abgleich mit dem Threat Model: Hat jede Bedrohung einen grünen Test? | T1–T16, A06, A07 | 118, 107, 205, 208 |
| **Release** | Ausgeliefert wird nur, was die Pipeline gebaut hat, mit Signatur. Ändert ein Release etwas am Konto oder Login, wird das Threat Model vorher nachgezogen. Final Security Review mit Checkliste (siehe G5). | T9, A08 | 135, 211 |
| **Deploy** | Ausgerollt wird nur, was signiert ist und dessen Signatur geprüft wurde. Der Signierschlüssel liegt als Geheimnis nur beim Konto-Dienst; der Reservierungs-Dienst kennt nur den öffentlichen Teil. Cache und Datenbank sind nur im internen Netz erreichbar. TLS und HSTS. Keine Standardpasswörter, Debug aus. | T9, T10, T11, A02, A04 | 82, 94, 214 |
| **Operate** | Signierschlüssel und API-Schlüssel des E-Mail-Dienstes regelmässig wechseln. Updates der Abhängigkeiten zeitnah einspielen. Backups verschlüsselt und nur für wenige Personen lesbar. Ein Ablauf für «Konto übernommen»: Konto sperren, Token ungültig machen, alte Adresse wiederherstellen, Storno rückgängig machen. Den Ablauf üben wir einmal. Die Hotline ändert keine Adressen, sie schickt nur einen Code an die Adresse im Konto; jede Aktion im Support-Tool steht im Audit-Log. | T5, T9, T11, T15, A03 | 88, 12, 215 |
| **Monitor** | Alarm mit festen Schwellen: viele Fehlversuche je Konto oder IP, viele Reset-Anfragen, Adresswechsel mit kurz darauf folgendem Reset (T12), viele Reservierungen und Stornos aus einer Quelle (T14), Cache nicht erreichbar (ohne Cache fehlen Sperrliste und Zähler). Das Audit-Log des Support-Tools wird ausgewertet (T15). Neue CVEs in den Komponenten gleichen wir mit der SBOM ab. Jeder Fund geht zurück in Plan, und das Threat Model wird neu bewertet. | T1, T2, T7, T10, T12, T14, T15, A09 | 140, 216 |

## Security Gates

Ein Gate ist eine Bedingung, ohne die die nächste Phase nicht beginnt. Nach Günter (Folie 212) hat jedes Gate ein Kriterium, einen Nachweis und eine Konsequenz: «Ein Gate ohne Konsequenz ist nur eine Empfehlung.»

| Gate | Übergang | Kriterium | Nachweis | Wenn nicht erfüllt | Gibt frei |
|---|---|---|---|---|---|
| G1 | Plan → Code | Eine zweite Person hat das Threat Model geprüft. Jede Bedrohung hat eine Massnahme, einen Test und eine verantwortliche Rolle. | Review im Ticket, Checkliste T1–T16 abgehakt | Die Umsetzung beginnt nicht, die Story bleibt in Plan. | Security Champion |
| G2 | Code → Build | KI-Review des Diffs vor der Zweitfreigabe, dann Review durch eine zweite Person (sie entscheidet); der Secret-Scan findet nichts. | Freigabe im Pull Request, Report des Secret-Scans | Merge ist technisch blockiert (Branch Protection). | Reviewer |
| G3 | Build → Test | Kein offener hoher Fund (CVSS ≥ 7.0) aus dem Abhängigkeits-Check (SCA) und der SAST. | Report der Pipeline | Der Build schlägt fehl. | Pipeline; Ausnahme durch den Security Champion |
| G4 | Test → Release | Alle Sicherheitstests T1–T16 und E1 grün, auch die Ketten wie T12; der DAST-Lauf ohne hohen Fund (CVSS ≥ 7.0). | Testreport der Pipeline | Kein Release-Kandidat, der Fix geht zurück in Code. | Pipeline |
| G5 | Release → Deploy | Final Security Review mit Checkliste: Signierschlüssel gesetzt und nicht der aus der Testumgebung, TLS an, Debug aus, Cache und Datenbank von aussen nicht erreichbar. | Checkliste im Freigabe-Ticket | Das Release wird verschoben, oder es gibt eine Ausnahme mit Risikoakzeptanz. | Security Champion, nicht wer das Release gebaut hat |
| G6 | Deploy → Operate | Smoke-Test in der neuen Umgebung: anmelden, abmelden, Passwort zurücksetzen. | Log der Pipeline | Automatischer Rollback auf die alte Version. | Pipeline |

Operate und Monitor laufen ohne Gate. Was sie finden, führt zurück in die Plan-Phase.

**«Hoch» an G3 und G4** heisst CVSS ≥ 7.0. Ein Fund ohne CVSS-Wert (ZAP) zählt als hoch, wenn das Werkzeug ihn mit «High» meldet. Die Spalte «Gibt frei» steht auch auf der SDLC-Folie; rot = Hoch, gelb = Mittel gilt dort für die T-Marken.

Ausnahmen an einem Gate sind möglich, aber befristet, begründet und vom Security Champion genehmigt; sie stehen im Ticket (Folie 212). Rollen: Security Champion: Leon Aissa, Reviewer: Julian Thäsler [Gruppe bestätigen].

## Phasenübergreifende Massnahmen

Diese Massnahmen gehören zu keiner einzelnen Phase (Folie 219).

| Massnahme | Was wir tun |
|---|---|
| **Security Champion** | Leon Aissa (Reviewer: Julian Thäsler) [Gruppe bestätigen]. Gibt G1 und G5 frei und genehmigt Ausnahmen. |
| **Schwachstellenmanagement** | Jeder Fund bekommt eine eigene ID und eine Bewertung (CVSS), dann wird entschieden, wann gefixt wird und wer informiert wird. Ausgenutzte Schwachstellen melden wir nach dem CRA innerhalb von 24 und 72 Stunden (Folien 12, 220–222). |
| **Training** | OWASP Cheat Sheets für Authentication, Forgot Password und Password Storage; einmal gemeinsam mit ZAP gegen die Testumgebung. Für die Hotline: Die Reservierungsnummer ist kein Ausweis (T15). |
| **Threat Model pflegen** | Bei jeder Änderung an Konto oder Login und nach jedem Fund aus Monitor. |

## Sicherheitstests je Bedrohung

Diese Tests legen wir in der Plan-Phase fest. Sie laufen in der Test-Phase und sind die Bedingung für G4.

| Nr. | Test | Erwartet |
|---|---|---|
| T1 | Zehn Fehlversuche für ein Konto; Fehlversuche für zehn Konten von einer IP | Zehn Fehlversuche für ein Konto: Die Wartezeit wächst. Fehlversuche für zehn Konten von einer IP: Der IP-Zähler schlägt an. Ein Passwort aus einer bekannten Leak-Liste wird beim Anlegen abgelehnt. |
| T2 | Reset-Link nach 15 Minuten öffnen; denselben Link zweimal benutzen | Beide Male abgelehnt. |
| T3 | Konto anlegen, Adresse nicht bestätigen, dann anmelden | Anmelden geht nicht. Eine ohne Konto gemachte Reservierung hängt nicht an diesem Konto. |
| T4 | Mit einem 16 Minuten alten Token ansehen; Stornieren ohne erneute Passworteingabe | Beides abgelehnt. |
| T5 | Stornieren, danach innerhalb von 48 Stunden rückgängig machen; Passwort zurücksetzen | Die Reservierung ist wieder da, die Box war in der Zeit nicht vergeben. Nach dem Reset geht eine Mail an die Kontoadresse, beim nächsten Anmelden steht das Banner, ältere Token sind abgelehnt. |
| T6 | «Passwort vergessen» und «Konto anlegen» mit bekannter und unbekannter Adresse | Gleicher Text, gleicher Statuscode, keine messbar andere Antwortzeit. |
| T7 | Abmelden, dann das alte Token weiter benutzen; Passwort zurücksetzen, dann ein älteres Token benutzen; Cookie-Eigenschaften prüfen; Änderung ohne Anti-CSRF-Token senden | Beide Token abgelehnt. Das Cookie trägt HttpOnly, Secure und SameSite=Strict, das Token liegt nicht in localStorage. Die Änderung ohne Anti-CSRF-Token wird abgelehnt (E2). |
| T8 | Token mit falscher Unterschrift, mit `alg: none`, abgelaufenes Token | Alle abgelehnt. |
| T9 | Secret-Scan über das Repository samt Verlauf; Konfiguration des Reservierungs-Dienstes prüfen | Kein Fund. Der Reservierungs-Dienst hat nur den öffentlichen Schlüssel. |
| T10 | Cache stoppen; Cache leer neu starten | Ohne Cache: Anmelden, Ändern, Stornieren und Ansehen mit Token abgelehnt (fail closed); Reservieren ohne Konto geht. Nach dem Neustart: alle vorher ausgestellten Token abgelehnt. |
| T11 | Datenbank nach dem Anlegen von zwei Konten mit demselben Passwort ansehen | Nur Argon2id-Hashes, kein Klartext. Die beiden Hashes sind verschieden (eigener Salt). |
| T12 | Mit offenem Token die Adresse ohne Passwort ändern, dann Reset anfordern; nach einem Adresswechsel mit Passwort sofort Reset anfordern | Adresswechsel ohne Passwort abgelehnt. Nach dem Wechsel geht 48 Stunden kein Reset an die neue Adresse, die alte bekommt eine Mail. |
| T13 | Mit eigenem Konto eine fremde Reservierung über Nummer und E-Mail hinzufügen; Storno ohne Konto nur mit Nummer und E-Mail | Beides abgelehnt; es geht nur ein Bestätigungslink an die E-Mail der Reservierung, einmal und innerhalb von 15 Minuten. «Teilen» erzeugt einen Link ohne Nummer und Adresse. |
| T14 | Drei Reservierungen mit einem Konto; je zwei mit zwei Konten vom selben Gerät; Konto mit Wegwerf-Adresse anlegen; Reservierung ohne Bestätigung 24 Stunden stehen lassen; Obergrenze je Grösse und Standort ausschöpfen | Die dritte Reservierung, die Reservierungen vom zweiten Konto und das Konto mit Wegwerf-Adresse werden abgelehnt. Die unbestätigte Reservierung ist nach 24 Stunden frei; die Obergrenze je Grösse und Standort greift. |
| T15 | Im Support-Tool die Adresse eines Kontos ändern | Die Funktion gibt es nicht. «Code schicken» geht an die Adresse im Konto und steht mit Mitarbeiter-ID im Audit-Log. |
| T16 | Mit richtigem Passwort von einem neuen Gerät anmelden; Konto vor Mietbeginn ansehen | Die alte Sitzung bleibt, Julia bekommt eine Mail mit «überall abmelden». Vor Mietbeginn steht keine neue Wohnadresse im Konto. |
| E1 | Support-Login ohne zweiten Faktor | Abgelehnt. |
| E1 | Konto mit zweitem Faktor: Reset, Adresswechsel und Anmeldung auf einem neuen Gerät jeweils ohne Faktor | Jeweils abgelehnt. |
| E1 | Wiederherstellungscode zweimal benutzen | Beim zweiten Mal abgelehnt. |
| E1 | Mit offenem Token einen Faktor einrichten oder entfernen, ohne Passwort | Abgelehnt. |

In der ersten Version ohne Token und Cache (siehe Threat Model, E2 und «In welcher Reihenfolge wir bauen») entfallen T7 bis T10. Dafür kommt ein Test dazu: Die Sitzung läuft nach 15 Minuten ab und gilt nach dem Abmelden nicht mehr.

## Ein Beispiel durch alle Phasen: T12

Günter will im Vortrag ein Beispiel von der Bedrohung über die Priorität bis zur Massnahme und zum SDLC sehen. Wir nehmen ein Szenario aus unserem Produkt, keinen Klassiker, und erzählen zuerst, wie es überhaupt dazu kommt.

**Wie es dazu kommt.** Julia prüft am geteilten PC im Pausenraum ihre Reservierung und schliesst nur den Tab; das Token gilt noch. Ein Kollege öffnet den Browser und ändert unter «Kontakt ändern» die E-Mail auf seine Adresse (Schritt 1). Dann fordert er «Passwort vergessen» an, und der Link geht zu ihm (Schritt 2). Julia ist dauerhaft ausgesperrt. Die Schwäche: Die Adresse lässt sich ohne Passwort ändern, und die alte Adresse erfährt nichts.

1. **Plan.** T12 ist Hoch: Die Wahrscheinlichkeit ist Mittel, weil es ein offenes Token braucht, die Auswirkung Hoch, weil die Folge dauerhaft ist; Mittel mal Hoch sind 6 Punkte, Rang 3 (gleichrangig mit T5, T15, T16; vor ihnen nur T14 und T8). Abuse Case «Adresse ändern mit fremdem Token»; daraus die Anforderung «Adresse ändern nur mit Passwort, Mail an die alte Adresse» und der Kettentest unten.
2. **Code.** Der Konto-Dienst verlangt beim Adresswechsel das Passwort und schickt der alten Adresse eine Mail mit «Das war ich nicht». 48 Stunden lang geht kein Reset an die neue Adresse. Die Regel sitzt im Backend, nicht nur im Formular.
3. **Test.** Die ganze Kette: offenes Token, Adresse ändern, Reset anfordern. Beides muss scheitern. Ohne grünen Test gibt es kein G4.
4. **Monitor.** Alarm, wenn auf einen Adresswechsel innerhalb kurzer Zeit ein Reset folgt. Der Fund geht zurück in Plan. Für Konten mit zweitem Faktor gilt der Faktor beim Adresswechsel schon (Entscheidung E1 im Threat Model).

## Was davon heute gilt

Der Prototyp hat kein Backend; Konto und Reservierung sind simuliert. Die Skizze beschreibt darum, wie wir die fertige App bauen würden. Heute gibt es die Browser-Prüfungen des Prototyps (`tests/flows.mjs`), aber keine Pipeline im Repository und keine Sicherheitstests für Konto und Login. G1 ist der nächste offene Schritt: das Threat Model im Team prüfen.

## Fragen für das Fachgespräch

- **Warum so früh?** Rule of Ten: Jede Phase, in der ein Fehler unentdeckt bleibt, macht ihn etwa zehnmal teurer (Folie 156). Darum stehen Threat Model und Testfälle in Plan, nicht erst in Test.
- **Warum reicht der Grundschutz nicht?** Die Klassiker T1 bis T11 hat jeder Login, und Bibliotheken lösen die meisten. Die Szenarien T12 bis T16 sitzen in unserer eigenen Geschäftslogik: Kein SAST- oder DAST-Werkzeug weiss, dass ein Adresswechsel ein Passwort braucht oder dass zwei Reservierungen je Konto reichen. Darum stehen sie als Abuse Cases in Plan und als Kettentests in Test.
- **Welche Massnahme sitzt wo, und welches Gate prüft sie?** Zum Beispiel T7: Plan legt den Test «altes Token nach dem Abmelden» fest, Code baut die Sperrliste, G4 prüft den Test, Monitor meldet einen Cache-Ausfall, weil dann die Sperrliste fehlt.
- **Was, wenn ein Gate zu teuer ist, welche Massnahme streicht ihr zuerst?** Den DAST-Lauf könnten wir weglassen; das Restrisiko tragen dann die Tests aus G4. Die Tests selbst lassen wir nicht weg, weil sie die Massnahmen gegen die hohen Bedrohungen T1, T2, T8 und T14 nachweisen, und weil nur sie die Szenarien prüfen.
- **Warum liegt das Gate hier und nicht eine Phase früher?** Am Beispiel G2: Der Secret-Scan sitzt vor dem Merge und nicht erst im Build, weil ein Schlüssel, der einmal im Git-Verlauf steht, verbrannt ist und gewechselt werden muss (T9). G4 sitzt nach Test, weil die Sicherheitstests eine laufende Testumgebung brauchen.
- **Was passiert, wenn ein Gate nicht bestanden wird?** G2, G3, G4 und G6 blockieren technisch (Branch Protection, roter Build, Rollback). Bei G1 und G5 bleibt das Ticket offen. Eine Ausnahme gibt es nur befristet, begründet und vom Security Champion genehmigt.
- **Wer ist verantwortlich?** Der Security Champion für G1, G5 und Ausnahmen, eine zweite Person für das Review an G2, die Pipeline für G3, G4 und G6.
- **Wie merkt ihr, dass eine Massnahme wirklich umgesetzt ist?** Am grünen Test für ihre Bedrohung (G4) und am Nachweis jedes Gates: Freigabe im Pull Request, Report der Pipeline, Checkliste im Freigabe-Ticket.
- **Nach welchem Standard?** OWASP ASVS sagt, welche Anforderungen nachweisbar erfüllt sein müssen. Die OWASP Cheat Sheets zeigen, wie man sie umsetzt, etwa für Authentication, Forgot Password und Password Storage. NIST SSDF beschreibt den Prozess (Folie 150). Mit OWASP SAMM liesse sich messen, wie reif der Prozess ist.
- **Was verlangt der Cyber Resilience Act davon?** SBOM und technische Doku (Build), Security-Updates über den Support-Zeitraum (Operate), Meldung ausgenutzter Schwachstellen innerhalb von 24 und 72 Stunden (Monitor). Folie 12.
- **Warum haben Operate und Monitor kein Gate?** Sie laufen dauernd. Ihr Ergebnis ist ein neuer Durchlauf ab Plan.

## KI-Vermerk

Erster Entwurf mit KI (Claude), aus Günters Folien (Version 3, nachgezogen auf Version 4) und unserem Threat Model. Von der Gruppe zu prüfen: Phasen, Gates, wer entscheidet, und ob die Tests zu dem passen, was wir bauen wollen. Für die KI-Notiz festhalten, was wir übernehmen, verwerfen oder korrigieren.
