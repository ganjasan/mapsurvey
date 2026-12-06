---
title: Umfrageeinstellungen
description: Jede Einstellung auf Umfrageebene – Name, Sprachen, Sichtbarkeit, was nach der letzten Seite passiert, Kartenvorgaben, Stil, Passwort und Testzugang – sowie der Statusverlauf der Umfrage.
sidebar:
  order: 30
---

Die Umfrageeinstellungen finden Sie unter **Einstellungen** in der Navigation der Umfrage. Die meisten werden gespeichert, wenn Sie auf **Einstellungen speichern** klicken; die Kartenposition und die Dankeseite werden automatisch gespeichert.

## Allgemein

| Einstellung | Was sie bewirkt |
|---|---|
| **Name der Umfrage** | Der Titel, den Teilnehmende sehen. Jede Sprache; er muss mindestens einen Buchstaben oder eine Ziffer enthalten |
| **Nach der letzten Seite** | **Dankeseite anzeigen** (Standard) oder **Webadresse öffnen**. Die Adresse muss ein vollständiger `http://`- oder `https://`-Link sein; alles andere wird abgelehnt. In einer eingebetteten Umfrage bleibt die teilnehmende Person stattdessen auf der Dankeseite und erhält die Schaltfläche **Fortfahren**, die zu dieser Adresse führt |
| **Verfügbare Sprachen** | Die Sprachen, in denen die Umfrage angeboten wird. Eine Umfrage mit mehr als einer Sprache zeigt vor dem ersten Abschnitt eine Sprachauswahl – siehe [Eine Umfrage übersetzen](/de/how-to/translate-a-survey/) |
| **Sichtbarkeit** | **Privat** (Standard): nur über den Link erreichbar. **Öffentlich**: nach der Veröffentlichung zusätzlich auf der Startseite von mapsurvey.org aufgeführt. **Demo**: wie Öffentlich aufgeführt und in der Liste zuerst gezeigt; gedacht für die Demonstrationsumfragen, die Mapsurvey selbst betreibt. Die Sichtbarkeit schränkt nie ein, wer den Link öffnen kann – das tun Status und Passwort |
| **Titelbild** | Ein Bild, das auf der Umfragekarte und in der Liste gezeigt wird |
| **Hintergrundkarten** und **Standard-Hintergrundkarte** | Zwischen welchen der Karten **Straßen**, **Satellit** und **Topografie** Teilnehmende wechseln können und welche zuerst geöffnet wird |

## Stil

| Einstellung | Was sie bewirkt |
|---|---|
| **Bewertungsfragen** | Das Standardaussehen von Bewertungsfragen: **Kompakte Skala**, **Beschriftete Liste** oder **Sterne**. Eine Frage kann es mit ihrem eigenen **Darstellen als** überschreiben |
| **Eigene Akzentfarbe** und **Akzentfarbe** | Färbt die Schaltflächen der Umfrage und die Tönung der Formularseite. Aus = Plattformstandard |
| **Show the "Made with Mapsurvey" badge** („Made with Mapsurvey“-Badge anzeigen) | Das Badge auf der Umfrage, der Dankeseite und den öffentlichen Ergebnissen. Der Schalter funktioniert nur in einer Pro-Organisation; in Free wird er gezeigt, ist aber deaktiviert – siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/) |

## Standard-Kartenposition

Verschieben und zoomen Sie die Karte so, dass die Nadel markiert, wo Teilnehmende beginnen; Mittelpunkt und Zoomstufe werden automatisch gespeichert. Abschnitte können die Position einzeln überschreiben. **Automatisch auf den Standort der teilnehmenden Person zentrieren** öffnet die Karte beim ersten Betreten am Browserstandort der teilnehmenden Person (sie wird um Erlaubnis gefragt).

## Dankeseite

Der letzte Bildschirm, den Teilnehmende sehen. **Nachricht** wird in einem Texteditor geschrieben, je Sprache, und ersetzt den Standardtext „Vielen Dank! Ihre Antworten wurden gespeichert.“ Der Schalter **Schaltfläche „Ergebnisse ansehen“ zeigen** verlinkt auf die öffentliche Ergebnisseite, sobald diese veröffentlicht ist. Jede Dankeseite endet mit einer Teilen-Aktion und – in Free – dem Link „Made with Mapsurvey“.

## Mitwirkende

Mitglieder Ihrer Organisation, die an dieser Umfrage arbeiten können, jeweils mit der Rolle **owner** (Eigentümer), **editor** (Bearbeiter) oder **viewer** (Betrachter). Siehe [Teilen und Zugriff](/de/reference/sharing-and-access/).

## Passwort und Testzugang

| Einstellung | Was sie bewirkt |
|---|---|
| **Passwort** | Mindestens 4 Zeichen. Eine veröffentlichte Umfrage mit Passwort fragt alle Teilnehmenden vor dem ersten Abschnitt danach. **Passwort entfernen** schaltet es ab |
| **Testlink** | Wird gezeigt, solange die Umfrage im Status **Test** ist. Der Link enthält ein Token, das die Umfrage ohne Passwort öffnet; **Token neu erzeugen** macht bereits verschickte Links ungültig |

## Einbettung

**Sites allowed to embed** („Websites, die einbetten dürfen“) befindet sich auf der Seite **Teilen**, nicht in den Einstellungen – siehe [Eine Umfrage einbetten](/de/how-to/embed-a-survey/).

## Statusverlauf

Der Status der Umfrage wird neben ihrem Namen angezeigt und über die Veröffentlichungs-Bedienelemente auf der Seite **Umfrage** geändert.

| Status | Wer den Link öffnen kann | Typische Verwendung |
|---|---|---|
| **Entwurf** | Nur Sie, in der **Vorschau**. Alle anderen erhalten die Seite „Umfrage nicht verfügbar“ | Aufbauen |
| **Test** | Alle mit dem **Testlink**; ohne ihn alle, wenn kein Passwort gesetzt ist, andernfalls ist das Passwort erforderlich | Selbst und mit Kolleginnen und Kollegen ausprobieren. Testantworten können beim Veröffentlichen gelöscht werden |
| **Veröffentlicht** | Alle mit dem Link (zuerst das Passwort, falls gesetzt). Zusätzlich auf der Startseite aufgeführt, wenn die **Sichtbarkeit** Öffentlich ist | Antworten sammeln |
| **Geschlossen** | Niemand – Besuchende sehen „Diese Umfrage nimmt keine Antworten mehr an“ | Erhebung beendet; Antworten und Exporte bleiben verfügbar |
| **Archiviert** | Niemand | Abgelegt; kann nicht wieder geöffnet werden |

Übergänge: Entwurf → **In den Test verschieben** oder **Veröffentlichen — für Antworten öffnen**; Test → **Zurück zum Entwurf** oder Veröffentlichen; Veröffentlicht → **Umfrage schließen** oder **Zurück zum Entwurf**, solange noch nichts gesammelt wurde; Geschlossen → **Umfrage wieder öffnen**, **Archivieren** oder Zurück zum Entwurf, solange noch nichts gesammelt wurde.

Sobald eine Umfrage veröffentlicht ist, werden Formulierungen, Hilfetexte, Übersetzungen, hinzugefügte Optionen sowie Karten- und Darstellungseinstellungen direkt an Ort und Stelle geändert. Das Hinzufügen, Entfernen oder Umsortieren von Fragen und Abschnitten oder das Ändern eines Fragetyps geschieht unter **Unpublished changes** („Unveröffentlichte Änderungen“) und wird wirksam, wenn der Eigentümer auf **Publish changes** („Änderungen veröffentlichen“) klickt – siehe [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/).

## Öffentliche Ergebnisseite

Eine eigene Seite im Tab **Öffentliche Ergebnisse**, mit eigener Sichtbarkeit (**Öffentlich** oder **Nicht gelistet**), eigenem Veröffentlichungsschalter und eigenen Einstellungen. Siehe [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/).

## Verwandte Themen

- [Teilen und Zugriff](/de/reference/sharing-and-access/)
- [Eine Umfrage übersetzen](/de/how-to/translate-a-survey/)
- [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/)
