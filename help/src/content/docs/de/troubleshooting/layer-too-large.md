---
title: File is larger than 10 MB
description: Eine GeoJSON-Referenzebene wurde beim Hochladen wegen ihrer Größe, der Anzahl der Ebenen oder ihres Inhalts abgelehnt.
sidebar:
  order: 50
---

Sie haben eine `.geojson`-Datei in den Umfrageeinstellungen auf **Referenzebenen** gezogen und statt einer neuen Ebene eine rote Meldung erhalten: **File is larger than 10 MB. Simplify the geometry (e.g. in QGIS or mapshaper.org) and try again.** („Die Datei ist größer als 10 MB. Vereinfachen Sie die Geometrie (z. B. in QGIS oder auf mapshaper.org) und versuchen Sie es erneut.“), **A survey can hold 10 reference layers.** („Eine Umfrage kann 10 Referenzebenen enthalten.“) oder eine der unten aufgeführten Meldungen zum Inhalt der Datei.

## Warum das passiert

Eine Referenzebene wird an den Browser aller Teilnehmenden gesendet, oft auf einem Smartphone; deshalb wird jede Datei geprüft, bevor sie angenommen wird.

- **File is larger than 10 MB.** Grenzen und Routen, die direkt aus einem GIS exportiert wurden, haben weit mehr Stützpunkte, als eine Umfragekarte darstellen kann.
- **The file has N features; the limit is 5000.** Eine Ebene enthält höchstens 5.000 Objekte.
- **A survey can hold 10 reference layers.** Die Umfrage hat bereits zehn, einschließlich der Ebenen, die kein Abschnitt zeigt.
- **File is not valid JSON**, **not UTF-8 text**, **Unrecognized GeoJSON type**, **Expected a GeoJSON object at the top level.** Die Datei ist kein GeoJSON: ein gezipptes Shapefile, eine KML-Datei, ein GeoPackage oder ein GeoJSON, das in einer anderen Textkodierung gespeichert wurde.
- **Coordinates fall outside longitude/latitude ranges … re-export it as WGS84 (EPSG:4326).** Die Datei liegt in einem projizierten Koordinatensystem vor, etwa UTM oder einem nationalen Gitter.
- **The file contains no features.** oder **No coordinates found in the file.** Der Export hat eine leere Sammlung erzeugt oder Objekte ohne Geometrie.

Höhenwerte in Koordinaten sind kein Fehler; sie werden verworfen.

## Was Sie tun können

1. Wenn die Datei zu groß ist, vereinfachen Sie sie in QGIS (**Vector › Geometry Tools › Simplify**, in der deutschen Oberfläche **Vektor › Geometrie-Werkzeuge › Vereinfachen**) oder auf [mapshaper.org](https://mapshaper.org) und exportieren Sie sie dann als GeoJSON.
2. Entfernen Sie Eigenschaften, die Sie nicht verwenden; Attributtabellen mit Dutzenden Spalten können den größten Teil der Datei ausmachen.
3. Wenn die Datei mehr als 5.000 Objekte hat, teilen Sie sie nach Thema oder Gebiet in mehrere Ebenen auf.
4. Wenn die Datei in einem anderen Format oder einer anderen Projektion vorliegt, exportieren Sie sie aus Ihrem GIS erneut als GeoJSON in WGS84 (EPSG:4326).
5. Wenn die Umfrage bereits zehn Ebenen hat, löschen Sie eine, die Sie nicht mehr zeigen; eine Ebene, die in jedem Abschnitt ausgeblendet ist, zählt trotzdem.
6. Laden Sie die Datei erneut hoch. [Eine Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/) beschreibt den gesamten Ablauf.

## Wenn es weiterhin passiert

[Kontaktieren Sie den Support](https://mapsurvey.org/?support=1) mit der genauen Meldung, der Größe der Datei, der Anzahl ihrer Objekte und dem Werkzeug, das sie exportiert hat. Wenn die Datei kleiner als 10 MB ist und trotzdem abgelehnt wird, hängen Sie sie an.
