---
title: Eine Kartenfrage hinzufügen
description: Fügen Sie „Safe crossings“ eine Punktfrage hinzu, hängen Sie an jede Markierung Unterfragen an und prüfen Sie das Ergebnis in der Vorschau.
sidebar:
  order: 2
---

Am Ende dieser Seite können Teilnehmende dort eine Markierung setzen, wo sie sich beim Überqueren der Straße unsicher fühlen, und zwei kurze Fragen zu dieser Stelle beantworten.

## Die Punktfrage hinzufügen

1. Klicken Sie in dem Abschnitt, den Sie eingerichtet haben, auf **Neue Frage**.
2. Suchen Sie in der Typauswahl unter **Map questions** („Kartenfragen“) und wählen Sie **Geo-Punkt**. Ein Punkt ist hier die richtige Wahl: Teilnehmende setzen etwa doppelt so oft Markierungen, wie sie Formen zeichnen, und ein Übergang ist ein Ort, keine Fläche.
3. Geben Sie unter **Name** `Where do you feel unsafe crossing the street?` ein. Das ist der Text auf der Zeichenschaltfläche, auf die Teilnehmende tippen.
4. Fügen Sie unter **Zusatztext** eine Zeile Hilfe hinzu, zum Beispiel `Tap the map on the crossing. You can add several.`
5. Aktivieren Sie **Pflichtfeld**, wenn jede teilnehmende Person mindestens eine Markierung setzen muss. Lassen Sie es bei einer ersten Umfrage aus; wer keinen unsicheren Übergang im Sinn hat, sollte die Umfrage trotzdem abschließen können.
6. Lassen Sie unter **Orte je teilnehmender Person** die Felder **Min** und **Max** leer. Eine Punktfrage sammelt so viele Markierungen, wie eine teilnehmende Person setzen möchte, und beim Export landen sie alle in einer Ebene.
7. Klicken Sie auf **Erstellen**.

<!-- screenshot: the question dialog with Geo Point selected, the name filled in and Places per respondent visible -->

Die Frage erscheint nun mit einem Typ-Badge in der Liste des Abschnitts, und die **Live-Vorschau** zeigt die Schaltfläche **Punkt setzen**.

## Unterfragen an die Markierung anhängen

Eine Markierung allein sagt Ihnen, wo, aber nicht, warum. Unterfragen öffnen sich in einem Pop-up an jeder Markierung, die eine teilnehmende Person setzt, und jede wird zu einer Spalte in Ihrem Export neben den Koordinaten dieser Markierung.

1. Klicken Sie auf der Karte der Frage auf **Unterfrage hinzufügen**.
2. Wählen Sie **Auswahl**, nennen Sie die Frage `What makes this crossing unsafe?` und fügen Sie unter **Auswahl** Optionen hinzu: `Fast traffic`, `Poor visibility`, `No crossing marked`, `Long wait at the signal`. Aktivieren Sie **Sonstige**, wenn Sie einen Ausweg per Freitext anbieten möchten. Klicken Sie auf **Erstellen**.
3. Klicken Sie erneut auf **Unterfrage hinzufügen**. Wählen Sie **Text**, nennen Sie die Frage `Anything else about this spot?` und klicken Sie auf **Erstellen**.

Unterfragen können selbst keine Kartenfragen sein, und die Auswahl bietet diese Typen hier nicht an.

Halten Sie die Namen von Unterfragen kurz und unverwechselbar. Der Name ist die Spaltenüberschrift in der Tabelle und der Attributname im GeoJSON, daher liest sich `Reason` in QGIS besser als ein ganzer Satz. Unterfragen mit Auswahl ergeben einen saubereren Export als Freitext; siehe [Unterfragen hinzufügen](/de/how-to/add-sub-questions/).

<!-- screenshot: the point question card with two sub-questions nested under it -->

## In der Vorschau ausprobieren

Die **Live-Vorschau** rechts ist eine funktionsfähige Kopie des Abschnitts, bei der das Absenden abgeschaltet ist.

1. Klicken Sie in der Vorschau auf **Punkt setzen** und tippen Sie dann auf die Karte. Auf einem Smartphone zeigt die Karte ein Fadenkreuz; verschieben Sie die Karte darunter und bestätigen Sie.
2. Das Pop-up öffnet sich mit Ihren beiden Unterfragen. Beantworten Sie sie und klicken Sie auf **Anwenden**.
3. Die Markierung bleibt auf der Karte, die Zeichenschaltfläche zeigt den Zähler 1, und ihr Untertitel lädt zu einer weiteren Markierung ein. Klicken Sie auf die Markierung, um sie zu bearbeiten oder zu löschen.

Wenn sich etwas nicht richtig liest, bearbeiten Sie die Frage (das Stiftsymbol auf ihrer Karte), und die Vorschau wird aktualisiert.

Für eine größere Ansicht verwenden Sie **Vorschau** › **Umfrage — aus Sicht der Teilnehmenden** in der oberen Navigation; damit öffnet sich die gesamte Umfrage in einem neuen Tab.

## Eine Frage hinzufügen, die nicht auf der Karte liegt

Die meisten Umfragen enden mit ein oder zwei Fragen zur teilnehmenden Person. Klicken Sie auf **Neue Frage** und wählen Sie **Auswahl** oder **Text** aus der Gruppe **Fragen**; diese erscheinen im Bereich neben der Karte statt in einem Pop-up. Wenn Sie eine Seite ganz ohne Karte möchten, fügen Sie über **Neuer Abschnitt** einen Abschnitt hinzu und stellen Sie dessen **Layout** auf **Formular**.

Weitere Typen von Kartenfragen (Linien, Flächen, Sprühflächen) werden unter [Eine Kartenfrage hinzufügen](/de/how-to/add-a-map-question/) behandelt und unter [Fragetypen](/de/reference/question-types/) verglichen.

## Weiter

[Veröffentlichen und teilen](/de/start-here/publish-and-share/) – die Umfrage öffnen und den Link erhalten.
