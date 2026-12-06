---
title: Teilen und Zugriff
description: Was die Seite „Teilen“ bietet, wer eine Umfrage in welchem Status öffnen kann und was die Organisations- und Umfragerollen erlauben.
sidebar:
  order: 40
---

## Die Seite „Teilen“

**Teilen** in der Navigation der Umfrage öffnet die Seite „Teilen“. Solange die Umfrage nicht veröffentlicht ist, zeigt sie nur einen Hinweis (der öffentliche Link liefert bei einem Entwurf einen 404-Fehler; eine Umfrage im Test funktioniert nur über ihren Testlink) und – für den Eigentümer – die Schaltfläche **Veröffentlichen — für Antworten öffnen**.

Nach der Veröffentlichung enthält die Seite:

| Bereich | Inhalt |
|---|---|
| **Umfrage-Link** | Der direkte Link, `https://mapsurvey.org/surveys/<id>/`, mit **Link kopieren** und **QR-Code** |
| **Ergebnisseite** | Der öffentliche Ergebnis-Link, sobald diese Seite veröffentlicht ist, oder die Schaltfläche **Ergebnisseite prüfen & veröffentlichen**. Siehe [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/) |
| **Embed on your site** („Auf Ihrer Website einbetten“) | Der iframe-Code, **Copy embed code** („Einbettungscode kopieren“) und die Liste **Sites allowed to embed** („Websites, die einbetten dürfen“). Siehe [Eine Umfrage einbetten](/de/how-to/embed-a-survey/) |
| **Nachvollziehen, woher die Antworten kommen** | Erzeugt je Kanal einen Tracking-Link aus **Quelle**, **Medium** und **Kampagne**. Antworten, die darüber eingehen, werden markiert und unter **Antworten › Zugriffsquellen** verglichen |
| **Ihre Tracking-Links** | Die bisher erzeugten Links, jeweils mit Kopieren, QR-Code und Löschen |

Die Navigation der Umfrage hat außerdem ein Menü **Teilen** mit **Link teilen & Tracking …**, **Ergebnis-Link kopieren** und – während des Tests – dem Testlink.

## Wer eine Umfrage öffnen kann

| Status | Alle mit dem Link | Mit dem Testlink | Mitwirkende |
|---|---|---|---|
| Entwurf | Nein – „Umfrage nicht verfügbar“ | Nein | Nur Vorschau |
| Test | Nur, wenn kein Passwort gesetzt ist; mit Passwort wird das Passwort abgefragt | Ja, ohne das Passwort | Ja |
| Veröffentlicht | Ja; das Passwort wird abgefragt, falls eines gesetzt ist | – | Ja |
| Geschlossen, Archiviert | Nein – „Umfrage geschlossen“ | Nein | Können weiterhin Antworten lesen und exportieren |

Teilnehmende brauchen kein Konto. Die **Sichtbarkeit** (Privat, Öffentlich, Demo) entscheidet nur, ob die Umfrage auf der Startseite aufgeführt wird; sie sperrt nie einen Link. Eine veröffentlichte Umfrage, die zur Inhaltsprüfung zurückgehalten wird, zeigt bis zu ihrer Freigabe dieselbe „Nicht verfügbar“-Seite wie ein unbekannter Link.

## Organisationsrollen

Jede Umfrage gehört zu einer Organisation (Ihrem Arbeitsbereich). Mitglieder werden unter **Mitglieder** im Organisationsmenü verwaltet; Eigentümer und Administratoren können über **Mitglied einladen** per E-Mail einladen.

| Rolle | Darf |
|---|---|
| **Eigentümer** | Alles, einschließlich **Tarif & Abrechnung**, des Upgrades auf Pro sowie des Änderns oder Entfernens anderer Eigentümer |
| **Administrator** | Mitglieder verwalten (keine Eigentümer), Organisationseinstellungen ändern und jede Umfrage wie ein Umfrage-Eigentümer bearbeiten |
| **Bearbeiter** | Eigene Umfragen erstellen und an den Umfragen arbeiten, zu denen sie als Mitwirkende hinzugefügt wurden; kein automatischer Zugriff auf die Umfragen anderer Mitglieder |
| **Betrachter** | Jede Umfrage der Organisation und ihre Antworten lesen und exportieren |

## Umfragerollen (Mitwirkende)

**Mitwirkende** in den **Einstellungen** der Umfrage fügt ein Mitglied der Organisation mit einer Rolle zu einer einzelnen Umfrage hinzu. Es gilt die höhere der beiden Rollen – Organisationsrolle oder Rolle als Mitwirkende.

| Rolle | Darf |
|---|---|
| **owner** (Eigentümer) | Alles an der Umfrage: veröffentlichen, schließen, unveröffentlichte Änderungen veröffentlichen oder verwerfen, Einstellungen ändern, löschen |
| **editor** (Bearbeiter) | Die Umfrage bearbeiten und unveröffentlichte Änderungen beginnen, Teilen und Einbettung konfigurieren, Antworten lesen und exportieren. Kann nicht veröffentlichen |
| **viewer** (Betrachter) | Antworten lesen, Karte und Tabelle der Antworten nutzen, exportieren. Kann nicht bearbeiten |

Mitwirkende, die zu einer veröffentlichten Umfrage hinzugefügt werden, gelten auch für deren unveröffentlichte Änderungen und deren archivierte Versionen.

## Verwandte Themen

- [Umfrageeinstellungen](/de/reference/survey-settings/)
- [Eine Umfrage einbetten](/de/how-to/embed-a-survey/)
- [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/)
- [Exporte](/de/reference/exports/)
