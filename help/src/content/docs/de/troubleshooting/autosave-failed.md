---
title: Nicht gespeichert — zum Wiederholen tippen
description: Die Anzeige für das automatische Speichern im Editor wurde rot, und Ihre letzte Änderung hat den Server nicht erreicht.
sidebar:
  order: 10
---

Während Sie eine Frage, die Umfrageeinstellungen, die Dankeseite oder die Seite mit den öffentlichen Ergebnissen bearbeitet haben, wurde die Anzeige, die normalerweise **Alle Änderungen gespeichert** lautet, rot: **Nicht gespeichert — zum Wiederholen tippen** (an manchen Stellen auf Englisch: **Not saved — tap to retry**), **Not saved (offline?) — tap to retry** („Nicht gespeichert (offline?) – zum Wiederholen tippen“) oder **Not saved —** gefolgt von einem Feldnamen und einem Grund.

## Warum das passiert

Diese Bereiche haben keine Schaltfläche zum Speichern: Jede Änderung wird einen Augenblick, nachdem Sie sie vorgenommen haben, an den Server gesendet, und die Anzeige zeigt das Ergebnis des letzten Sendens. Es scheitert auf drei Arten.

- **Der Server hat einen Wert nicht angenommen.** Die Meldung nennt das Feld und den Grund, zum Beispiel **Not saved — Redirect URL: Enter a valid URL.** Ein erneuter Versuch würde denselben Wert senden, daher bietet die Anzeige kein Wiederholen an.
- **Die Anfrage ist nicht durchgekommen.** Eine abgebrochene Verbindung, ein Laptop im Ruhezustand oder eine Sitzung, die abgelaufen ist, während der Tab geöffnet war. Die Meldung endet auf **zum Wiederholen tippen** (bzw. **tap to retry**).
- **Die Änderung würde die Struktur einer laufenden Umfrage verändern.** Bei einer Umfrage, die Antworten sammelt, werden das Hinzufügen oder Entfernen von Fragen und das Ändern eines Fragetyps in den unveröffentlichten Änderungen vorgenommen. Die Meldung beginnt mit **Changing …** und sagt genau das.

## Was Sie tun können

1. Wenn die Meldung ein Feld nennt, korrigieren Sie diesen Wert. Die Anzeige kehrt zu **Alle Änderungen gespeichert** zurück, sobald der korrigierte Wert angenommen wurde.
2. Wenn die Meldung auf **zum Wiederholen tippen** (bzw. **tap to retry**) endet, prüfen Sie, ob Sie online sind, und klicken oder tippen Sie dann auf die Anzeige, um die Änderung erneut zu senden.
3. Wenn der erneute Versuch wieder fehlschlägt, kopieren Sie längeren Text aus dem betroffenen Feld und laden Sie dann die Seite neu. Wenn die Seite Sie zur Anmeldung auffordert, war Ihre Sitzung abgelaufen; melden Sie sich an und wiederholen Sie die Änderung.
4. Wenn die Meldung sagt, dass die Änderung die Struktur einer laufenden Umfrage verändern würde, klicken Sie in der Symbolleiste auf **✎ Bearbeiten** und nehmen Sie die Änderung in den unveröffentlichten Änderungen vor. Teilnehmende sehen weiterhin die aktuelle Umfrage, bis Sie auf **🌐 Publish changes** („Änderungen veröffentlichen“) klicken.

Alles, was die Anzeige als gespeichert gemeldet hat, liegt auf dem Server; nur die fehlgeschlagene Änderung nicht.

## Wenn es weiterhin passiert

[Kontaktieren Sie den Support](https://mapsurvey.org/?support=1) mit dem genauen Text der Anzeige, dem Bereich, in dem Sie waren (Frage, Umfrageeinstellungen, Dankeseite oder öffentliche Ergebnisse), dem Namen der Umfrage und der Angabe, ob die Umfrage zu diesem Zeitpunkt veröffentlicht war. Wenn ein Feld genannt wird, geben Sie an, welchen Wert Sie eingegeben haben.
