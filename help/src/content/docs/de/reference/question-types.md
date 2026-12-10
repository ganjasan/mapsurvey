---
title: Fragetypen
description: Jede Frage und jeder Anzeigeblock, den eine Umfrage enthalten kann – was die teilnehmende Person tut, was gespeichert wird und wo die Antwort im Export landet.
sidebar:
  order: 10
---

Der Fragedialog gruppiert die Typen so wie diese Seite: **Fragen**, **Map questions** („Kartenfragen“), **Files** („Dateien“) und **Display blocks — collect nothing** („Anzeigeblöcke – erfassen nichts“). Einige Typen zeigt der Dialog unter einem freundlicheren Namen als dem, der in der Umfragedatei gespeichert ist; hier stehen beide.

Das Vorgehen beschreiben [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/), [Unterfragen hinzufügen](/de/how-to/add-sub-questions/) und [Antworten exportieren](/de/how-to/export-responses/). Den Aufbau der Exportdateien finden Sie unter [Exporte](/de/reference/exports/).

## Fragen

| Typ | Was die teilnehmende Person tut | Gespeicherte Antwort | Exportspalte(n) |
|---|---|---|---|
| **Text** (`text`) | Tippt eine mehrzeilige Antwort. Die erstellende Person kann eine **Mindestlänge des Textes** festlegen. | Text | Eine Spalte, der Text wie eingegeben |
| **Einzeiliger Text** (`text_line`) | Tippt eine kurze Zeile. | Text | Eine Spalte |
| **Zahl** (`number`) | Gibt eine Zahl ein. Die erstellende Person kann **Mindestwert** und **Höchstwert** festlegen; eine Zahl außerhalb davon lässt sich nicht eingeben. | Zahl | Eine numerische Spalte |
| **Auswahl** (`choice`) | Wählt eine Option. Mit **Darstellen als › Dropdown mit Suche** wird die Liste zu einem durchsuchbaren Dropdown; mit einer Option **Other…** („Sonstiges …“) kann die teilnehmende Person eine eigene Antwort eintippen. | Ein Auswahlcode | Eine Spalte mit dem Namen der Option; eine freie Eingabe unter **Other…** fügt eine benachbarte Spalte hinzu |
| **Mehrfachauswahl** (`multichoice`) | Kreuzt beliebig viele Optionen an; **Other…** funktioniert wie oben. | Liste von Auswahlcodes | Eine Spalte, Optionsnamen getrennt durch `; ` (plus eine Spalte für die freie Eingabe, falls aktiviert) |
| **Bereich** (`range`) | Zieht einen Schieberegler über eine nummerierte Skala. Die Enden der Skala ergeben sich aus dem niedrigsten und dem höchsten Optionscode; ein Bereich ohne Optionen wird trotzdem dargestellt. | Zahl | Eine numerische Spalte |
| **Bewertung** (`rating`) | Wählt einen Punkt auf einer beschrifteten Skala. Dargestellt als **Kompakte Skala**, **Beschriftete Liste** oder **Sterne** – nach dem Umfragestandard aus **Einstellungen › Bewertungsfragen** oder nach einer eigenen Vorgabe der Frage unter **Darstellen als**. | Ein Auswahlcode | Eine Spalte mit dem Namen der Option (oder ihrer Nummer bei Sternen ohne Beschriftung) |
| **Rangfolge** (`ranking`) | Tippt die Elemente in der Reihenfolge der Präferenz an — per Touch, Maus oder Tastatur —, ausgehend von einer leeren Rangfolge mit gemischten Elementen; das letzte Element ordnet sich selbst ein, jeder Rang wird genau einmal vergeben. Eine unberührte oder unvollständige Rangfolge ist keine Antwort (eine Pflichtfrage lässt die teilnehmende Person nicht weiter). | Die Elemente in der Reihenfolge der teilnehmenden Person | Eine Spalte je Element, benannt `<question>: <item>`, mit dem Rang dieses Elements (1 = oben) |
| **Datum/Uhrzeit** (`datetime`) | Wählt ein Datum und eine Uhrzeit. | Datum und Uhrzeit | Eine Spalte nach ISO 8601 (im `.xlsx`-Export ein Excel-Datumswert, UTC) |
| **Thumbs up / down** („Daumen hoch / runter“) (`thumbs`) | Tippt dafür oder dagegen. | `up` oder `down` | Eine Spalte mit dem Wert `up` oder `down` |

Jeder Typ dieser Gruppe kann ein **Pflichtfeld** sein, zeigt seinen Zusatztext zwischen dem Fragetext und der Eingabe und lässt sich als Unterfrage einer Kartenfrage oder einer Frage vom Typ **Objects on the map** („Objekte auf der Karte“) verwenden.

## Kartenfragen

Kartenfragen brauchen einen Abschnitt mit dem Kartenlayout. Die teilnehmende Person zeichnet auf der Karte; jede Form kann Unterfragen tragen, die sich in einem Pop-up an der gesetzten Markierung öffnen und zu Attributen dieser Markierung werden.

| Typ | Was die teilnehmende Person tut | Gespeicherte Antwort | Export |
|---|---|---|---|
| **Geo-Punkt** (`point`) | Setzt einen Marker (auf dem Smartphone mit dem Fadenkreuz). | Ein Punkt | Eine GeoJSON-Ebene und je Marker eine Zeile in der Tabelle observations |
| **Geo-Linie** (`line`) | Zeichnet eine Route oder Linie. | Eine Linie | Eine Ebene und eine Zeile je Linie; `lat`/`lon` sind der Schwerpunkt |
| **Geo-Polygon** (`polygon`) | Umreißt eine Fläche. | Eine Fläche (Polygon) | Eine Ebene und eine Zeile je Fläche; `lat`/`lon` sind der Schwerpunkt |
| **Spray area** („Sprühfläche“) (`spraycan`) | Sprüht mit einem Pinsel eine Punktwolke – dichter dort, wo sie sich sicher ist. Eine Wolke pro teilnehmender Person; ein „Weiteren hinzufügen“ gibt es nicht. | Ein Multipoint (Punkte auf ein 1-m-Raster eingerastet, Duplikate entfernt) | Eine Ebene und eine Zeile je Wolke mit `dot_count` und `area_m2`; auf einer öffentlichen Ergebnisseite ein Dichteraster, nie die Punkte |
| **Objects on the map** (`layer_objects`) | Fragt nach den Objekten einer Referenzebene: Die teilnehmende Person öffnet ein Objekt aus der Liste im Panel oder auf der Karte und beantwortet die Unterfragen dazu. Mit der Wahl der Ebene wird diese auch auf die Karte dieses Abschnitts gelegt. Erfasst selbst nichts. | Eine Antwort je Objekt und Unterfrage | Ein Blatt `objects_<code>` (eine Zeile pro teilnehmender Person und Objekt) und eine `<layer>.results.geojson` mit Summen je Objekt |

Einstellungen, die für Kartenfragen gelten:

- **Min** und **Max** Markierungen (Punkt, Linie, Fläche): wie viele Formen eine teilnehmende Person setzen darf. Leer = unbegrenzt. Die Zeichnen-Schaltfläche zeigt „N von M markiert“, wenn eine Grenze gesetzt ist, und wird beim Maximum deaktiviert. Der Export bleibt eine Ebene, egal wie viele Markierungen eine teilnehmende Person hinzufügt.
- **Max dots per respondent** („Max. Punkte pro teilnehmender Person“) und **Pinselgröße** (Sprühfläche): Der Pinsel hat eine Bildschirmgröße – **Small** („Klein“), **Medium** („Mittel“) oder **Large** („Groß“) –, Teilnehmende zoomen also hinein, um feiner zu malen.
- Markerfarbe und -symbol (Punkt, Linie, Fläche, Sprühfläche) erscheinen auf der Karte der Teilnehmenden.
- **Objects on the map** ersetzt **Pflichtfeld** durch eine Mindestzahl von Objekten, zu denen geantwortet werden muss (0 = optional), und zeigt seine Ebene entweder als durchsuchbare Liste oder als Legendenzeile (**Darstellen als**).
- Unterfragen können selbst keine Kartenfragen sein.

## Dateien

| Typ | Was die teilnehmende Person tut | Gespeicherte Antwort | Export |
|---|---|---|---|
| **Foto-Upload** (`photo`) | Nimmt mit der Smartphone-Kamera ein Foto auf oder wählt ein Bild aus. | Bis zu **Maximale Dateianzahl (1–10)** Bilddateien | Eine Zelle, die den Pfad jeder Datei im Archiv nennt (`files/<session>/<code>__<name>`), Pfade getrennt durch `; ` |
| **Audio-Upload** (`audio`) | Nimmt im Browser die eigene Stimme auf oder lädt eine Audiodatei hoch. | Audiodateien | Wie oben |
| **Dokument-Upload** (`document`) | Hängt ein Dokument an (PDF, Office). | Dokumentdateien | Wie oben |

Dateien werden hochgeladen, sobald sie ausgewählt sind, mit Fortschrittsanzeige, und die teilnehmende Person kann sie vor dem Absenden ansehen und entfernen. Die Plattformgrenze liegt bei 25 MB pro Datei; **Maximale Dateigröße in MB** kann sie je Frage senken. SVG und ausführbare Dateien werden abgelehnt. Dateien sind privat: Sie erscheinen in der Antworttabelle und in Exporten, nie auf einer öffentlichen Ergebnisseite. Der Export GeoJSON + CSV enthält sie immer; die anderen Formate nur mit **Include attached files** („Angehängte Dateien einbeziehen“) – siehe [Exporte](/de/reference/exports/).

## Anzeigeblöcke – erfassen nichts

| Typ | Was die teilnehmende Person sieht | Export |
|---|---|---|
| **Bild** (`image`) | Ein von der erstellenden Person gewähltes Bild, mit dem Zusatztext als Bildunterschrift. | Nichts |
| **Formatted Text** („Formatierter Text“) (`html`) | Der formatierte Text der erstellenden Person – Überschriften, Fettdruck, Links. Der Zusatztext ist der gesamte Inhalt. | Nichts |

Bei diesen beiden Typen ist der **Name** eine Bezeichnung, die nur im Editor sichtbar ist; Teilnehmende sehen ihn nie. Anzeigeblöcke können kein **Pflichtfeld** sein.

## Welche Typen auf eine öffentliche Ergebnisseite gelangen

Auswahl-, Mehrfachauswahl-, Bewertungs-, Daumen-, Zahl- und Bereichsfragen werden zu Diagrammblöcken; Punkt, Linie, Fläche und Sprühfläche werden zu Kartenblöcken; **Objects on the map** wird zu einem Objektblock. Text-, Einzeiliger-Text-, Rangfolge-, Datum/Uhrzeit- und Dateifragen werden nie veröffentlicht – siehe [Ergebnisse öffentlich teilen](/de/how-to/share-results-publicly/).

## Verwandte Themen

- [Exporte](/de/reference/exports/)
- [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/)
- [Unterfragen hinzufügen](/de/how-to/add-sub-questions/)
- [Eine Frage an eine Bedingung knüpfen](/de/how-to/make-a-question-conditional/)
