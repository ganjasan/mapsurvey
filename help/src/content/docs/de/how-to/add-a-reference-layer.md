---
title: Eine Referenzebene hinzufügen
description: Laden Sie Grenzen, Standorte oder einen Plan einmal hoch und zeigen Sie sie unter der Karte der Teilnehmenden – auf jedem Abschnitt mit Karte oder nur auf den Abschnitten, die Sie auswählen.
sidebar:
  order: 12
---

Am Ende haben Sie eine schreibgeschützte Ebene, die unter den Antworten der Teilnehmenden gezeichnet wird – gestaltet und beschriftet, auf jedem Abschnitt mit Karte oder nur auf den ausgewählten, und von der ersten Seite an eingeschaltet.

## Bevor Sie beginnen

- Eine Datei mit der Ebene: GeoJSON, GeoPackage (`.gpkg`), ein gezipptes Shapefile (`.zip`), KML oder eine CSV-Datei mit Koordinatenspalten. Eine Datei in einem anderen Koordinatensystem (State Plane, UTM, British National Grid …) wird für Sie in Längen- und Breitengrad umgerechnet; der Dialog weist darauf hin.
- Grenzen: 10 MB pro Datei, 5.000 Objekte pro Ebene, 10 Ebenen pro Umfrage. Ist die Datei größer, vereinfachen oder teilen Sie sie; siehe [Ebene zu groß](/de/troubleshooting/layer-too-large/).
- Um Ebenen hinzuzufügen oder zu entfernen, müssen Sie Eigentümer der Umfrage sein. Bearbeiter können ändern, wo eine Ebene angezeigt wird.

## Schritte

### Die Ebene hinzufügen

Zwei Wege führen zum selben Dialog:

- Wählen Sie unter **Aufbauen** einen Abschnitt mit Karte aus. Die Karte **Karte** oben in seinem Panel listet auf, was diese Karte zeigt. Klicken Sie auf **+ Ebene** und wählen Sie **Datei hochladen**, **Aus Daten** (ein Datensatz Ihres Arbeitsbereichs) oder **Auf der Karte zeichnen**.
- In den **Umfrageeinstellungen** bietet die Karte **Hier verwendete Ebenen** dieselbe Auswahl.

Wählen Sie die Datei aus. Der Dialog benennt die Ebene nach der Datei und sagt Ihnen, wie viele Objekte sie enthält. Behalten Sie unter **Wo sie angezeigt wird** die Option **Jeder Abschnitt mit Karte, jetzt und künftig** bei – ein Abschnitt, den Sie später hinzufügen, erhält die Ebene ebenfalls – oder wählen Sie **Nur dieser Abschnitt**. Geben Sie der Ebene einen **Name für Teilnehmende**, etwa `Study area` oder `Proposed crossings`.

Besteht die Datei aus einer bis drei Flächen, fragt der Dialog, ob sie Ihr Untersuchungsgebiet ist. **Zum Untersuchungsgebiet der Umfrage machen** macht sie zu dem Gebiet, auf dem sich die Karte öffnet, und kann den Rest ausgrauen; siehe [Das Untersuchungsgebiet festlegen](/de/how-to/set-the-study-area/). Andernfalls behalten Sie sie als Referenzebene.

<!-- screenshot: the Add a layer dialog after an upload, with the conversion note, the name field and the study-area question -->

### Die Ebene gestalten

Öffnen Sie die Ebene unter **Umfrageeinstellungen › Hier verwendete Ebenen** mit dem Stift:

1. Legen Sie unter **Stil** die **Farbe der Formen**, **Opacity** (Deckkraft), **Line width** (Linienbreite) und, bei Punktebenen, **Point size** (Punktgröße) und **Point icon** (Punktsymbol) fest. Enthält die Datei bereits simplestyle-Eigenschaften (`stroke`, `fill`, `marker-color` und so weiter), haben diese Vorrang vor der Ebenenfarbe.
2. Um Objekte nach einer ihrer Eigenschaften einzufärben, schalten Sie **Style by attribute** (Stil nach Attribut) ein und wählen Sie die **Property** (Eigenschaft) und einen **Mode** (Modus): **Categories** (Kategorien) für eine Texteigenschaft oder **Graduated** (abgestuft) für eine Zahl. **Auto-fill from data** (aus den Daten automatisch füllen) legt die Klassen für Sie an.
3. Wählen Sie unter **Beschriftungsfeld** die Eigenschaft, deren Wert auf jedes Objekt geschrieben wird; lassen Sie es auf **keine**, wenn es keine Beschriftungen geben soll.
4. Schalten Sie **Info-Pop-ups** ein, wenn Teilnehmende ein Objekt anklicken dürfen, um seinen Namen und seine Beschreibung zu lesen.

### Ändern, wo sie angezeigt wird

- Setzen oder entfernen Sie in der Karte **Karte** eines Abschnitts das Häkchen der Ebene für diesen Abschnitt. Wenn Sie das Häkchen bei einer Ebene entfernen, die auf jedem Abschnitt liegt, bleibt sie auf allen anderen erhalten.
- Unter **Hier verwendete Ebenen** legt **Angezeigt auf** dasselbe für die ganze Umfrage fest: **Jeder Abschnitt mit Karte, jetzt und künftig**, **Nur diese Abschnitte** (haken Sie sie an) oder **Ohne Karte**.

Beides wird sofort gespeichert – auch bei einer veröffentlichten Umfrage, ohne **Publish changes** („Änderungen veröffentlichen“): Eine Ebene erhebt nichts, also sehen Teilnehmende die neue Karte einfach auf ihrer nächsten Seite.

### Zu jedem Objekt fragen

Um Teilnehmende zu jedem Objekt der Ebene zu befragen (Daumen hoch oder runter, ein Kommentar, eine Bewertung), fügen Sie eine Frage vom Typ **Objects on the map** („Objekte auf der Karte“) hinzu und wählen Sie die Ebene aus; ergänzen Sie Unterfragen dazu. Mit der Auswahl kommt die Ebene auch auf die Karte dieses Abschnitts, falls sie dort noch nicht lag. Siehe [Unterfragen hinzufügen](/de/how-to/add-sub-questions/).

## Ergebnis

Jede Ebene, die auf einem Abschnitt liegt, ist eingeschaltet, wenn sich der Abschnitt öffnet; Teilnehmende können sie in der Liste **Auf dieser Karte** im Panel oder im Ebenen-Steuerelement der Karte ausschalten. Abschnitte ohne Karte zeigen keine Karte. Beim Veröffentlichen listet der Dialog jede Ebene mit dem Ort auf, an dem sie angezeigt wird, und markiert jede Ebene, die auf keiner Karte liegt – mit **Auf jedem Abschnitt zeigen** und **Entfernen** gleich daneben.

## Wo die Ebene liegt

Jede Ebene ist ein Datensatz in **Daten**. Ihre Seite dort listet unter **Verwendet in** die Umfragen und Websites auf, die sie verwenden; bearbeiten Sie sie an einer Stelle, und jede Umfrage, die sie verwendet, ändert sich mit. **Aus dieser Umfrage entfernen** nimmt sie von den Karten dieser Umfrage und behält sie in Daten; auch beim Löschen der Umfrage bleibt sie erhalten.

## Verwandte Themen

- [Das Untersuchungsgebiet festlegen](/de/how-to/set-the-study-area/)
- [Daten](/de/how-to/data/)
- [Ebene zu groß](/de/troubleshooting/layer-too-large/)
- [Unterfragen hinzufügen](/de/how-to/add-sub-questions/)
