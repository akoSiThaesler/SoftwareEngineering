---
title: "Persona und Szenario"
---

# Persona und Szenario: Fallstudie 7, Lagerraumplanung

## Vorgaben aus dem Fallsteckbrief
Nicht zu ändern (Fallsteckbriefe S. 1: Fachregel und Zahlen sind vorgegeben). Der Steckbrief spricht von «Boxen»; in der Oberfläche heissen die Mieteinheiten «Lagerabteil», weil «Box» im Test als Umzugskarton verstanden wurde. Darum steht in dieser Seite ausserhalb von Zitaten «Abteil».
- Business Case: Ein Self-Storage-Anbieter bietet ein Online-Tool, mit dem man vor der Buchung die passende Grösse des Lagerabteils findet.
- Persona: Julia, 31, im Umzug. Sie braucht eine Zwischenlösung für ihren Hausrat, geschätzt auf 14.0 m³; sie kann zwei Abteile kombinieren.
- Eingabe: Länge, Breite, Höhe je Abteil (1 oder 2 Abteile). Jedes Abteil wird einzeln über die API berechnet.
- Regel: Es passt, wenn das Gesamtvolumen mindestens 14.0 m³ beträgt. Nur das Volumen zählt, nicht die Form. Entscheidung: passt / passt nicht.
- Knappzone: ±0.7 m³ um 14.0 m³.
- Folgehandlung: das Abteil reservieren oder sehen, was fehlt.
- Beispielwerte: 18.0 + 4.5 = 22.5 → passt · 10.0 + 4.0 = 14.0 → passt, knapp · 10.0 + 3.6 = 13.6 → passt nicht, knapp.
- Pflichtfälle im Prototyp: Normalfall, Grenzwert, knapp darunter und darüber, ungültige Eingabe, API-Fehler, Rundung. Der exakte API-Wert entscheidet, nicht die gerundete Anzeige.

## Persona: Julia Brandt, 31
Persona-Typ: zukünftig (to-be), teils fiktiv (Quick Intro p. 4). Mit 2–3 Personen prüfen, die schon eingelagert haben.

> „Ich kenne Umzugskartons, keine Kubikmeter.“

- **Wer:** Pflegefachfrau auf der Intensivstation, Schichtdienst mit Nachtdiensten.
- **Situation:** Trennt sich nach sechs Jahren von Jonas. Er übernimmt die gemeinsame 3-Zimmer-Wohnung in Lörrach, Julia muss bis Samstag, 31.10., raus. Ihre eigene 2-Zimmer-Wohnung in Weil am Rhein ist erst ab 15.12. frei. Dazwischen: 45 Tage auf dem Schlafsofa ihrer Schwester Lena, ein Koffer.
- **Hausrat:** 14.0 m³ laut Umzugsrechner einer Spedition. Davon sind 0.7 m³ noch offen (Waschmaschine 0.5, Teppich und Stehlampe 0.2), weil sie mit Jonas noch klärt, was ihr gehört.
- **Gerät:** Smartphone, meist einhändig im Pausenraum.

**Ziele**
- Vor der Buchung sicher wissen, ob ihr Hausrat in das Abteil oder die zwei Abteile passt.
- Nicht mehr Lagerfläche bezahlen als nötig. Ihr Gehalt trägt jetzt alles allein.
- Am 31.10. in einem Rutsch ausziehen. Transporter und zwei Helfer sind gebucht.
- Wenig Entscheidungen und keine weiteren Diskussionen.

**Frustrationen**
- Kubikmeter ohne Bezug: „Ist 14 viel?“
- Ein „passt“, das verschweigt, dass es auf Kante genäht ist.
- Pflichtregistrierung, bevor sie ein Ergebnis sieht (Kano: Negativmerkmal, UX L02 slides p. 6).
- Formulare, die nach einer Unterbrechung alles vergessen haben.
- Hotline nur 9 bis 17 Uhr. Da schläft sie nach dem Nachtdienst.

**Verhalten**
- Bei der Arbeit penibel (Checklisten, Übergaben), privat gerade im Ausnahmezustand.
- Entscheidet Größeres nicht allein: fragt Lena und ihre Freundin Mira, die den Transporter fährt.
- Teilt alles als Screenshot im Messenger.
- Recherchiert nachts in der Pause, bucht am nächsten Morgen.

**Profil** (1 = niedrig, 5 = hoch; Darstellung wie der Persona-Vergleich, Quick Intro p. 6)

| Merkmal | Wert | Warum |
|---|---|---|
| Zeitdruck | 5 | Auszug am 31.10. steht fest, Transporter und Helfer gebucht |
| Budgetdruck | 4 | Kaution, Umzug und Abteil zahlt sie ab jetzt allein |
| Raumvorstellung (m³) | 1 | Denkt in Umzugskartons, nicht in Kubikmetern |
| Technikaffinität | 3 | Alltags-Apps ja, neue Konten und lange Formulare nein |
| Emotionale Belastung | 4 | Trennung nach sechs Jahren, Besitz teils noch offen |
| Unterbrechungen | 5 | Nutzung in Pausen im Nachtdienst, Alarme gehen vor |

**Hausrat, 14.0 m³** (Annahme der Persona; ergibt die 14.0 des Steckbriefs): 45 Umzugskartons 3.6 · Kleiderschrank zerlegt 2.0 · Bett 160 mit Matratze 1.6 · Kleinkram 1.4 · zwei Bücherregale 1.2 · Omas Ohrensessel 1.0 · Schreibtisch mit Stuhl 1.0 · Rennrad 0.8 · Kommode 0.7 · Waschmaschine 0.5 (offen) · Teppich und Stehlampe 0.2 (offen).

## Was das für die drei Stufen bedeutet (Fallsteckbriefe S. 1)
- **Mehrteilige Eingabe:** zwei Abteilkarten, Abteil 2 optional, jede mit eigenem Teilvolumen und darunter die Summe. Julia sieht, welches Abteil zu klein ist, und ändert nur diese.
- **Knappzone:** „knapp“ als eigener Hinweis neben passt und passt nicht, mit Puffer oder Fehlmenge in m³ und in Umzugskartons. Die offene Menge (0.7 m³) ist genau so groß wie die Knappzone: für Julia geht es bei „knapp“ darum, ob die Waschmaschine mitkommt. Die Regel prüft nur das Volumen, deshalb verdient ein Puffer von 0.0 m³ bei sperrigen Stücken einen Hinweis.
- **Folgehandlung:** passt → reservieren ohne Pflichtkonto und Ergebnis teilen; passt nicht → Abteil ändern, die Fehlmenge bleibt sichtbar.

## Nutzungskontext (UX L02 slides p. 17–24)

| Bereich | Beschreibung |
|---|---|
| **Nutzerin: Wissen** | Erster Umzug mit Einlagerung, nie Self-Storage genutzt; kennt Umzugskartons, keine Kubikmeter |
| **Nutzerin: Demografie** | 31, keine Einschränkungen; nach dem Nachtdienst müde, kleine Schrift strengt an |
| **Nutzerin: Haltung** | Hoch motiviert, aber erschöpft; misstraut Verkaufstools, die zum größeren Abteil drängen |
| **Nutzerin: Arbeit** | Schichtdienst; Nutzung in Pausen von etwa 15 Minuten, oft nachts |
| **Aufgabe: Ziel** | Ein oder zwei Abteile finden, in die 14.0 m³ passen, und reservieren |
| **Aufgabe: Ein-/Ausgabe** | Länge, Breite, Höhe je Abteil → passt/passt nicht, Summe, Puffer oder Fehlmenge |
| **Aufgabe: Häufigkeit, Dauer** | Einmalig, etwa 5 Minuten; muss ohne Einarbeitung funktionieren |
| **Aufgabe: Wahlfreiheit** | Könnte anrufen oder vorbeifahren, tut es nur, wenn das Tool scheitert |
| **Aufgabe: Abhängigkeiten** | Auszugstermin 31.10., Transporter, Helfer, Absprache mit Jonas |
| **Umfeld: physisch** | Pausenraum der Station, nachts, gedimmtes Licht; im Untergeschoss schwaches Mobilnetz |
| **Umfeld: sozial** | Lena und Mira entscheiden mit, abgestimmt wird im Messenger |
| **Umfeld: Gerät** | Smartphone, einhändig, Hochformat |
| **Umfeld: Unterbrechungen** | Jederzeit: Monitoralarm, Kollegin, Patientenruf |

## Szenario (Quick Intro p. 10–11)
**Ist-Szenario. So 11.10., 22:40 Uhr, Küchentisch.** Jonas sitzt im Nebenzimmer. Die Spedition hat Julia 14 m³ ausgerechnet. Auf der Website des Lagers heißen die Boxen „M, ideal für eine 1-Zimmer-Wohnung“. Welche Kombination für sie reicht, steht nirgends. Die Hotline ist nur tagsüber erreichbar, und da schläft sie. Im Zweifel bucht sie die größere Box und zahlt sechs Wochen lang für Luft. Oder sie bucht die kleinere und steht am 31.10. mit dem Sessel auf dem Parkplatz.

**Soll-Szenario. Di 13.10., 3:10 Uhr, Pause im Nachtdienst.** Julia hat 15 Minuten. Sie öffnet auf dem Handy den Abteil-Check des Anbieters. Ohne Konto trägt sie zwei Abteile aus der Übersicht ein: Abteil 1 mit 2.0 × 2.0 × 2.5 m und Abteil 2 mit 1.8 × 1.0 × 2.0 m. Die App zeigt beide Teilvolumen und die Summe, 13.6 m³. Darunter: „Passt nicht, knapp. Es fehlen 0.4 m³, etwa 5 Umzugskartons.“

Ein Monitoralarm. Julia lässt das Handy liegen. Als sie zwanzig Minuten später zurückkommt, sind ihre Eingaben noch da. Sie ändert nur Abteil 2 auf 2.0 × 1.0 × 2.0 m. Jetzt: „Passt, knapp. 14.0 m³, kein Puffer.“ Darunter steht, dass sperrige Stücke wie Sessel oder Fahrrad oft mehr Platz brauchen, als ihr Volumen zeigt.

Sie schickt das Ergebnis an Lena und Mira. Mira antwortet am Morgen: „Die Waschmaschine bleibt doch bei Jonas, oder?“ Julia klärt es mit Jonas: ja. Damit hat sie einen halben Kubikmeter Luft. Nach dem Frühstück reserviert sie die Kombination ab Samstag, 31.10. Die Bestätigung mit Zugangscode und Enddatum landet in ihrem Kalender.

## User Journey

| Phase | Tut | Denkt | Kontaktpunkt | Gefühl | Chance |
|---|---|---|---|---|---|
| Auslöser (Anfang Okt.) | Trennt sich, vereinbart Auszug zum 31.10., findet Wohnung ab 15.12. | „Und wohin sechs Wochen mit meinen Möbeln?“ | Gespräch, Wohnungsportal | −2 | außerhalb des Produkts |
| Schätzen (abends) | Umzugsrechner einer Spedition: 14.0 m³ | „Ist 14 viel? Und die Waschmaschine?“ | Website der Spedition | −1 | Volumen in Umzugskartons übersetzen |
| Suchen (abends) | Sucht „Lagerbox Lörrach“, vergleicht drei Anbieter | „Box M für eine 1-Zimmer-Wohnung. Und ich?“ | Suchmaschine, Anbieter-Website | 0 | Abteil-Check direkt neben der Abteilübersicht, ohne Konto |
| Kombinieren (Nachtdienst) | Abteil 1 + 2: 13.6 m³, passt nicht, knapp | „Fast. Aber fast reicht nicht.“ | Abteil-Check auf dem Handy | −1 | Teilvolumen und Fehlmenge zeigen |
| Unterbrochen (Nachtdienst) | Alarm; 20 Minuten später sind die Eingaben noch da | „Gut, nichts verloren.“ | Abteil-Check | 0 | Eingaben behalten, Funkloch verständlich abfangen |
| Knapp verstehen (Nachtdienst) | Ändert Abteil 2: 14.0 m³, passt, knapp, 0.0 Puffer | „Passt, aber auf Kante. Gut, dass ich das weiß.“ | Ergebnisanzeige | 0 | „knapp“ erklären statt verschweigen |
| Abstimmen (morgens) | Teilt das Ergebnis; Waschmaschine bleibt bei Jonas | „Ich muss das nicht allein entscheiden.“ | Messenger | +1 | Teilbarer Link mit Maßen und Ergebnis |
| Reservieren (morgens) | Reserviert ab Samstag, 31.10. | „Eine Sache weniger.“ | Reservierung, Bestätigung | +2 | Reservieren ohne Pflichtkonto, Bestätigung mit Enddatum |

## Anforderungen
Fünf Anforderungen, drei funktionale (FR) und zwei nicht-funktionale. Jede geht auf eine Phase der Journey zurück; Folie 3 des Vortrags zeigt dieselbe Nummerierung.

| Nr. | Anforderung | Herkunft in der Journey |
|---|---|---|
| FR 1 | Teilvolumen je Abteil über die API, dazu die Summe | aus: Kombinieren |
| FR 2 | «knapp» erklären und die Fehlmenge in Kartons zeigen | aus: Knapp verstehen |
| FR 3 | reservieren ohne Pflichtkonto; Kontakt erst dann | aus: Reservieren |
| NFR 1 | entschieden wird mit dem exakten API-Wert, nie mit dem gerundeten | aus: Kombinieren |
| NFR 2 | Eingaben überstehen Unterbrechung und API-Fehler | aus: Unterbrochen |

## User Stories
**US-1 Abteile zusammenstellen.** Als Julia möchte ich die Maße von einem oder zwei Abteilen eingeben und jedes Teilvolumen sowie die Summe sehen, damit ich verstehe, wie das Ergebnis zustande kommt.
- Abteil 1 3.0 × 2.5 × 2.4 und Abteil 2 1.5 × 1.5 × 2.0 → 18.0 und 4.5 m³, Summe 22.5 m³: passt, Puffer 8.5 m³ (Steckbrief).
- Abteil 2 ist optional; mit nur einem Abteil wird nur dieses berechnet.
- Jedes Abteil wird einzeln über die API berechnet, die App bildet die Summe.

**US-2 Knapp ehrlich zeigen.** Als Julia möchte ich erfahren, wenn mein Ergebnis auf der Kippe steht, damit ich nicht blind auf Kante buche.
- 10.0 + 4.0 = 14.0 m³: passt, knapp, Puffer 0.0 m³ (Steckbrief).
- 10.0 + 4.4 = 14.4 m³ (Abteil 2 mit 2.0 × 1.1 × 2.0): passt, knapp, Puffer 0.4 m³ (eigener Testwert).
- 10.0 + 3.6 = 13.6 m³: passt nicht, knapp (Steckbrief).
- Knapp heißt: exakter Wert von 13.3 bis 14.7 m³. „knapp“ ergänzt nur einen Hinweis; die Entscheidung bleibt bei der Fachregel (mindestens 14.0 m³).

**US-3 Sehen, was fehlt.** Als Julia möchte ich bei „passt nicht“ sehen, wie viel fehlt, in einer Einheit, die ich mir vorstellen kann, damit ich entscheide, ob ich ein größeres Abteil nehme oder weniger einlagere.
- 13.6 m³ → „Es fehlen 0.4 m³, etwa 5 Umzugskartons.“
- Umrechnung 1 Umzugskarton ≈ 0.08 m³, in der Oberfläche als „etwa“ gekennzeichnet.
- Vom Ergebnis aus lässt sich ein Abteil ändern, ohne das andere neu einzugeben.

**US-4 Teilen und reservieren.** Als Julia möchte ich das Ergebnis mit Lena und Mira teilen und die passende Kombination ohne Pflichtkonto reservieren, damit ich nicht allein entscheiden muss und der 31.10. sicher ist.
- Bei „passt“ ist „Reservieren“ die Hauptaktion, bei „passt nicht“ ist es „Abteil ändern“.
- Der geteilte Link öffnet dieselben Maße und dasselbe Ergebnis.
- Für das Ergebnis braucht es kein Konto; Kontaktdaten erst bei der Reservierung.

**US-5 Unterbrechungen und Fehler überstehen.** Als Julia möchte ich, dass meine Eingaben eine Unterbrechung oder ein Funkloch überstehen, damit ich im Nachtdienst nicht von vorn anfangen muss.
- Ungültige Eingabe (leer, 0, negativ, Text): Hinweis direkt am Feld, keine API-Anfrage. Obergrenzen laut API-Dokumentation aus dem DevOps-Teil.
- API-Fehler oder Zeitüberschreitung: „Keine Verbindung. Deine Eingaben sind gespeichert.“ und „Erneut versuchen“; die Eingaben bleiben stehen.
- Nach dem Neuladen der Seite sind die Eingaben noch da.

**US-6 Keine Rundungsfalle.** Als Julia möchte ich, dass die angezeigte Zahl zur Entscheidung passt, damit ich einem „14.0 m³, passt nicht“ nie begegne.
- Entscheidend ist der exakte API-Wert, nicht der gerundete (Steckbrief).
- 10.0 + 1.99 × 1.0 × 2.0 (3.98) = 13.98 m³: passt nicht, knapp. Angezeigt wird „13.98 m³“, nicht „14.0 m³“; es fehlen 0.02 m³ (eigener Testwert).
- In der Knappzone zeigt die App zwei Nachkommastellen, sonst eine.

## Annahmen
- **Wohnungswechsel als Auslöser:** Der Steckbrief nennt eine Zwischenlösung beim Umzug; die Lücke zwischen zwei Mietverhältnissen ist der naheliegende Fall.
- **Trennung:** Sie erklärt, warum die Schätzung wackelt (0.7 m³ offen) und warum Julia ruhige, klare Formulierungen und den Rückhalt ihrer Freunde braucht.
- **Schichtdienst:** Er begründet Handy-Nutzung, Unterbrechungen und ein schwaches Netz, also die Pflichtfälle API-Fehler und «Eingaben behalten».
- **Umzugskarton ≈ 0.08 m³** (60 × 40 × 34 cm ≈ 0.082 m³): eine Übersetzungshilfe, keine Grundlage der Berechnung.
- **Validierung:** Die Persona stützt sich auf den Fallsteckbrief und die Annahmen dieses Abschnitts; die Kurzinterviews im Usability-Test (Mitstudierende) prüfen sie nur am Rand.

> **Fragen an die Dozierenden**  
> - Zählen die Grenzen der Knappzone selbst (13.3 und 14.7 m³) als «knapp»?
> - Welche Höchstwerte für Länge, Breite und Höhe setzt die API-Dokumentation?
> - Tippt Julia die Masse frei ein, oder wählt sie Abteile aus dem Katalog des Anbieters? Der Steckbrief nennt Länge, Breite und Höhe als Eingaben.
