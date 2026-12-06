---
title: Antworten lesen und exportieren
description: Verfolgen Sie auf der Seite „Antworten“, wie die Antworten zu „Safe crossings“ eintreffen, exportieren Sie sie dann als GeoJSON, Excel oder GeoPackage und öffnen Sie sie in QGIS.
sidebar:
  order: 4
---

Am Ende dieser Seite haben Sie sich die ersten Antworten auf einer Karte angesehen und in QGIS eine Datei geöffnet, die eine Zeile pro Markierung enthält und die Antworten auf die Unterfragen als Attribute.

## Die Seite „Antworten“ öffnen

Klicken Sie in der oberen Navigation des Editors auf den Tab **Antworten**. Er hat fünf Ansichten:

- **Überblick** – Kennzahlen der Umfrage: Antworten, Antworten heute, Abschlussquote, mittlere Dauer (Median) und Kartenobjekte, dazu eine kleine **Antwortkarte** und **Neueste Antworten**. Eine Antwort zählt als abgeschlossen, wenn jede Pflichtfrage beantwortet wurde, die ihr angezeigt wurde. Bis die erste teilnehmende Person fertig ist, fordert die Ansicht Sie auf, den Link zu teilen.
- **Karte** – jede Markierung, Linie und Fläche aller Teilnehmenden auf einer Karte. Klicken Sie auf ein Objekt, um die damit verbundenen Antworten zu sehen.
- **Antworten** – eine Zeile pro teilnehmender Person. Ein kleines graues Fragezeichen in der Spalte **Pflichtfeld** bedeutet, dass die Person einige Pflichtfragen unbeantwortet gelassen hat; zeigen Sie darauf, um zu sehen, welche. **Vollständig** und **Pflichtfragen offen** über der Tabelle filtern danach. Ein Klick auf eine Zeile öffnet die Antwortleiste mit allem, was diese Person geantwortet hat; dort können Sie Tags und Notizen hinzufügen oder eine Antwort ausschließen, die Sie für Spam halten. Eine Antwort, die Sie in den Papierkorb verschieben, lässt sich über **Papierkorb** wiederherstellen.
- **Diagramme** – ein Diagramm pro Auswahl-, Bewertungs- und Zahlenfrage. Ein Klick auf einen Balken filtert die Karte und die Tabelle auf diese Teilnehmenden.
- **Performance** – wie viele Personen jeden Abschnitt begonnen haben und wo sie abgebrochen haben.

<!-- screenshot: the Responses › Map view with a cluster of pins on the street and one popup open -->

Antworten, die vor der Veröffentlichung über den Testlink gesammelt wurden, sind hier nicht enthalten, wenn Sie beim Veröffentlichen **Alle Testantworten löschen** aktiviert haben.

## Die Daten exportieren

1. Klicken Sie in einer beliebigen Ansicht von „Antworten“ auf **Export data** („Daten exportieren“).
2. Wählen Sie ein **Format**:

   | Format | Inhalt | Geeignet für |
   |---|---|---|
   | **GeoJSON + CSV** | Ein ZIP mit einer GeoJSON-Datei pro Kartenfrage und einer CSV-Datei der übrigen Antworten, eine Zeile pro teilnehmender Person | Jedes GIS; Webkarten; Skripte |
   | **Excel** | Eine Arbeitsmappe: `observations` (eine Zeile pro gesetztem Objekt, mit Breiten- und Längengrad), `responses` (eine Zeile pro teilnehmender Person), `sessions` | Lesen in Excel, Google Sheets oder LibreOffice |
   | **GeoPackage** | Eine `.gpkg`-Datei, eine Ebene pro Kartenfrage, alle Attribute bleiben erhalten | QGIS und ArcGIS (empfohlen) |
   | **CSV** | Dieselben Tabellen wie bei Excel, als UTF-8-CSV-Dateien in einem ZIP | R, Python, pandas |
   | **Shapefile** | Ein Shapefile pro Kartenfrage in einem ZIP; Feldnamen werden auf 10 Zeichen gekürzt | Ältere GIS-Werkzeuge |
   | **KML** | Eine Datei, ein Ordner pro Kartenfrage | Google Earth |

3. Lassen Sie **Include excluded responses** („Ausgeschlossene Antworten einbeziehen“) ausgeschaltet, es sei denn, Sie möchten auch Antworten, die Sie in den Papierkorb verschoben oder als nicht genehmigt markiert haben.
4. Schalten Sie **Completed responses only** („Nur abgeschlossene Antworten“) ein, um nur Teilnehmende zu exportieren, die jede ihnen angezeigte Pflichtfrage beantwortet haben; die Zahl stimmt mit **abgeschlossen** im Überblick überein.
5. Klicken Sie auf **Export**. Der Browser lädt die Datei herunter.

Der Dialog merkt sich Ihr zuletzt gewähltes Format. Teilnehmende, die die Umfrage geöffnet, aber nichts beantwortet haben, werden nie exportiert. Alle Einzelheiten zu jedem Format, einschließlich der Spaltennamen, finden Sie unter [Exporte](/de/reference/exports/).

## Das Ergebnis in QGIS öffnen

Für „Safe crossings“ ist das GeoPackage die naheliegende Wahl:

1. Wählen Sie in QGIS **Layer › Layer hinzufügen › Vektorlayer hinzufügen…**, wählen Sie die `.gpkg`-Datei aus und fügen Sie die Ebene hinzu, die nach Ihrer Punktfrage benannt ist. Wenn Sie die Datei aus dem Dateimanager auf die Kartenansicht ziehen, erreichen Sie dasselbe.
2. Öffnen Sie die Attributtabelle. Jede Zeile ist eine Markierung. Vier Spalten kennzeichnen die Antwort (`session`, `session_id`, `language`, `validation_status`); die übrigen Spalten enthalten die Antworten auf die Unterfragen unter den Namen, die Sie ihnen gegeben haben, sodass `What makes this crossing unsafe?` die Spalte mit dem Grund ist.

3. Gestalten Sie die Ebene nach dieser Spalte mit dem Grund (**Kategorisiert** in der Symbolisierung der Ebene), und Sie haben eine Karte unsicherer Übergänge, eingefärbt nach Ursache.

Die Koordinaten sind in WGS 84 (EPSG:4326) angegeben. Wenn Ihr Projekt ein projiziertes Koordinatensystem verwendet, projiziert QGIS automatisch um.

Wenn Sie stattdessen **GeoJSON + CSV** gewählt haben, entpacken Sie das Archiv und fügen Sie die `.geojson`-Datei auf dieselbe Weise hinzu; die `.csv`-Datei enthält die Antworten ohne Kartenbezug mit derselben `session_id`, sodass Sie die beiden Tabellen darüber verknüpfen können.

## Wie es weitergeht

- Geben Sie Teilnehmenden und Interessengruppen mit einer öffentlichen Ergebnisseite einen Live-Einblick: [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/).
- Legen Sie Grenzen, einen Plan oder bestehende Standorte unter die Karte der Teilnehmenden: [Eine Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/).
- Ändern Sie die Umfrage, während sie läuft: [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/).
- Überlegen Sie vor der nächsten Umfrage, was eine Kartenfrage gelingen lässt: [Eine Kartenumfrage entwerfen](/de/learn/designing-a-map-survey/).
