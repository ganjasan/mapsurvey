---
title: Eine Umfrage übersetzen
description: "Bieten Sie die Umfrage in mehreren Sprachen an: Fügen Sie Sprachen hinzu, übersetzen Sie jeden Text in einer Tabelle oder über eine CSV-Datei, und lassen Sie Teilnehmende ihre Sprache auf dem ersten Bildschirm wählen."
sidebar:
  order: 14
---

Am Ende haben Sie eine einzige Umfrage, die Teilnehmende in der Sprache ihrer Wahl ausfüllen – mit jedem Titel, jeder Frage, jedem Hinweis und jeder Antwortoption übersetzt und mit einem gemeinsamen Ergebnisbestand.

## Bevor Sie beginnen

- Entscheiden Sie sich für die Hauptsprache. In ihr schreiben Sie die Originaltexte, und sie ist die Rückfallsprache, die Teilnehmende überall dort sehen, wo eine Übersetzung fehlt.
- Halten Sie die Übersetzungen bereit, oder klären Sie, wer sie schreibt. Eine zweisprachige Kollegin oder ein zweisprachiger Kollege kann im Tab **Übersetzungen** arbeiten; ein externes Übersetzungsbüro kann über den CSV-Export und -Import in einer Tabellenkalkulation arbeiten. Eine maschinelle Übersetzung gibt es im Editor noch nicht.

## Schritte

### Sprachen hinzufügen

1. Öffnen Sie den Tab **Übersetzungen** der Umfrage (zwischen **Umfrage** und **Antworten**).
2. Bei nur einer Sprache bietet der Tab eine Sprachsuche an; wählen Sie die zweite Sprache. In einer Umfrage, die bereits mehrere hat, wählen Sie **Sprache hinzufügen…** am Ende der Liste der Zielsprachen. Eine Sprache hinzuzufügen ist dem Eigentümer des Arbeitsbereichs vorbehalten; das Entfernen bleibt unter **Umfrageeinstellungen → Sprachen**, wo die zuerst aufgeführte Sprache die Hauptsprache ist.

### In der Tabelle übersetzen

Der Tab zeigt jeden Text der Umfrage einmal, in der Reihenfolge, in der Teilnehmende ihn sehen: Seitentitel und Einleitungen, die Schaltfläche „Weiter“, Fragen, Hilfetexte, Blöcke vom Typ „Formatierter Text“, Antwortoptionen, Gruppentitel und die Dankeseite. Das Original steht links, schreibgeschützt; die Übersetzung steht rechts und wird gespeichert, sobald Sie das Feld verlassen.

1. Wählen Sie oben das Sprachpaar: die Quellspalte (die Hauptsprache oder eine andere Sprache der Umfrage, wenn die übersetzende Person diese besser liest) und die Zielsprache.
2. Geben Sie die Übersetzungen ein. Ein Text, der an mehreren Stellen vorkommt – „Sonstiges“, „(Mehrfachauswahl möglich)“ –, ist eine Zeile mit einem Zähler (×6); eine Übersetzung füllt jede Stelle. Klicken Sie auf den Zähler, um zu sehen, wo der Text verwendet wird.
3. Wenn dieselben Wörter je nach Zusammenhang unterschiedlich übersetzt werden müssen („Walk“ als Aktivität und als Art der Anreise), klicken Sie unter dieser Zeile auf **Getrennt übersetzen** und füllen Sie jede Stelle einzeln aus. **Eine Übersetzung verwenden** führt sie wieder zusammen.
4. Mit den Chips über der Tabelle zeigen Sie nur Zeilen mit dem Status **Fehlt** oder **Veraltet** an. Eine Zeile ist veraltet, wenn das Original nach der Übersetzung bearbeitet wurde: Prüfen Sie die Übersetzung und speichern Sie sie, um die Markierung zu entfernen.
5. Jede Zeile verweist zurück auf ihre Stelle im Editor – die Seite, den Fragedialog, das Bedienfeld der Dankeseite –, damit Sie den vollen Zusammenhang sehen.

<!-- screenshot: the Translations tab with a group row ×6 unfolded and an outdated row -->

Formatierte Texte (Seiteneinleitungen, Hilfetexte, „Formatierter Text“, die Dankeseite) bearbeiten Sie mit derselben Formatierungsleiste wie das Original.

Die Übersetzungsfelder in den Dialogen für Fragen, Abschnitte und Gruppen zeigen den gespeicherten Text und öffnen dessen Zeile im Tab; geschrieben werden Übersetzungen nur im Tab.

### Mit einem externen Übersetzungsbüro arbeiten

1. Wählen Sie die Zielsprache und klicken Sie auf **CSV exportieren**. Die Datei hat eine Zeile pro Text: einen `key`, die Seite, das Element, den Text `source`, die `translation` (leer, wo sie fehlt) und den Status. Formatierte Texte werden als einfache Absätze exportiert.
2. Die übersetzende Person füllt die Spalte `translation` in einer Tabellenkalkulation aus und schickt die Datei zurück. Eine von Hand in derselben Form aufgebaute Tabelle funktioniert ebenfalls: Zeilen ohne Schlüssel werden über ihren Quelltext zugeordnet.
3. Klicken Sie auf **CSV importieren**, wählen Sie die Datei und aktivieren Sie **Vorhandene Übersetzungen überschreiben** nur, wenn die Datei ersetzen soll, was bereits übersetzt ist; andernfalls bleiben vorhandene Übersetzungen erhalten und werden als übersprungen gemeldet.
4. Lesen Sie den Bericht über der Tabelle: wie viele Zeilen gefüllt, überschrieben oder übersprungen wurden und welche Quelltexte in der Umfrage nicht gefunden wurden. Nichts fällt stillschweigend weg.

Fettdruck und andere Formatierungen innerhalb eines Absatzes überstehen den Weg über CSV nicht; korrigieren Sie diese Zeilen anschließend in der Tabelle. „Veraltet“ wird ab dem Moment verfolgt, in dem eine Übersetzung in der Tabelle, über den Import oder über einen API-Client gespeichert wird – zuvor geschriebene Übersetzungen gelten als übersetzt, bis sie erneut gespeichert werden.

### Prüfen und veröffentlichen

1. Nutzen Sie in der **Live-Vorschau** den Umschalter **Sprache**, um den Abschnitt in jeder Sprache anzusehen. Alles, was noch in der Hauptsprache erscheint, ist ein nicht übersetztes Feld.
2. Klicken Sie auf **Veröffentlichen — für Antworten öffnen** (oder bei einer laufenden Umfrage auf **Publish changes**, „Änderungen veröffentlichen“). Hat ein Text keine Übersetzung oder ist er veraltet, listet Mapsurvey die Lücken auf und warnt, dass diese Teilnehmenden stattdessen die Hauptsprache sehen. Sie können zurückgehen und die Lücken füllen oder trotzdem veröffentlichen und später übersetzen: Eine Übersetzung, die in einer veröffentlichten Umfrage gespeichert wird, geht direkt in die laufende Umfrage, ohne neue Version.

## Ergebnis

Teilnehmende, die den Link öffnen, sehen zuerst einen Sprachbildschirm, auf dem jede Sprache in ihrem eigenen Namen steht (`English`, `Deutsch`, `Русский`). Ihre Wahl gilt für die gesamte Umfrage und wird mit ihrer Antwort gespeichert; die Spalte `session_language` im Export zeigt Ihnen also, welche Sprache jede teilnehmende Person verwendet hat. Antworten aus allen Sprachen landen in denselben Fragen und denselben Spalten.

Kartenbeschriftungen, Schaltflächen und Meldungen, die zu Mapsurvey selbst gehören (etwa **Anwenden** oder „Weiter“), folgen bei den Oberflächensprachen, die Mapsurvey mitliefert, automatisch der Sprache der teilnehmenden Person; Ihre Umfrageinhalte können in jeder Sprache verfasst sein.

## Verwandte Themen

- [Umfrageeinstellungen](/de/reference/survey-settings/)
- [Veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/)
- [Exporte](/de/reference/exports/)
