---
title: Das Untersuchungsgebiet festlegen
description: Legen Sie fest, um welches Gebiet es in der Umfrage geht – die Karte öffnet sich darauf, der Rest wird ausgegraut, und wenn Sie möchten, kann niemand eine Antwort außerhalb setzen.
sidebar:
  order: 13
---

Am Ende hat die Umfrage ein Untersuchungsgebiet: Die Karte der Teilnehmenden öffnet sich darauf, das Äußere ist ausgegraut, und – wenn Sie es einschalten – eine außerhalb gesetzte Markierung wird nicht angenommen. Ein Abschnitt mit Karte kann das Gebiet der Umfrage nutzen, ein eigenes Gebiet oder keines.

## Bevor Sie beginnen

- Eine Umfrage hat ein Untersuchungsgebiet, festgelegt in den **Umfrageeinstellungen**. Es ist keine Ebene: Es rahmt die Karten ein, statt Objekte darauf zu zeichnen.
- Ein Abschnitt mit Karte kann es auf seiner Kachel **Karte** überschreiben: [ein eigenes Gebiet oder keines](#ein-anderes-gebiet-für-einen-abschnitt).
- Sie benötigen in der Umfrage mindestens die Rolle **Bearbeiter**.

## Schritte

### Aus dem Umfrage-Assistenten

Wenn Sie eine Umfrage mit dem Assistenten beginnen und Ihre Beschreibung einen Ort nennt, legt der Assistent das Untersuchungsgebiet für Sie fest.

1. Schreiben Sie, was Sie herausfinden möchten, zum Beispiel `Snow clearing in Saint Petersburg`. Die Karte fährt zu dem Ort, und darunter erscheint ein Streifen **Untersuchungsgebiet** mit der Grenze des Ortes und grauem Außenbereich.
2. Behalten Sie es bei, oder nutzen Sie den Streifen:
   - **Umriss bearbeiten** – verschieben Sie den Rand auf der Karte. Eine große Grenze wird zuvor auf einige Dutzend Ecken vereinfacht. Klicken Sie auf **Übernehmen**, wenn Sie fertig sind.
   - **Korridorbreite** – für eine Straße, 50 m, 100 m oder 200 m.
   - **Kartenantworten außerhalb** – **Erlaubt** (die Voreinstellung) oder **Nicht erlaubt**.
   - **Entfernen** – die Umfrage startet ohne Untersuchungsgebiet. **Grenze von … verwenden** holt es zurück.
3. Lassen Sie die Umfrage entwerfen. War die Grenze noch nicht geladen, sucht der Assistent sie anhand des Ortes in Ihrer Beschreibung. Wird keine gefunden, startet die Umfrage ohne Untersuchungsgebiet; legen Sie es später wie unten beschrieben fest.

### Nach Namen suchen

1. Öffnen Sie die **Umfrageeinstellungen**. Klicken Sie in der Kachel **Teilnehmerkarte** neben **Untersuchungsgebiet** auf **Festlegen** (oder auf **Bearbeiten**, wenn die Umfrage bereits eines hat).
2. Geben Sie den Ort ein, zum Beispiel `Midtown, Atlanta`, und klicken Sie auf **Suchen**. Es erscheinen bis zu fünf Treffer aus OpenStreetMap mit ihrem Typ.
3. Klicken Sie auf den gemeinten Treffer. Sein Umriss öffnet sich auf der Karte, bereit zum Anpassen.
   - Eine **Straße, ein Fluss oder eine Bahnlinie** wird zu einem Korridor entlang ihres Verlaufs. Wählen Sie dessen Breite: **50 m**, **100 m** oder **200 m**. Führt OpenStreetMap die Straße in mehreren Teilstücken, erhalten Sie das gewählte Teilstück; verlängern Sie es, indem Sie Ecken verschieben.
   - Ein Ort, den OpenStreetMap nur als **Punkt** kennt, beginnt als Rechteck um diesen Punkt.
   - Wenn nichts passt oder OpenStreetMap nicht antwortet, nutzen Sie einen der anderen Wege unten.

### Umriss anpassen

Ziehen Sie eine Ecke, um sie zu verschieben, ziehen Sie einen Mittelpunkt-Griff, um eine Ecke hinzuzufügen, und klicken Sie auf eine Ecke, um sie zu entfernen. Nichts wird gespeichert, bis Sie auf **Speichern** klicken. Die Grenzen stammen von © OpenStreetMap-Mitwirkenden.

<!-- screenshot: the study area editor with the place results, the corridor width buttons and the outline in vertex editing -->

### Weitere Wege

- **Grenzdatei hochladen** – GeoJSON, GeoPackage, ein gezipptes Shapefile oder KML; jedes Koordinatensystem wird umgerechnet.
- **Eine Ebene dieser Umfrage verwenden** – jede ihrer Flächenebenen.
- **Auf der Karte einzeichnen** – klicken Sie die Ecken und zum Schließen der Fläche erneut die erste.

### Was Teilnehmende sehen

- **Karte außerhalb ausgrauen** ist standardmäßig eingeschaltet. Die Karte öffnet sich auf dem Gebiet; Teilnehmende können sich weiterhin frei bewegen.
- **Kartenantworten außerhalb des Gebiets**: **Erlaubt** (Voreinstellung) oder **Nicht erlaubt – die Markierung wird nicht gesetzt**. Bei **Nicht erlaubt** schreiben Sie die **Meldung für Teilnehmende**, zum Beispiel „Bitte setzen Sie Ihre Antwort innerhalb von Midtown.“ Linien und Flächen dürfen den Rand berühren: Eine Ecke bis zu 5 m außerhalb zählt noch als innerhalb. Von einer Sprühfläche bleiben nur die Punkte innerhalb erhalten. Übersetzen Sie die Meldung im Tab **Übersetzungen**.

Die beiden Schalter – **Karte außerhalb ausgrauen** und **Kartenantworten außerhalb ablehnen** – finden Sie auch unter **Umfrageeinstellungen → Teilnehmerkarte**, neben **Entfernen**. Die Meldung bleibt im Editor.

### Ein anderes Gebiet für einen Abschnitt

Eine Umfrage über eine ganze Stadt kann auf ihrer zweiten Seite nach einer einzelnen Straße fragen, und eine Seite „Wo wohnen Sie?“ sollte Markierungen überall annehmen.

1. Wählen Sie unter **Aufbauen** den Abschnitt aus. Wählen Sie auf seiner Kachel **Karte** unter **Untersuchungsgebiet**:
   - **Gebiet der Umfrage** – die Voreinstellung: Der Abschnitt nutzt das Gebiet der Umfrage.
   - **Eigenes Gebiet** – der Editor öffnet sich für diesen Abschnitt und geht vom Umriss der Umfrage aus. Suchen Sie einen Ort, passen Sie den Umriss an, legen Sie Ausgrauung, Regel und Meldung fest und klicken Sie auf **Speichern**. Das Gebiet der Umfrage ändert sich nicht.
   - **Kein Gebiet** – kein grauer Außenbereich und keine Ablehnung in diesem Abschnitt.
2. Die Auswahl wird sofort gespeichert. Wenn Sie von **Eigenes Gebiet** wegwechseln, bleibt sein Umriss erhalten: Wählen Sie erneut **Eigenes Gebiet**, um ihn zurückzuholen. Um ihn später zu ändern, klicken Sie neben **Eigenes Gebiet** auf **Bearbeiten**.

Die Live-Vorschau, die Karte der Teilnehmenden, die Ablehnung von Antworten außerhalb und das gedruckte Formular richten sich nach der Auswahl jedes Abschnitts; wechselt eine teilnehmende Person in einen Abschnitt mit einem anderen Gebiet, fährt die Karte dorthin. Die Meldung eines eigenen Gebiets wird wie die der Umfrage im Tab **Übersetzungen** übersetzt.

## Ergebnis

Die Karte öffnet sich in jedem Abschnitt mit Karte, der das Gebiet nutzt, auf diesem Gebiet (ein Abschnitt, dessen eigene Startposition innerhalb des Gebiets liegt, behält sie). Auch das gedruckte Formular wird auf das Gebiet jedes Abschnitts ausgerichtet, und die Karte unter **Antworten** sowie die Kartenblöcke unter **Berichte** zeichnen den Umriss der Umfrage – schalten Sie ihn für einen einzelnen Block mit **Umriss des Untersuchungsgebiets** im Bedienfeld des Blocks aus.

Wird das Untersuchungsgebiet einer veröffentlichten Umfrage geändert oder entfernt, gilt das sofort. Bereits gegebene Antworten werden nicht erneut geprüft.

## Verwandte Themen

- [Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/)
- [Papierformular drucken](/de/how-to/print-a-paper-form/)
- [Umfrage übersetzen](/de/how-to/translate-a-survey/)
