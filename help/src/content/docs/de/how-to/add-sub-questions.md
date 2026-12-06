---
title: Unterfragen hinzufügen
description: Hängen Sie Fragen an jedes Objekt, das eine teilnehmende Person setzt, damit jede Markierung ihre eigenen Antworten in den Export mitnimmt.
sidebar:
  order: 11
---

Am Ende haben Sie ein Pop-up, das sich bei jedem gesetzten Objekt öffnet, und in Ihrem Export eine zusätzliche Spalte je Unterfrage.

## Bevor Sie beginnen

- Sie brauchen im Abschnitt eine Kartenfrage (Punkt, Linie, Polygon oder Sprühbereich). Siehe [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/).
- Bei einer veröffentlichten Umfrage mit Antworten ist das Hinzufügen einer Unterfrage eine strukturelle Änderung und erfolgt in den unveröffentlichten Änderungen.

## Schritte

1. Suchen Sie die Karte der Kartenfrage in der Fragenliste des Abschnitts und klicken Sie darunter auf **Unterfrage hinzufügen**. Die Schaltfläche gibt es nur bei Kartenfragen und bei Fragen vom Typ **Objects on the map** („Objekte auf der Karte“).
2. Wählen Sie einen Typ. Unterfragen können alles sein außer einer weiteren Kartenfrage: **Auswahl**, **Mehrfachauswahl**, **Text**, **Einzeiliger Text**, **Zahl**, **Bewertung**, **Thumbs up / down** („Daumen hoch / runter“), ein Foto und so weiter.
3. Schreiben Sie unter **Name** eine kurze, eindeutige Bezeichnung. Dieser Name wird zur Spaltenüberschrift in der Tabelle und zum Attributnamen in GeoJSON und GeoPackage; `Reason` oder `Severity` liest sich in QGIS deshalb besser als ein ganzer Satz. Brauchen Sie den ganzen Satz für die Teilnehmenden, schreiben Sie ihn in **Zusatztext**.
4. Fügen Sie bei einer Unterfrage vom Typ **Auswahl** die Optionen unter **Auswahl** hinzu. Jede Option hat einen **Code** (eine Zahl, die im Export landet) und einen **Name** (das, was Teilnehmende sehen). Lassen Sie die Codes unverändert, sobald Antworten eingehen.
5. Klicken Sie auf **Erstellen**. Wiederholen Sie das für jede Unterfrage; zwei oder drei je Objekt genügen völlig.

<!-- screenshot: a point question card with two sub-questions nested under it and the Add Sub-question button below -->

6. Prüfen Sie das Ergebnis in der **Live-Vorschau**: Setzen Sie ein Objekt, beantworten Sie das Pop-up und klicken Sie auf **Anwenden**. Ein erneuter Klick auf das Objekt öffnet das Pop-up wieder zum Bearbeiten oder Löschen.

## Warum die Namen wichtig sind

Mapsurvey exportiert jede Kartenfrage als eine Ebene und jede Unterfrage als ein Attribut dieser Ebene:

- Im Archiv **GeoJSON + CSV** enthalten die `properties` jedes Objekts die Antworten auf die Unterfragen, mit dem Namen als Schlüssel.
- In **Excel** und **CSV** hat die Tabelle `observations` eine Zeile je gesetztem Objekt und eine Spalte je unterschiedlichem Unterfragennamen über alle Kartenfragen hinweg. Zwei Kartenfragen, die beide eine Unterfrage namens `Quantity` haben, teilen sich eine Spalte `Quantity`; zwei, die sie `Quantity` und `How many?` nennen, erhalten zwei Spalten. Verwenden Sie Namen bewusst wieder, wenn die Fragen dasselbe bedeuten.
- In **GeoPackage** und **Shapefile** werden die Namen zu Feldnamen. Shapefile kürzt sie auf 10 Zeichen – ein Grund, GeoPackage vorzuziehen.

Eine Unterfrage vom Typ **Auswahl** exportiert Code und Name einheitlich; Freitext exportiert, was eingetippt wurde. Auswahlantworten sind sicherer als Freitext, wenn Sie nach der Antwort zählen oder die Darstellung danach richten möchten.

## Ergebnis

Teilnehmende, die ein Objekt setzen, sehen das Pop-up, antworten und kehren zur Fragenliste zurück. Eine leer gelassene Unterfrage wird als leere Zelle exportiert; sie übernimmt nie den Wert einer anderen Frage. **Antworten › Karte** zeigt die Antworten auf die Unterfragen, wenn Sie auf ein Objekt klicken, und jeder Export enthält sie neben der Geometrie.

## Verwandte Themen

- [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/)
- [Exporte](/de/reference/exports/) – Spaltenreihenfolge und Dateiaufbau für jedes Format.
- [Antworten exportieren](/de/how-to/export-responses/)
