---
title: Import of “…” failed
description: Ein ZIP-Archiv einer Umfrage, das im Dashboard hochgeladen wurde, endete als rote Karte mit einem Fehler statt als neue Umfrage.
sidebar:
  order: 30
---

Sie haben über **Import** im Dashboard ein ZIP-Archiv hochgeladen, die Karte zeigte eine Weile **Importing “…”** („… wird importiert“) und wurde dann rot: **Import of “…” failed:** („Import von … fehlgeschlagen:“), gefolgt von einem Grund.

## Warum das passiert

Ein Import läuft im Hintergrund und liest das Archiv so, wie der Sicherungsexport von Mapsurvey es schreibt: `survey.json` für die Struktur, `responses.json` für die Daten, ein Ordner `layers/` für Referenzebenen. Der Grund nach dem Doppelpunkt sagt, welche Prüfung fehlgeschlagen ist.

- **Invalid ZIP archive** – kein ZIP oder ein Download, der vorzeitig abgebrochen ist.
- **Archive must contain survey.json and/or responses.json** – ein ZIP mit etwas anderem, etwa einer GeoJSON-Ebene oder einem Analyseexport. Nur eine Sicherung lässt sich importieren.
- **Unsupported format version** – das Archiv stammt aus einer anderen Version von Mapsurvey.
- **Missing 'survey' field**, **Invalid input_type**, **requires choices**, **Invalid WKT** oder **The archive could not be read: …** – das Archiv wurde von Hand bearbeitet oder anderswo erzeugt, und ein Feld fehlt oder hat die falsche Form.
- **Data-only import requires existing survey '…'** oder **Multiple surveys found with name '…'** – eine Sicherung vom Typ **Nur Daten** braucht genau eine Umfrage mit diesem Namen in Ihrem Arbeitsbereich, die die Antworten aufnimmt.
- **The import failed unexpectedly. The error has been reported.** – ein Problem auf unserer Seite, das bereits protokolliert wurde.

Eine grüne Karte mit einer Liste darunter ist ein Erfolg mit Warnungen: Ein Passwort wird nie übernommen, und Ebenen über die zehnte hinaus oder solche, die die Prüfung nicht bestehen, werden übersprungen.

## Was Sie tun können

1. Prüfen Sie, was Sie hochgeladen haben. Die importierbare Datei stammt aus **Weitere Aktionen › Export data › Backup (survey file)** („Daten exportieren › Sicherung (Umfragedatei)“), als **Nur Struktur**, **Nur Daten** oder **Vollständige Sicherung**.
2. Wenn der Fehler ein Feld nennt, machen Sie jede Bearbeitung von Hand rückgängig oder exportieren Sie die Umfrage erneut aus der Installation, aus der sie stammt.
3. Importieren Sie bei einem Archiv vom Typ **Nur Daten** zuerst die passende Sicherung **Nur Struktur**, stellen Sie sicher, dass der Umfragename im Arbeitsbereich eindeutig ist, und importieren Sie dann die Daten.
4. Laden Sie das Archiv mit **Import › ZIP-Archiv auswählen** erneut hoch.
5. Schließen Sie die fehlgeschlagene Karte mit dem Kreuz; sie verschwindet außerdem nach einem Tag.

## Wenn es weiterhin passiert

[Kontaktieren Sie den Support](https://mapsurvey.org/?support=1) mit dem vollständigen Text der roten Karte und dem Archiv selbst oder mit dessen Größe und der Angabe, wo es exportiert wurde. Wenn die Meldung sagt, dass der Fehler gemeldet wurde, nennen Sie uns den Zeitpunkt des Versuchs.
