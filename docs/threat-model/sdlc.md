---
title: "SDLC-Skizze"
---

# SDLC-Skizze: Konto und Login

Günters Vorgabe für die SDLC-Skizze: eine Folie mit den Massnahmen je Phase, dazu die Security Gates. Sie bringt keine Punkte, ist aber Grundlage für die Fragen im Fachgespräch. Seit Version 4 seiner Folien (Folie 224) gehören auf die Folie: wenige Massnahmen je Phase, die zum Produkt passen; Gates mit Kriterium und Konsequenz; phasenübergreifende Massnahmen getrennt von den Phasen; der Bezug zum Threat Model.

Die Folie liegt der Abgabe als eigene Datei bei. Sie zeigt den Ablauf nach Rollen: Was macht der KI-Agent, was prüft die Pipeline, was entscheidet ein Mensch. Diese Seite hält die Details fest. Die beiden Präsentationen im Repository ([Threat Model](Threat-Model-Lagerraum.pptx), [SDLC](SDLC-Lagerraum.pptx)) zeigen noch den Stand vor dem 14.12.2026.

Die Phasen sind die aus Günters Folie «DevOps Lebenszyklus». Die Skizze gilt, wie das [Threat Model](./), für die fertige App mit Konto-Dienst, Reservierungs-Dienst, Cache und E-Mail-Dienst. T1 bis T11 sind die Klassiker von dort (Grundschutz), T12 bis T16 die Szenarien aus unserem Produkt, A01 bis A10 die OWASP Top 10:2025. «Folie» meint Günters Foliensatz, Version 4.

![SDLC nach Rollen: KI-Agent, Pipeline, Mensch; Gates G1 bis G3](sdlc-v3-tests.svg)
*Figure: «Wir lesen nicht jede Zeile, wir legen fest, was nie passieren darf.» Drei Bahnen: KI-Agent, Pipeline, Mensch. Die petrolfarbene Linie ist T12 von Plan bis Monitor: Sie beginnt beim Menschen, der an G1 den Test zum Abuse Case schreibt oder genehmigt, läuft durch die Bahn des KI-Agenten (Code) und dann durch die Pipeline, die G2 und G3 prüft. Nur Login- und Konto-Code prüft an G2 zusätzlich ein Mensch. Der Alarm aus Monitor wird ein neues Ticket in Plan. Gefüllte Marken: heute umgesetzt; hohle: geplant.*

## Der Ablauf in zehn Sätzen

1. Grundsatz: Wir lesen nicht jede Zeile, wir legen fest, was nie passieren darf. Einen Pull Request mit 10 000 Zeilen KI-Code liest niemand gründlich; eine Freigabe wäre Abnicken. Darum entscheidet der Mensch, was getestet wird, und die Maschine prüft jede Zeile dagegen.
2. In **Plan** wird aus jeder Bedrohung ein Ticket mit Abuse Case. Ein Mensch schreibt oder genehmigt den Abuse Case als kurzen, lesbaren Test, bevor es Code gibt, für T12 «E-Mail ändern ohne Passwort → abgelehnt». Der Test liegt in einem geschützten Testordner, den der KI-Agent nicht ändern kann (CODEOWNERS und Branch Protection: Einstellungen im Repository, die festlegen, wer einen Ordner ändern und wann gemergt werden darf). Ohne genehmigten Test bekommt der KI-Agent kein Ticket (**G1**).
3. In **Code** arbeitet der KI-Agent (Claude Code mit den Regeln aus dem Repository) in einem eigenen Branch: Er schreibt den Code, bis der Test aus G1 grün ist, und öffnet einen kleinen Pull Request: ein Ticket, höchstens etwa 400 geänderte Zeilen, sonst muss er ihn teilen.
4. Das Agent-Konto darf nur Branches pushen und Pull Requests öffnen; es darf nicht mergen, den Testordner nicht ändern, hat keine Deploy-Rechte und sieht keine Produktionsgeheimnisse.
5. Auf dem Pull Request laufen alle Tests, auch der neue Abuse-Case-Test, dazu Secret-Scan (Suche nach Passwörtern und Schlüsseln im Code), SCA (Prüfung der Bibliotheken auf bekannte Lücken) und SAST (Code-Scan auf Sicherheitsfehler). Ein zweiter KI-Durchgang darf kommentieren; das ist ein Hinweis, keine Freigabe.
6. Gemergt wird nur, wenn die Pipeline alles grün meldet (**G2**). Nur wenn der Pull Request Login-, Konto- oder Adresscode berührt, prüft zusätzlich ein Mensch genau diese Dateien; durch die Grössengrenze sind das wenige Zeilen. Die KI gibt kein Gate frei.
7. In **Build** baut die Pipeline das Image mit Unit- und Integrationstests, prüft die Bibliotheken auf bekannte Lücken (SCA) und den Code (SAST), signiert das Image (Herkunftsnachweis) und legt eine SBOM dazu (Stückliste der Bibliotheken im Image).
8. In **Test** laufen Browser-Tests, die Sicherheitstests T1 bis T16 samt den Ketten T12 bis T16 und ein DAST-Lauf (Angriffstest auf die laufende App) gegen die Testumgebung. Ein Release gibt die Pipeline nur frei, wenn alle Tests grün sind, kein Fund ab CVSS 7.0 (eine schwere Lücke, hoch oder kritisch) offen ist, das Image signiert ist und die Checkliste als Code grün ist (**G3**); rot heisst kein Release, der Fehler geht als neues Ticket zurück an den Agenten.
9. Die Checkliste als Code prüft vor dem Release: Signierschlüssel nicht der aus der Testumgebung, TLS an, Debug aus, Cache und Datenbank von aussen nicht erreichbar. In **Deploy** geht die neue Version als Canary erst an wenige Nutzer und wird automatisch auf die alte Version zurückgerollt (Rollback), wenn Smoke-Test oder Alarme auffallen; das ist eine Massnahme, kein Gate.
10. In **Monitor** schlägt unter anderem der T12-Alarm an (Adresswechsel, dann Reset-Anfrage für dasselbe Konto innerhalb von 60 Minuten); jeder Alarm wird ein Ticket in Plan, und das Threat Model wird neu bewertet.

## Massnahmen je Phase

Status: **umgesetzt** gibt es heute (im Prototyp oder im DevOps-Teil), **geplant** gilt für die fertige App. Konto, Login und Reservierung sind im Prototyp nicht gebaut; nur die Volumen-API läuft im Docker-Stack api/.

| Phase | Wer | Massnahme | Status | Gegen | Folie |
|---|---|---|---|---|---|
| **Plan** | Mensch | Threat Model nach STRIDE mit T1 bis T16; Abuse Cases aus unserem Produkt: Adresse mit fremdem Token ändern (T12), fremde Reservierung mit Nummer und E-Mail ins eigene Konto holen (T13), Abteile mit Wegwerf-Konten horten (T14), Hotline um eine neue Adresse bitten (T15), Anmeldung mit bekanntem Passwort aus dem eigenen Haushalt (T16). | umgesetzt | T1–T16, A06 | 161, 118 |
| | Mensch | Je Bedrohung ein Ticket mit Abuse Case und verantwortlicher Rolle; der Abuse Case wird vor dem Code ein kurzer, lesbarer Test (siehe unten), von einem Menschen geschrieben oder genehmigt, im geschützten Testordner (G1). Die neue Wohnadresse fragen wir erst bei Mietbeginn ab (T16, eliminieren). | geplant | T1–T16 | 161 |
| **Code** | KI-Agent | Arbeitet nur an Tickets mit genehmigtem Test, in einem eigenen Branch: Code, bis der Test aus G1 grün ist, dann ein kleiner Pull Request (ein Ticket, höchstens etwa 400 geänderte Zeilen). Regeln aus den Szenarien im Backend: Adresse ändern nur mit Passwort (T12), Reservierung hinzufügen nur per Bestätigungslink (T13), höchstens 2 offene Reservierungen (T14), das Support-Tool ändert keine Adressen (T15), Mail bei Anmeldung auf neuem Gerät (T16). Bewährte Bibliotheken für Token, Argon2id und Zufallswerte (CSPRNG), nichts selbst geschrieben. | geplant | T1, T2, T7, T8, T11, T12–T16, A01, A04, A07 | 94, 124, 188 |
| | KI-Agent | Claude Code mit den Regeln aus dem Repository; keine Secrets und keine Kundendaten im Prompt. | umgesetzt | T9 | 188 |
| | Pipeline | G2: alle Tests grün, auch der neue Abuse-Case-Test; Secret-Scan, SCA und SAST ohne Befund; Pull Request höchstens etwa 400 Zeilen. Erst dann Merge; Branch Protection auf `main`, das Agent-Konto hat kein Merge-Recht. Ein zweiter KI-Durchgang kommentiert nur. | geplant | T8, T9, T12–T16, A04, A08 | 135, 188 |
| | Mensch | Nur wenn der Pull Request Login-, Konto- oder Adresscode berührt: prüft genau diese Dateien (CODEOWNERS). | geplant | T12–T16 | 135 |
| **Build** | Pipeline | Unit- und Integrationstests; ein roter Test heisst kein Image. | umgesetzt (DevOps-Teil, Docker-Build der Rechenformeln) | A06 | 197 |
| | Pipeline | Gebaut wird nur auf dem Build-Service. Lockfile; Abhängigkeiten auf bekannte Schwachstellen prüfen (SCA), vor allem die Bibliotheken für Token und Passwort-Hash; SAST. Das Image wird signiert, dazu eine SBOM. | geplant | T8, T11, A03, A08 | 88, 12, 197, 202 |
| **Test** | Pipeline | Browser-Tests der Abläufe. | umgesetzt (Prototyp, `tests/flows.mjs`) | A06 | 205 |
| | Pipeline | Sicherheitstests T1 bis T16 und E1, bei den Szenarien die ganze Kette (T12 bis T16); dazu ein DAST-Lauf mit ZAP gegen die Testumgebung. Logikfehler wie T13 und T14 findet ZAP nicht, die decken die Kettentests ab. Rot heisst: kein Release (G3), neues Ticket an den Agenten. | geplant | T1–T16, A06, A07 | 118, 107, 205, 208 |
| **Release** | Pipeline | Teil von G3, Checkliste als Code: Signierschlüssel gesetzt und nicht der aus der Testumgebung, TLS an, Debug aus, Cache und Datenbank von aussen nicht erreichbar. Ändert ein Release etwas an Konto oder Login, wird das Threat Model vorher nachgezogen. | geplant | T9, T10, T11, A02, A08 | 135, 211 |
| **Deploy** | Pipeline | Ausgerollt wird nur, was signiert ist und dessen Signatur geprüft wurde. Canary: die neue Version bekommt zuerst einen kleinen Teil der Anfragen; automatischer Rollback auf die alte Version, wenn Smoke-Test oder Alarme auffallen (Massnahme, kein Gate). Der Signierschlüssel liegt nur beim Konto-Dienst; TLS und HSTS. | geplant | T9, T10, T11, A02, A04 | 82, 94, 214 |
| | Pipeline | Traefik als Reverse Proxy. | umgesetzt (DevOps-Teil, Proof of Concept) | A02 | 214 |
| **Operate** | Mensch | Notfallablauf «Konto übernommen»: Konto sperren, Token ungültig machen, alte Adresse wiederherstellen, Storno rückgängig machen; einmal geübt. Signierschlüssel und API-Schlüssel des E-Mail-Dienstes regelmässig wechseln, Updates zeitnah einspielen, Backups verschlüsselt. Die Hotline ändert keine Adressen; jede Aktion im Support-Tool steht im Audit-Log. | geplant | T5, T9, T11, T15, A03 | 88, 12, 215 |
| **Monitor** | Pipeline | Alarme mit festen Schwellen: Adresswechsel, dann Reset-Anfrage für dasselbe Konto (T12); viele Fehlversuche je Konto oder IP (T1), viele Reset-Anfragen (T2), viele Reservierungen und Stornos aus einer Quelle (T14), Cache nicht erreichbar (T7, T10); Audit-Log des Support-Tools (T15); neue CVEs gegen die SBOM. Jeder Alarm wird ein Ticket in Plan. | geplant | T1, T2, T7, T10, T12, T14, T15, A09 | 140, 216 |

## Security Gates

Ein Gate ist eine Bedingung, ohne die die nächste Phase nicht beginnt. Nach Günter (Folie 212) hat jedes Gate ein Kriterium, einen Nachweis und eine Konsequenz: «Ein Gate ohne Konsequenz ist nur eine Empfehlung.» Die Konsequenz steht auch auf der Folie, nach dem Pfeil.

| Gate | Übergang | Kriterium | Nachweis | Konsequenz | Entscheidet |
|---|---|---|---|---|---|
| G1 | Plan → Code | Der Abuse Case aus dem Threat Model steht als kurzer, lesbarer Test (T12: «E-Mail ändern ohne Passwort → abgelehnt»), von einem Menschen geschrieben oder genehmigt, im geschützten Testordner, den der KI-Agent nicht ändern kann. | Genehmigter Test im Ticket und im Testordner | Kein Auftrag an den KI-Agenten, das Ticket bleibt in Plan. | Mensch |
| G2 | Code → Build (Merge) | Pull Request klein (ein Ticket, höchstens etwa 400 geänderte Zeilen, sonst teilt ihn der Agent); alle Tests grün, auch der neue Abuse-Case-Test; Secret-Scan, SCA und SAST ohne Befund. Berührt er Login-, Konto- oder Adresscode, prüft ein Mensch genau diese Dateien. | Report der Pipeline; bei Login-/Kontocode die Freigabe dieser Dateien | Kein Merge: technisch gesperrt (Branch Protection; das Konto des KI-Agenten darf nicht mergen). | Pipeline; Mensch nur für Login-/Kontocode |
| G3 | Test → Release | Unit- und Integrationstests sowie die Sicherheitstests T1–T16 und E1 grün, auch die Ketten T12–T16; kein Fund ab CVSS 7.0 aus SAST und SCA; Image signiert; Checkliste als Code grün. | Report der Pipeline | Kein Release; der Fehler wird ein neues Ticket. | Pipeline; Ausnahme durch den Security Champion |

Operate und Monitor laufen ohne Gate; ihr Ergebnis ist ein neues Ticket in Plan, auch der T12-Alarm. Canary und automatischer Rollback in Deploy sind eine Massnahme, kein Gate: Sie entscheiden nicht vorher, ob es weitergeht, sondern begrenzen den Schaden danach. Die KI gibt kein Gate frei.

**«Hoch» an G3** heisst CVSS ≥ 7.0 (Common Vulnerability Scoring System: Schwere einer Lücke auf einer Skala von 0 bis 10, ab 7 hoch oder kritisch). Ein Fund ohne CVSS-Wert (ZAP) zählt als hoch, wenn das Werkzeug ihn mit «High» meldet.

**Ausnahmen** an einem Gate sind möglich, aber befristet (höchstens 30 Tage), begründet und vom Security Champion genehmigt; sie stehen im Ticket mit Risikoakzeptanz (Folie 212). Rollen: Security Champion und der Mensch, der Login- und Kontocode prüft (Reviewer), sind Rollen der Gruppe; die Zuordnung zu Personen ist nicht dokumentiert.

**Änderung vom 14.12., 13:00: Tests statt Zeilen.** Vorher sollte an G2 ein Mensch jeden Pull Request lesen. Das ist unrealistisch: Einen Pull Request mit 10 000 Zeilen liest niemand gründlich. Jetzt legt der Mensch an G1 fest, was nie passieren darf (der Abuse Case als Test, vor dem Code); G2 prüft die Pipeline, und ein Mensch liest nur Login-, Konto- und Adresscode.

**Änderung gegenüber dem Stand vom 11.12.: drei statt sechs Gates.** Günter will eine Folie ohne Vollständigkeitsanspruch, lieber wenige Massnahmen, die man begründen kann (Folie 224); sein Beispiel auf Folie 212 hat drei Gates. G1 und G2 bleiben; neu ist, dass der KI-Agent ohne genehmigten Test kein Ticket bekommt, dass das Agent-Konto nicht mergen kann und dass SAST schon den Pull Request kommentiert. Die früheren Prüfungen nach dem Build, nach dem Test und vor dem Deploy sind jetzt ein Gate G3 vor dem Release, weil dieselbe Pipeline sie in einem Lauf prüft. Das frühere Gate nach dem Deploy (Canary mit automatischem Rollback) ist jetzt eine Massnahme in Deploy.

## Phasenübergreifende Massnahmen

Diese Massnahmen gehören zu keiner einzelnen Phase (Folie 219).

| Massnahme | Was wir tun | Status |
|---|---|---|
| **KI-Regeln** | Keine Secrets und keine Kundendaten im Prompt. KI-Code wird nicht Zeile für Zeile gelesen, sondern gegen die Tests aus G1 geprüft; den Testordner kann der KI-Agent nicht ändern. Das Agent-Konto hat nur Branch- und Pull-Request-Rechte. | Prompt-Regel umgesetzt, Rest geplant |
| **Security Champion** | Rolle der Gruppe; welche Person, ist nicht dokumentiert. Schreibt oder genehmigt die Abuse-Case-Tests an G1 und genehmigt Ausnahmen. Zieht einmal im Monat einen gemergten Pull Request und verfolgt ihn vom Ticket über den Test bis zum Gate-Nachweis. | geplant |
| **Schwachstellenmanagement** | Jeder Fund bekommt eine eigene ID und eine Bewertung (CVSS), dann wird entschieden, wann gefixt wird und wer informiert wird. Ausgenutzte Schwachstellen melden wir nach dem CRA innerhalb von 24 und 72 Stunden (Folien 12, 220–222). | geplant |
| **Training** | OWASP Cheat Sheets für Authentication, Forgot Password und Password Storage. Für die Hotline: Die Reservierungsnummer ist kein Ausweis (T15). | geplant |
| **Threat Model pflegen** | Bei jeder Änderung an Konto oder Login und nach jedem Alarm aus Monitor. | Threat Model umgesetzt, Pflege geplant |

## Sicherheitstests je Bedrohung

Diese Tests legen wir in der Plan-Phase im Ticket fest; ein Mensch schreibt oder genehmigt sie vor dem Code (G1), und sie liegen im geschützten Testordner. Der neue Test muss an G2 grün sein. Sie laufen in der Test-Phase und sind eine Bedingung für G3.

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

Günter will im Vortrag ein Beispiel von der Bedrohung über die Priorität bis zur Massnahme und zum SDLC sehen. Wir nehmen ein Szenario aus unserem Produkt, keinen Klassiker.

**Wie es dazu kommt.** Julia prüft am geteilten PC im Pausenraum ihre Reservierung und schliesst nur den Tab; das Token gilt noch. Ein Kollege öffnet den Browser und ändert unter «Kontakt ändern» die E-Mail auf seine Adresse (Schritt 1). Dann fordert er «Passwort vergessen» an, und der Link geht zu ihm (Schritt 2). Julia ist dauerhaft ausgesperrt. Die Schwäche: Die Adresse lässt sich ohne Passwort ändern, und die alte Adresse erfährt nichts.

1. **Plan.** T12 ist Hoch: Wahrscheinlichkeit Mittel, weil es ein offenes Token braucht, Auswirkung Hoch, weil die Folge dauerhaft ist; 6 Punkte, Rang 3 (gleichrangig mit T5, T15, T16; vor ihnen nur T14 und T8). Das Ticket bekommt den Abuse Case «Adresse ändern mit fremdem Token»; ein Mensch schreibt oder genehmigt ihn als Test «E-Mail ändern ohne Passwort → abgelehnt» samt Kettentest, im geschützten Testordner. Erst dann bekommt der KI-Agent das Ticket (G1).
2. **Code.** Der KI-Agent schreibt die Regel, bis der Test aus G1 grün ist: Adresse ändern nur mit Passwort, Mail an die alte Adresse mit «Das war ich nicht», 48 Stunden kein Reset an die neue Adresse. Dann öffnet er den Pull Request.
3. **G2.** Die Pipeline merged nur, wenn der Pull Request klein ist, alle Tests grün sind (auch der neue T12-Test) und die Scans sauber sind. Weil er Konto-Code berührt, prüft ein Mensch genau diese Dateien: Sitzt die Regel im Konto-Dienst und nicht nur im Formular?
4. **Test.** Die ganze Kette: offenes Token, Adresse ändern, Reset anfordern. Beides muss scheitern, sonst kein G3 und kein Release.
5. **Release und Deploy.** Die Pipeline prüft vor dem Release Signatur und Checkliste (G3); im Canary gehört «Passwort zurücksetzen» zum Smoke-Test, sonst automatischer Rollback.
6. **Monitor.** Alarm, wenn auf einen Adresswechsel innerhalb von 60 Minuten eine Reset-Anfrage für dasselbe Konto folgt; der Alarm wird ein Ticket in Plan. Für Konten mit zweitem Faktor gilt der Faktor beim Adresswechsel schon (Entscheidung E1 im Threat Model).

## Heute umgesetzt und geplant

| Heute umgesetzt | Wo |
|---|---|
| Threat Model mit T12–T16 und Abuse Cases | `docs/threat-model/index.md` |
| KI (Claude in Claude Code) mit Regeln im Repository; Eingaben ohne echte Kundendaten | `ki-notiz.md` |
| Docker-Build: ein roter Test, kein Image (36 von 36 Tests grün) | Pipeline der Rechenformeln (DevOps-Teil), nicht Konto und Login |
| Unit-, Integrations- und Browser-Tests (159 Browser-Prüfungen am 13.12.) | Prototyp, `tests/flows.mjs` |
| Traefik als Reverse Proxy, Proof of Concept | DevOps-Teil |

Geplant ist alles andere: Agent mit eigenem Konto, Abuse-Case-Tests vor dem Code im geschützten Testordner, Grössengrenze für Pull Requests, Mensch prüft Login- und Kontocode, SAST, SCA, Secret-Scan, Kettentests, DAST, Signatur und SBOM, Checkliste als Code, Canary und Rollback, Alarme. Konto, Login und Reservierung sind im Prototyp nicht gebaut; nur die Volumen-API läuft im Docker-Stack api/. Der nächste offene Schritt ist G1: das Threat Model im Team prüfen.

**Annahmen (geplante Schwellen, keine Messwerte):** Höchstens etwa 400 geänderte Zeilen je Pull Request. T12-Alarm bei Adresswechsel und Reset-Anfrage für dasselbe Konto innerhalb von 60 Minuten, ein Fall genügt. Canary: 10 % der Anfragen für 30 Minuten. Ausnahmen höchstens 30 Tage. Stichprobe einmal im Monat. CVSS 7.0 und 48 Stunden stammen aus dem Threat Model.

## Fragen für das Fachgespräch

- **Warum lasst ihr überhaupt eine KI Pull Requests öffnen?** Wir haben Threat Model, SDLC-Skizze und Folien schon mit Claude in Claude Code entworfen; es ist ehrlicher, den Prozess für das zu bauen, was wir tun. Der Pull Request ist die billigste Stelle zum Prüfen: Der Abuse-Case-Test steht schon vor dem Code fest, und bis die Pipeline alles grün meldet, ist der Pull Request nur ein Vorschlag.
- **Was, wenn der KI-Reviewer etwas übersieht?** Damit rechnen wir: Er ist ein Filter, kein Gate. Eine KI, die eine KI prüft, ist keine unabhängige Prüfung (so steht es in unserer KI-Notiz). Danach kommen die Tests aus G1 an G2, die Kettentests an G3, die nicht vom Urteil einer KI abhängen, und der Alarm in Monitor.
- **Wer prüft den KI-Code, wenn niemand ihn liest?** Die Tests, die vor dem Code geschrieben wurden, und die Pipeline. Ein Mensch liest nur die wenigen sicherheitskritischen Dateien: Login, Konto, Adresse.
- **Was, wenn die KI einen Test schreibt, der immer grün ist?** Die Abuse-Case-Tests kommen aus G1, ein Mensch hat sie geschrieben oder genehmigt; sie liegen in einem geschützten Ordner, den der KI-Agent nicht ändern kann (CODEOWNERS). Eigene Tests der KI kommen dazu, ersetzen sie aber nicht.
- **Warum 400 Zeilen?** Eine Annahme: eine Grösse, die ein Mensch noch überblickt, wenn er hinsehen muss. Kleine Pull Requests lassen sich ausserdem einzeln zurücknehmen (Rollback).
- **Was, wenn ein Angriff nicht als Test beschrieben ist?** Das ist das Restrisiko. Der Alarm in Monitor macht daraus ein Ticket und einen neuen Test, zurück nach Plan; das Threat Model wird in jeder Runde überprüft.
- **Wo ist der Mensch noch?** An G1 entscheidet er, was getestet wird; an G2 liest er Login- und Kontocode; der Security Champion genehmigt Ausnahmen; im Notfallablauf übernimmt ein Mensch.
- **Warum so früh?** Rule of Ten: Jede Phase, in der ein Fehler unentdeckt bleibt, macht ihn etwa zehnmal teurer (Folie 156). Darum stehen Abuse Case und Test im Ticket, und der Test steht vor dem Code fest.
- **Warum reicht der Grundschutz nicht?** Die Klassiker T1 bis T11 hat jeder Login, und Bibliotheken lösen die meisten. Die Szenarien T12 bis T16 sitzen in unserer eigenen Geschäftslogik: Kein SAST- oder DAST-Werkzeug weiss, dass ein Adresswechsel ein Passwort braucht oder dass zwei Reservierungen je Konto reichen. Darum stehen sie als Abuse Cases in Plan und als Kettentests in Test.
- **Warum liegt der Secret-Scan an G2 und nicht erst im Build?** Ein Schlüssel, der einmal im Git-Verlauf steht, ist verbrannt und muss gewechselt werden (T9). Darum vor dem Merge.
- **Was passiert, wenn ein Gate nicht bestanden wird?** G1: Der Agent bekommt das Ticket nicht. G2: Merge technisch gesperrt. G3: kein Release, der rote Test wird ein Ticket. Eine Ausnahme gibt es nur befristet, begründet und vom Security Champion genehmigt.
- **Was streicht ihr zuerst, wenn die Zeit knapp ist?** Zuerst den DAST-Lauf: Logikfehler wie T13 und T14 findet ZAP ohnehin nicht, die decken unsere eigenen Tests ab. Danach den KI-Reviewer. Nie: die Abuse-Case-Tests aus G1, die Sicherheitstests an G2 und G3 und den Rollback. Die Tests lassen wir nicht weg, weil sie die Massnahmen gegen die acht hohen Bedrohungen nachweisen (T14, T8, T5, T12, T15, T16, T1, T2) und weil nur sie die Szenarien prüfen.
- **Wer ist verantwortlich?** Ein Mensch (Security Champion) für die Tests an G1 und für Ausnahmen, die Pipeline für G2 und G3, eine zweite Person (Reviewer) nur für Login- und Kontocode an G2. Die KI ist für kein Gate verantwortlich. Welche Personen aus der Gruppe Security Champion und Reviewer sind, ist nicht dokumentiert.
- **Wie merkt ihr, dass es wirklich passiert?** Jedes Gate hinterlässt einen Nachweis, den ein Werkzeug schreibt, nicht ein Mensch: genehmigter Test im Ticket, Report der Pipeline, Freigabe der Login- und Kontodateien, Signatur- und Checklisten-Log, Canary-Log. Einmal im Monat verfolgt der Security Champion einen gemergten Pull Request vom Ticket bis zum Gate-Nachweis, und den T12-Alarm lösen wir einmal absichtlich aus.
- **Nach welchem Standard?** OWASP ASVS sagt, welche Anforderungen nachweisbar erfüllt sein müssen. Die OWASP Cheat Sheets zeigen, wie man sie umsetzt, etwa für Authentication, Forgot Password und Password Storage. NIST SSDF beschreibt den Prozess (Folie 150). Mit OWASP SAMM liesse sich messen, wie reif der Prozess ist.
- **Was verlangt der Cyber Resilience Act davon?** SBOM und technische Doku (Build), Security-Updates über den Support-Zeitraum (Operate), Meldung ausgenutzter Schwachstellen innerhalb von 24 und 72 Stunden (Monitor). Folie 12.
- **Warum haben Operate und Monitor kein Gate?** Sie laufen dauernd. Ihr Ergebnis ist ein neues Ticket in Plan.
- **Warum nur drei Gates?** Günter verlangt eine Folie ohne Vollständigkeitsanspruch, lieber wenige Massnahmen, die man begründen kann (Folie 224), und sein Beispiel auf Folie 212 hat drei Gates. Jedes unserer Gates steht dort, wo etwas Neues entsteht: der Auftrag an die KI (G1), die Änderung im Code (G2), die Version, die rausgeht (G3). Mehr Gates in derselben Pipeline hintereinander hätten keine andere Konsequenz, nur mehr Nummern.
- **Warum sind Canary und Rollback kein Gate?** Ein Gate entscheidet vorher, ob die nächste Phase beginnt. Canary und Rollback begrenzen den Schaden, nachdem die Version schon draussen ist; darum stehen sie als Massnahme in Deploy.

## KI-Vermerk

Entwurf mit KI (Claude in Claude Code) aus Günters Folien (Version 4) und unserem Threat Model; Stand 14.12.2026. Was übernommen, verworfen oder korrigiert wurde, steht in der KI-Notiz.
