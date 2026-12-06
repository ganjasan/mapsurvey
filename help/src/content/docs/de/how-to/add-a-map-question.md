---
title: Eine Kartenfrage hinzufügen
description: Fügen Sie eine Punkt-, Linien-, Flächen- oder Sprühbereich-Frage hinzu, begrenzen Sie, wie viele Objekte eine teilnehmende Person setzen darf, und machen Sie die Frage zur Pflichtfrage.
sidebar:
  order: 10
---

Am Ende haben Sie eine Frage, die Geometrien auf der Karte des Abschnitts erfasst – und Sie bestimmen, wie viele Objekte jede teilnehmende Person setzen kann.

## Bevor Sie beginnen

- Das **Layout** des Abschnitts muss **Karte** sein. In einem Abschnitt mit dem Layout **Formular** werden keine Kartenfragen angeboten.
- Ist die Umfrage veröffentlicht und sammelt bereits Antworten, erfolgt das Hinzufügen einer Frage in den unveröffentlichten Änderungen; siehe [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/).

## Schritte

1. Wählen Sie den Abschnitt in der linken Spalte aus und klicken Sie auf **Neue Frage**.
2. Wählen Sie in der Typauswahl einen der Typen unter **Map questions** („Kartenfragen“):

   | Typ | Was die teilnehmende Person tut | Wann Sie ihn einsetzen |
   |---|---|---|
   | **Geo-Punkt** | Tippt auf die Karte, um eine Markierung zu setzen | Die Antwort ist ein Ort: eine Kreuzung, eine Bank, ein Vorfall |
   | **Geo-Linie** | Zeichnet eine Route, indem sie Stützpunkte setzt | Die Antwort ist ein Weg: ein Schulweg, eine Radroute |
   | **Geo-Polygon** | Umreißt eine Fläche Stützpunkt für Stützpunkt | Die Fläche hat Kanten, die sich nachzeichnen lassen: ein Grundstück, ein Häuserblock, ein Standort |
   | **Spray area** („Sprühbereich“) | Malt mit einem Pinsel eine unscharfe Wolke | Die Fläche hat keine ehrliche Grenze: wo das Zentrum endet, wo man sich unsicher fühlt |

   Punktfragen werden etwa doppelt so häufig beantwortet wie Polygonfragen, weil Zeichnen Mühe kostet. Fragen Sie im Zweifel nach einem Punkt.
3. Schreiben Sie unter **Name** die Frage so, wie Teilnehmende sie auf der Zeichenschaltfläche lesen sollen, zum Beispiel `Where do you feel unsafe crossing the street?`
4. Fügen Sie unter **Zusatztext** eine Zeile mit einer Anweisung hinzu. Sagen Sie Teilnehmenden bei einem Sprühbereich, dass Dichte für Sicherheit steht: „Sprühen Sie dort dichter, wo Sie sich sicher sind“.
5. Wählen Sie eine **Farbe** und, bei Punkten, ein Symbol unter **Icon-Klasse**. So sehen die Markierungen der Teilnehmenden aus; außerdem lassen sich damit verschiedene Kartenfragen unter **Antworten › Karte** auseinanderhalten.
6. Aktivieren Sie **Pflichtfeld**, wenn jede teilnehmende Person mindestens ein Objekt setzen muss, bevor sie weitergeht. Eine Pflicht-Kartenfrage, die nie beantwortet wird, blockiert den Abschnitt – verwenden Sie sie also nur, wenn die Umfrage ohne diese Antwort sinnlos ist.
7. Legen Sie für einen Punkt, eine Linie oder ein Polygon **Orte je teilnehmender Person** fest:
   - **Min** ist die kleinste Zahl von Objekten, die eine teilnehmende Person setzen muss, um weiterzukommen. Lassen Sie das Feld leer (oder 0), wenn die Frage optional ist.
   - **Max** ist die Obergrenze. Erreicht eine teilnehmende Person sie, ist die Zeichenschaltfläche deaktiviert, bis sie ein Objekt löscht. Lassen Sie das Feld leer für unbegrenzt.
   - Ein Wert in einem der beiden Felder zeigt in der Zeichenschaltfläche eine Fortschrittszeile „N von M markiert“.
   Eine Sprühfrage hat keine Objektanzahl: Jede teilnehmende Person malt eine Wolke. Stattdessen bietet sie **Pinselgröße** (**Klein**, **Mittel**, **Groß**) und optional **Max dots per respondent** („Max. Punkte je teilnehmender Person“).
8. Klicken Sie auf **Erstellen**.

<!-- screenshot: the question dialog with Geo Point chosen and Places per respondent Min 1, Max 5 -->

## Ergebnis

Die Frage erscheint mit ihrem Typ-Badge in der Fragenliste des Abschnitts, und die **Live-Vorschau** zeigt die Zeichenschaltfläche. Setzen Sie in der Vorschau ein Objekt, um den Ablauf zu prüfen: Nach jedem Objekt kehrt die teilnehmende Person zur Fragenliste zurück und kann für das nächste erneut auf die Schaltfläche tippen; ein Zähler auf der Schaltfläche zeigt, wie viele sie gesetzt hat.

Alle Objekte einer Frage werden als eine Ebene exportiert, egal wie viele eine teilnehmende Person hinzufügt. Klonen Sie keine Frage, um „den 1., 2., 3. Ort“ zu erfassen; verwenden Sie stattdessen **Max**.

## Verwandte Themen

- [Unterfragen hinzufügen](/de/how-to/add-sub-questions/) – zu jedem Objekt etwas fragen.
- [Fragetypen](/de/reference/question-types/) – alle Typen, einschließlich **Objects on the map** („Objekte auf der Karte“).
- [Kartenfragen formulieren](/de/learn/writing-map-questions/) – Formulierungen, die brauchbare Geometrien liefern.
