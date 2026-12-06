---
title: Nach der Verwendung eines Budgets fragen
description: Lassen Sie Teilnehmende ein Budget auf Prioritäten aufteilen, Projekte auswählen, die hineinpassen, oder Posten mit Preis auf der Karte platzieren, bis das Geld aufgebraucht ist.
sidebar:
  order: 12
---

Am Ende haben Sie eine Frage, bei der jede Wahl etwas kostet und das Geld begrenzt ist – Teilnehmende zeigen Ihnen also Abwägungen, statt alles als wichtig anzukreuzen.

Es gibt drei Arten zu fragen:

| Art | Die teilnehmende Person … | Sie erhalten |
|---|---|---|
| **Budget aufteilen** | verteilt einen festen Betrag auf Ihre Posten (Parks, Sicherheit, Jugend …) | den durchschnittlichen Anteil am Budget je Posten |
| **Projekte innerhalb eines Budgets wählen** | kreuzt Projekte an, jedes mit Kosten, bis das Budget ausgegeben ist | den Anteil der Teilnehmenden, die das jeweilige Projekt finanziert haben, und die am stärksten unterstützte Auswahl, die ins Budget passt |
| **Ein Budget für eine Gruppe** | setzt Markierungen in gewöhnlichen Kartenfragen, jede mit einem Preis (Bank £2k pro Stück, Weg £50 pro Meter, Beet £30 pro m²), bis die Summe der Gruppe ausgegeben ist | Markierungen, Meter oder m² pro Frage, was sie kosten und wo sie liegen |

## Bevor Sie beginnen

- Ein Budget für eine Gruppe braucht Kartenfragen in einem Kartenabschnitt. Die beiden anderen funktionieren in jedem Abschnitt.
- Projekte können auch die Objekte einer Referenzebene sein, sodass jedes Projekt dort auf der Karte liegt, wo es gebaut würde. Legen Sie zuvor für jedes Objekt eine numerische Eigenschaft wie `cost` an; siehe [Referenzebene hinzufügen](/de/how-to/add-a-reference-layer/).
- Alles hier ist kostenlos, außer Projekten aus einer Referenzebene; das ist Teil von Pro.

## Budget aufteilen

1. Fügen Sie eine Frage hinzu und wählen Sie **Budget**.
2. Lassen Sie unter **Budget** die Option **Budget aufteilen** ausgewählt.
3. Geben Sie das **Gesamtbudget** ein und wählen Sie die **Einheit**: **Währung** (geben Sie das Symbol ein, z. B. `£`), **Punkte** oder **%** (die Summe ist dann 100).
4. Legen Sie die **Schrittweite** fest: Beträge ändern sich in Schritten dieser Größe. Bei £20M ergibt eine Schrittweite von 500000 vierzig Schritte; lassen Sie das Feld leer für ein Zwanzigstel der Summe.
5. Wählen Sie die **Regel**: **Gesamtes Budget muss verteilt werden** oder **Bis zur Höhe des Budgets verteilbar**.
6. Fügen Sie unter **Posten** eine Zeile pro Priorität hinzu. Eine **Beschreibung** erscheint für Teilnehmende unter dem Posten; **Kosten** sind hier nur ein Richtwert. Geben Sie jedem Posten eine **Farbe**: Die Budgetleiste ist in den Farben der Posten gestapelt, sodass Teilnehmende sehen, was wohin geflossen ist (bei einer Budgetgruppe ist es die Markerfarbe jeder Kartenfrage).
7. Prüfen Sie es in der **Live-Vorschau**: Die Leiste oben zeigt, was übrig ist, und „Weiter“ bleibt gesperrt, bis die Regel erfüllt ist.

<!-- screenshot: the Budget block with Split selected, £20M total and five items -->

## Projekte innerhalb eines Budgets wählen

1. Wählen Sie **Budget**, dann **Projekte innerhalb eines Budgets wählen**.
2. Geben Sie die Summe und die Einheit ein.
3. Geben Sie unter **Posten** jedem Projekt **Kosten** – ein Projekt ohne Kosten lässt sich nicht speichern. Oder stellen Sie **Posten** auf **Objekte einer Ebene** um, wählen Sie die Ebene und nennen Sie die Eigenschaft, die die Kosten enthält. Objekte ohne Zahl an dieser Stelle werden angezeigt, lassen sich aber nicht auswählen.
4. **Mindestanzahl Posten** verlangt von Teilnehmenden, mindestens so viele auszuwählen.

Teilnehmende kreuzen Projekte an; ein Projekt, das teurer ist als der verbleibende Betrag, wird ausgegraut und zeigt an, um wie viel.

## Ein Budget für eine Gruppe

1. Klicken Sie in einem Kartenabschnitt auf **Neue Frage** und wählen Sie unter *Map questions* (Kartenfragen) die **Budgetgruppe**. (Oder fügen Sie eine gewöhnliche Gruppe hinzu und geben Sie ihr unter **Budget** eine Summe.) Legen Sie unter **Budget** die **Summe** und die Einheit fest (Währung mit Symbol oder Punkte).
2. Fügen Sie der Gruppe die Kartenfragen hinzu, die sich das Budget teilen – eine Punktfrage für Bänke, eine weitere für Laternen, eine Linienfrage für Wege, eine Flächenfrage für Blumenbeete –, mit **Add question to group** („Frage zur Gruppe hinzufügen“), oder ziehen Sie vorhandene hinein. Unterfragen fügen Sie jeder davon wie gewohnt hinzu.
3. Öffnen Sie jede Kartenfrage der Gruppe. Unter **Orte je teilnehmender Person** gibt es nun **Price** (Preis): den Betrag und wofür er gilt (**Pro**) – eine Markierung; bei einer Linie ein Meter der Linie; bei einer Fläche oder einer Sprühfläche ein Quadratmeter.
4. Eine Frage ohne Preis setzt Markierungen kostenlos; der Dialog der Gruppe zeigt, wie viele ihrer Fragen einen Preis haben.

Teilnehmende sehen den Preis auf jeder Schaltfläche („£50 / m“) und die Leiste im Kopf der Gruppe. Eine Schaltfläche, deren nächste Markierung nicht mehr hineinpassen würde, ist ausgegraut und nennt den Grund; eine zu lang gezeichnete Linie oder zu groß gezeichnete Fläche wird abgelehnt, mit der Angabe, was sie gekostet hätte. Alles Übrige an den Kartenfragen – Unterfragen, Mindest- und Höchstzahl der Orte, Platzieren per Tippen – bleibt unverändert.

## Ein Budget in einer laufenden Umfrage ändern

Umbenannte Posten, Beschreibungen, Symbole, die Regel, die Mindestanzahl und der Titel einer Gruppe ändern sich direkt. Die Summe, die Einheit, die Schrittweite, der Modus, die Kosten eines Postens, die Summe einer Gruppe und der Preis einer Kartenfrage verändern, was die gespeicherten Antworten bedeuten; sie gehen daher in die [unveröffentlichten Änderungen](/de/how-to/edit-a-published-survey/).

## Ergebnis

**Antworten** zeigt einen Balken pro Posten: den durchschnittlichen Anteil (Aufteilen), den Anteil der Teilnehmenden, die das jeweilige Projekt finanziert haben, mit der ins Budget passenden Auswahl in Grün (Projekte), und für eine Budgetgruppe einen Block mit den Markierungen, Metern oder m² pro Frage, ihren Kosten und dem Anteil an den Ausgaben – die Markierungen selbst liegen wie immer auf der **Karte**. Jeder Export hat eine Spalte pro Posten und eine Summe; eine Markierung mit Preis führt `cost` in den GeoJSON- und GIS-Dateien, und die Zeile jeder teilnehmenden Person hat eine Spalte `spent` pro Budgetgruppe. Sie können die Frage zu den [öffentlichen Ergebnissen](/de/how-to/share-results-publicly/) hinzufügen; Posten mit weniger Teilnehmenden als die Datenschutzschwelle werden maskiert.
