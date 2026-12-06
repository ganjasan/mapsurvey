---
title: Eine Umfrage einbetten
description: Binden Sie eine veröffentlichte Umfrage mit dem Code-Schnipsel von der Seite „Teilen“ in eine Seite Ihrer eigenen Website ein.
sidebar:
  order: 60
---

Am Ende läuft die Umfrage in einem Kasten auf Ihrer eigenen Website – auf einer Seite der Stadtverwaltung, einer Projektseite, in Tilda, Webflow, Wix, Squarespace oder WordPress –, und die Antworten landen wie gewohnt in Mapsurvey.

## Bevor Sie beginnen

- Die Umfrage ist **Veröffentlicht**. Für eine Umfrage im Entwurfs- oder Teststatus zeigt die Seite „Teilen“ keinen Einbettungscode.
- Sie können die Seite Ihrer Website bearbeiten, auf der die Umfrage erscheinen soll, oder dort HTML einfügen.

## Schritte

1. Öffnen Sie die Umfrage und wählen Sie in ihrer Navigation **Teilen**.
2. Scrollen Sie zu **Embed on your site** („Auf Ihrer Website einbetten“) und klicken Sie auf **Copy embed code** („Einbettungscode kopieren“). Der Schnipsel besteht aus einem `<iframe>`, das auf Ihre Umfrage zeigt, und einem `<script>`-Tag, das `/embed.js` lädt.
   <!-- screenshot: the Embed on your site section with the snippet and copy button -->
3. Fügen Sie den Schnipsel dort in Ihre Seite ein, wo die Umfrage erscheinen soll. In Notion, Ghost oder einem selbst gehosteten WordPress können Sie stattdessen den Link zur Umfrage einfügen; diese Plattformen übernehmen die Umfrage daraus.
4. Verwendet ein Abschnitt das Kartenlayout, setzen Sie die `height` des iframe im Schnipsel auf den gewünschten Wert – eine Karte füllt die Höhe, die der Kasten hat. Formularabschnitte wachsen von selbst mit ihrem Inhalt.
5. Soll die Umfrage nur auf Ihren Websites einbettbar sein, tragen Sie diese unter **Sites allowed to embed** („Websites, die einbetten dürfen“) ein, eine je Zeile – `city.example.org` oder `*.example.org` für jede Subdomain –, und klicken Sie auf **Save allowed sites** („Erlaubte Websites speichern“). Lassen Sie die Liste leer, damit jede Website die Umfrage einbetten kann. Notion und andere Plattformen, die aus einem eingefügten Link einbetten, prüfen diese Liste von ihren eigenen Servern aus; für sie muss sie deshalb leer bleiben.
6. Öffnen Sie Ihre Seite und beantworten Sie einen Abschnitt, um zu prüfen, dass der Kasten die Umfrage zeigt und dass die Antwort unter **Antworten** erscheint.

## Ergebnis

Die Umfrage läuft innerhalb des Rahmens. Formularseiten passen den Rahmen an ihren Inhalt an (das ist die Aufgabe von `embed.js`); Kartenseiten behalten die Höhe, die Sie festgelegt haben. Schließt eine teilnehmende Person die Umfrage ab, sieht sie die Dankeseite innerhalb des Rahmens – ist die Umfrage so eingestellt, dass sie nach der letzten Seite eine Webadresse öffnet, zeigt der Rahmen stattdessen eine Schaltfläche **Fortfahren** dorthin, statt von Ihrer Seite wegzuleiten. Das Badge „Erstellt mit Mapsurvey“ erscheint auch in der Einbettung; es zu entfernen, gehört zu Pro.

Safari und jeder Browser unter iOS blockieren Cookies innerhalb eines Drittanbieter-Rahmens. Mapsurvey löst das selbst – eine eingerahmte Umfrage führt ihre eigene Sitzung mit –, sodass Sie nichts einrichten und Teilnehmende nichts erlauben müssen.

## Verwandte Themen

- [Teilen und Zugriff](/de/reference/sharing-and-access/)
- [Umfrageeinstellungen](/de/reference/survey-settings/) – „Nach der letzten Seite“
- [Tarife und Abrechnung](/de/reference/plans-and-billing/) – das Badge entfernen
