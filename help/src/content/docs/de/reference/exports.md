---
title: Exporte
description: Jedes Format, das der Dialog „Export data“ erzeugt, die Tabellen und Ebenen darin und die drei Schalter, die den Umfang des Exports ändern.
sidebar:
  order: 20
---

**Export data** („Daten exportieren“) öffnet ein und denselben Dialog – von der Seite „Antworten“ und aus dem Menü **…** einer Umfragekarte. Sie wählen ein Format, einen Versionsumfang und bis zu drei Schalter; der Export wird dann über einen Link heruntergeladen, sodass sich derselbe Export später wiederholen lässt, indem Sie dieselbe Adresse öffnen. Das zuletzt gewählte Format merkt sich Ihr Browser.

Der Datenexport ist nicht die Sicherung der Umfrage. **Backup (survey file)** („Sicherung (Umfragedatei)“) auf der Umfragekarte erzeugt die Umfragedefinition für den Import in ein anderes Mapsurvey; sie enthält keine Antworten.

Das Vorgehen beschreibt [Antworten exportieren](/de/how-to/export-responses/). Für den Export ist mindestens die Rolle **viewer** (Betrachter) für die Umfrage nötig.

## Formate

| Format | Datei | Inhalt | Gedacht für |
|---|---|---|---|
| **Excel** | `.xlsx` | Blätter `observations`, `responses`, `sessions` sowie ein Blatt `objects_<code>` je Frage vom Typ **Objects on the map** („Objekte auf der Karte“) mit Unterfragen. Kopfzeile fett und fixiert; Datums- und Zeitangaben sind Excel-Datumswerte in UTC; Zahlen und `lat`/`lon` sind numerisch | Excel, Google Sheets, LibreOffice |
| **GeoPackage** (empfohlen für GIS) | `.gpkg` | Eine Ebene je Kartenfrage, nach der Frage benannt, mit allen Attributen, sowie eine Ebene je Ergebnisdatei einer **Objects on the map**-Frage | QGIS, ArcGIS |
| **Shapefile** | `.zip` | Je Kartenfrage: `.shp`, `.shx`, `.dbf`, `.prj` (WGS 84) und `.cpg` (UTF-8). Feldnamen mit mehr als 10 Zeichen werden gekürzt – bevorzugen Sie GeoPackage | Ältere GIS |
| **GeoJSON + CSV** | `.zip` | Eine `<question>.geojson` je Kartenfrage, eine `<survey>.csv` mit den übrigen Antworten (eine Zeile pro teilnehmender Person), `objects_<code>.csv` und `layers/<layer>.results.geojson` für Objektfragen sowie jede angehängte Datei unter `files/`. Dies ist der ursprüngliche Export; sein Aufbau ändert sich nicht | Skripte und ältere Arbeitsabläufe |
| **KML** | `.kml` | Ein Ordner je Kartenfrage; Antworten auf Unterfragen als Feature-Daten. Ungültige Polygone werden nur für KML repariert | Google Earth |
| **CSV** | `.zip` | Dieselben Tabellen wie in Excel – `observations.csv`, `responses.csv`, `sessions.csv`, `objects_<code>.csv` – als UTF-8 mit BOM, kommagetrennt, mit `.` als Dezimaltrennzeichen und Datums- und Zeitangaben nach ISO 8601 | Jede Tabellenkalkulation, jedes Skript |

GeoPackage, Shapefile und KML erscheinen nur, wenn auf dem Server das GDAL-Werkzeug `ogr2ogr` vorhanden ist (auf mapsurvey.org ist es das; auf einem selbst betriebenen Server möglicherweise nicht).

Alle Geometrien liegen in WGS 84 (EPSG:4326) vor. Jedes Format wird aus denselben gesammelten Daten geschrieben, sodass die Tabellen dem GeoJSON nie widersprechen.

## Tabellen

### observations – eine Zeile pro gesetzter Markierung

Spalten, in dieser Reihenfolge:

| Spalte | Bedeutung |
|---|---|
| `session_id` | Die Sitzung der teilnehmenden Person |
| `session_start_utc` | Wann sie begonnen hat |
| `session_language` | Die Sprache, in der sie geantwortet hat |
| `validation_status` | `approved`, `not_approved`, `on_hold` oder leer |
| `version` | Die Umfrageversion, zu der die Antwort gehört |
| `section`, `question`, `question_code` | Wo die Markierung gezeichnet wurde |
| `geometry_type` | `Point`, `LineString`, `Polygon` oder `MultiPoint` (Sprühfläche) |
| `lat`, `lon` | Der Punkt oder der Schwerpunkt einer Linie, einer Fläche oder einer Sprühwolke |
| `wkt` | Die vollständige Geometrie als Well-known Text |
| eine Spalte je **Name** einer Unterfrage | Unterfragen mit demselben Namen an verschiedenen Kartenfragen teilen sich eine Spalte; `question` unterscheidet sie. Eine Rangfolge-Unterfrage ergibt eine Spalte je Element; eine freie Eingabe unter **Other…** („Sonstiges …“) fügt eine Spalte hinzu |
| `mark_key`, `votes_up`, `votes_down`, `comments` | Nur, wenn die Umfrage eine gemeinsame Karte hat: was andere Teilnehmende zu dieser Markierung gesagt haben |
| `dot_count`, `area_m2` | Nur, wenn die Umfrage eine Sprühflächen-Frage hat |

Eine leere Unterfrage bleibt leer; sie übernimmt nie den Wert einer anderen Markierung.

### responses – eine Zeile pro teilnehmender Person

Jede Antwort, die nicht zur Karte gehört, eine Spalte je Frage (eine Rangfolge-Frage ergibt eine Spalte je Element, eine Dateifrage listet Pfade im Archiv auf), danach `session`, `session_id`, `session_start_utc`, `language` und `validation_status`. Das ist derselbe Aufbau wie die CSV im Archiv GeoJSON + CSV, nur dass die Startspalte nach dem benannt ist, was sie enthält.

### sessions – eine Zeile pro teilnehmender Person

`session_id`, `session_start_utc`, `session_end_utc`, `language`, `validation_status`, `opened_by_kind` (`external`, `owner`, `collaborator` oder `preview`), `version`, `tags`, `notes`.

### objects_<code> – eine Zeile pro teilnehmender Person und Objekt

Für jede **Objects on the map**-Frage mit Unterfragen: `session_id`, `object_key`, `object_title`, `object_category`, eine Spalte je Unterfrage, `datetime`, `language`, `validation_status` und – bei einer gemeinsamen Karte – der Moderations-`status` des Objekts.

### GeoJSON-Ebenen

Jede Kartenfrage ist eine FeatureCollection, die nach der Frage benannt ist. Jedes Feature enthält die Antworten auf seine Unterfragen (eine Eigenschaft je Unterfrage, auch wenn sie leer ist), `session`, `session_id`, `language`, `validation_status`, die Bewertungen der gemeinsamen Karte, sofern vorhanden, und – bei einer Sprühwolke – `dot_count` und `area_m2`.

## Optionen im Dialog

| Option | Standard | Wirkung |
|---|---|---|
| **Version** | die aktuelle Version | Wird nur gezeigt, wenn die Umfrage mehr als eine Version veröffentlicht hat. **Alle Versionen** stellt jeder Datei `v<n>_` voran und fügt eine Spalte `version` hinzu |
| **Include excluded responses** („Ausgeschlossene Antworten einbeziehen“) | aus | Nimmt Antworten im Papierkorb sowie zurückgestellte und nicht freigegebene Antworten hinzu |
| **Completed responses only** („Nur abgeschlossene Antworten“) | aus | Behält die Teilnehmenden, die jede ihnen gezeigte Pflichtfrage beantwortet haben – dieselbe Zahl wie „abgeschlossen“ in der Übersicht der Antworten. Ohne Pflichtfragen zählt jede Antwort, in der etwas beantwortet wurde |
| **Include attached files** („Angehängte Dateien einbeziehen“) | aus | Wird nur gezeigt, wenn die Umfrage Foto-, Audio- oder Dokumentfragen hat. Fügt die hochgeladenen Dateien unter `files/<session>/` hinzu; Excel, GeoPackage und KML werden dann als ZIP heruntergeladen, in dem die Datei neben dem Ordner `files/` liegt. GeoJSON + CSV enthält Dateien immer |

Sitzungen, in denen niemand etwas beantwortet hat, werden nie exportiert – unabhängig von den Schaltern.

## Für Skripte

Jeder Export ist ein `GET` auf `/surveys/<uuid>/download` mit `format=zip|xlsx|csv|gpkg|shp|kml` (kein `format` = GeoJSON + CSV) und den optionalen Parametern `version`, `include_all=1`, `completed_only=1` und `files=1`. Der Dialog zeigt die Adresse, die er zusammensetzt; kopieren Sie sie, um den Export zu wiederholen. Die Anfrage muss angemeldet erfolgen, mit einer Rolle für die Umfrage.

## Verwandte Themen

- [Antworten exportieren](/de/how-to/export-responses/)
- [Fragetypen](/de/reference/question-types/)
- [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/) – was eine Version ist
