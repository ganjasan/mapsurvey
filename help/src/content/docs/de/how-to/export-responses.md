---
title: Antworten exportieren
description: Laden Sie Antworten als GeoPackage, Excel, CSV, Shapefile, KML oder GeoJSON + CSV herunter und öffnen Sie sie in QGIS oder Excel.
sidebar:
  order: 70
---

Am Ende haben Sie eine Datei mit allen Antworten auf Ihrem Computer – Kartenantworten als GIS-Ebenen, alles andere als Tabellen.

## Bevor Sie beginnen

- Sie haben für die Umfrage die Rolle **Betrachter** oder höher.
- Für die Arbeit im GIS ist QGIS oder ArcGIS installiert; für Tabellen Excel, Google Sheets oder LibreOffice.

## Schritte

1. Öffnen Sie die Seite **Antworten** der Umfrage und klicken Sie auf **Export data** („Daten exportieren“). Derselbe Dialog öffnet sich über das Menü **…** auf der Umfragekarte in Ihrem Dashboard.
   <!-- screenshot: the Export data dialog with the format list -->
2. Wählen Sie unter **Format** ein Format:
   - **GeoPackage** für QGIS oder ArcGIS – eine Datei, eine Ebene je Kartenfrage, alle Attribute bleiben erhalten.
   - **Excel** für eine Tabellenkalkulation – die Blätter `observations` (eine Zeile je gesetztem Objekt, mit `lat`/`lon`), `responses` (eine Zeile je teilnehmender Person) und `sessions`.
   - **GeoJSON + CSV**, wenn ein Skript oder ein älterer Arbeitsablauf es erwartet; **Shapefile**, **KML** oder **CSV** für andere Werkzeuge. Was jedes Format enthält, steht unter [Exporte](/de/reference/exports/).
3. Hat die Umfrage mehr als eine Version veröffentlicht, öffnen Sie **Versionen** und markieren Sie, was exportiert werden soll: **Alle Versionen**, eine oder mehrere – etwa nur die letzten beiden, wenn frühere Versionen andere Fragen gestellt haben. Bei vielen Versionen tippen Sie eine Nummer in das Suchfeld, um eine zu finden. Bei mehreren erhalten die Dateien und Ebenen jeder Version das Präfix `v10_`, `v11_`, …, damit Sie sie auseinanderhalten können.
4. Schalten Sie ein, was Sie brauchen:
   - **Include excluded responses** („Ausgeschlossene Antworten einbeziehen“), um Antworten im Papierkorb, zurückgestellte und nicht freigegebene Antworten hinzuzufügen.
   - **Completed responses only** („Nur abgeschlossene Antworten“), um nur Teilnehmende zu behalten, die jede ihnen gezeigte Pflichtfrage beantwortet haben – dieselbe Zahl wie „abgeschlossen“ im Überblick.
   - **Include attached files** („Angehängte Dateien einbeziehen“; erscheint, wenn die Umfrage Foto-, Audio- oder Dokumentfragen hat), um die hochgeladenen Dateien hinzuzufügen; Excel, GeoPackage und KML kommen dann als ZIP, in dem die Datei neben einem Ordner `files/` liegt.
5. Klicken Sie auf **Export**. Der Download beginnt; die Adresse unter den Schaltern ist der Export selbst – kopieren Sie sie, um denselben Export später zu wiederholen.

## Das Ergebnis öffnen

**In QGIS** – ziehen Sie die `.gpkg`-Datei auf die Karte und wählen Sie die Ebenen aus, die hinzugefügt werden sollen; jede Kartenfrage ist eine Ebene mit den Antworten auf die Unterfragen als Felder. Ein ZIP mit GeoJSON + CSV entpacken Sie und ziehen jede `.geojson`-Datei auf die Karte. Die Koordinaten liegen in WGS 84 (EPSG:4326) vor. Angehängte Dateien werden über ihren Pfad innerhalb des Archivs referenziert.

**In Excel** – öffnen Sie die `.xlsx`-Datei. `observations` ist das Blatt für alles Räumliche: Filtern Sie nach `question`, sortieren Sie nach einer Unterfragen-Spalte oder stellen Sie `lat`/`lon` dar. `responses` hat eine Zeile je teilnehmender Person für alles, was nicht gezeichnet wurde. In einem CSV-ZIP ist jede Tabelle eine UTF-8-Datei, die Excel ohne Importassistenten öffnet.

## Ergebnis

Eine nach der Umfrage benannte Datei mit allen nicht leeren Antworten im gewählten Umfang. Sitzungen, in denen niemand etwas beantwortet hat, werden nie exportiert.

## Verwandte Themen

- [Exporte](/de/reference/exports/) – jede Spalte und jede Datei erklärt
- [Fragetypen](/de/reference/question-types/) – wie jeder Typ gespeichert wird
- [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/) – woher die Versionen kommen
