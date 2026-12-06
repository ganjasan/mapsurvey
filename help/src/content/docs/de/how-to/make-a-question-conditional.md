---
title: Eine Frage an eine Bedingung knüpfen
description: Zeigen Sie eine Frage oder einen ganzen Abschnitt nur den Teilnehmenden, die zuvor eine bestimmte Option gewählt haben.
sidebar:
  order: 13
---

Am Ende haben Sie eine Frage (oder einen Abschnitt), die Teilnehmende nur sehen, wenn ihre Antwort auf eine frühere Auswahlfrage zu den Optionen passt, die Sie festlegen.

## Bevor Sie beginnen

- Die steuernde Frage muss eine Frage vom Typ **Auswahl** oder **Mehrfachauswahl** sein, die *früher* in der Umfrage steht: früher im selben Abschnitt bei einer Regel für eine Frage oder in einem früheren Abschnitt bei einer Regel für einen Abschnitt. Bewertungs-, Zahlen- und Textfragen können die Sichtbarkeit nicht steuern.
- Bei einer veröffentlichten Umfrage, die bereits Antworten hat, wird die Sichtbarkeit in unveröffentlichten Änderungen geändert; siehe [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/).

## Schritte

1. Stellen Sie sicher, dass die steuernde Frage existiert und ihre Optionen hat. In „Safe crossings“ zum Beispiel eine Frage vom Typ **Auswahl** `Do you cross Main Street on foot?` mit den Optionen `Yes` und `No`.
2. Öffnen Sie das Element, das Sie aus- oder einblenden möchten:
   - Bei einer Frage klicken Sie auf ihr Stiftsymbol, um den Fragendialog zu öffnen, und scrollen zu **Sichtbarkeit**.
   - Bei einem Abschnitt wählen Sie ihn in der linken Spalte aus; **Sichtbarkeit** steht im Abschnittsformular.
3. Wechseln Sie von **Immer sichtbar** zu **Bedingt sichtbar**.
4. Wählen Sie unter **Wenn die Antwort auf** die steuernde Frage. Die Liste bietet nur Auswahlfragen an, die früher stehen, gruppiert nach Abschnitt; ist sie leer, steht die steuernde Frage nicht vor diesem Element.
5. Wählen Sie unter **ist**, wie die Antwort passen soll:
   - **any of…** („eine von …“) – haken Sie eine oder mehrere Optionen an. Das Element wird angezeigt, wenn die Antwort der teilnehmenden Person eine davon enthält. Im Beispiel haken Sie `Yes` bei der Kartenfrage `Where do you feel unsafe crossing the street?` an.
   - **answered (any option)** („beantwortet (beliebige Option)“) – das Element wird angezeigt, sobald die teilnehmende Person irgendeine Option der steuernden Frage gewählt hat, gleich welche. Optionen, die Sie später hinzufügen, zählen automatisch, sodass die Regel nie veraltet. Das ist die übliche Wahl in einem Pop-up, das mit einer Pflichtfrage „Type of place“ beginnt, auf die Fragen folgen, die jeder Typ erhalten soll.
6. Speichern Sie mit **Speichern** (Frage) oder lassen Sie das Abschnittsformular automatisch speichern.

<!-- screenshot: the Visibility block with Shown conditionally selected, a controlling question chosen and one option ticked -->

7. Spielen Sie beide Zweige in der **Live-Vorschau** durch: Antworten Sie `No`, und die Kartenfrage verschwindet; antworten Sie `Yes`, und sie erscheint an Ort und Stelle, ohne dass die Seite neu lädt.

## Wie sich Regeln verhalten

- Eine ausgeblendete Frage ist nicht deaktiviert, sie fehlt auf der Seite. Ihr **Pflichtfeld** blockiert die teilnehmende Person nie, und alles, was sie dort beantwortet hat, bevor sie die steuernde Antwort änderte, wird gelöscht, sobald sie weitergeht.
- Ein ausgeblendeter Abschnitt wird als Ganzes übersprungen, einschließlich jeder Frage darin – gleich, was die eigenen Regeln dieser Fragen sagen.
- Regeln wirken kaskadierend: Wird B nur bei A = Yes angezeigt und C nur bei B = Yes, dann blendet die Antwort A = No sowohl B als auch C aus.
- Innerhalb desselben Abschnitts wirkt die Regel sofort; über Abschnitte hinweg greift sie, wenn die teilnehmende Person zur nächsten Seite geht.
- Ein Element kann eine Regel tragen. Um Bedingungen zu kombinieren, setzen Sie die abhängige Frage in einen eigenen Abschnitt mit einer Abschnittsregel und geben Sie der Frage dann ihre eigene Regel.

## Fehlerhafte Regeln zeigen das Element allen

Eine Regel wird fehlerhaft, wenn ihre steuernde Frage gelöscht wird, in einen Typ ohne Auswahl geändert wird, hinter das abhängige Element verschoben wird oder (bei einer Regel **any of…**) jede Option verliert, auf die sich die Regel bezog. Eine Regel **answered (any option)** nennt keine Optionen, also macht eine Änderung der Optionen sie nie fehlerhaft. Eine fehlerhafte Regel fällt auf „offen“ zurück: Das Element wird allen Teilnehmenden angezeigt, und der Editor markiert es in der Fragen- oder Abschnittsliste mit dem Abzeichen **fehlerhafte Regel**. Öffnen Sie das Element, korrigieren oder entfernen Sie die Regel, und das Abzeichen verschwindet. Wurden nur einige der Optionen gelöscht, auf die sich die Regel bezog, arbeitet die Regel mit den verbleibenden weiter.

Der Editor warnt außerdem, wenn benachbarte Abschnitte jeweils von einer Option derselben Frage abhängen und eine Option zu gar keinem Abschnitt führt – damit ein Zweig von Teilnehmenden nicht bei einer leeren Umfrage landet.

## Ergebnis

Fragen und Abschnitte, die eine Regel tragen, zeigen im Editor ein Verzweigungsabzeichen, das die Bedingung zusammenfasst (`if Type of place = Park` oder `if Type of place answered`); die steuernde Frage zeigt, wie viele Regeln von ihr abhängen. Teilnehmende sehen ausgeblendete Elemente nie, und der Export lässt diese Zellen für sie leer. Unter **Antworten › Performance** wird ein Abschnitt hinter einer Regel mit den Teilnehmenden verglichen, die die Regel durchgelassen hat, nicht mit allen.

## Verwandte Themen

- [Fragetypen](/de/reference/question-types/)
- [Eine Kartenumfrage entwerfen](/de/learn/designing-a-map-survey/)
