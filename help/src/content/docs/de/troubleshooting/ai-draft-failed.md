---
title: Der Assistent konnte Ihren Entwurf nicht fertigstellen
description: Der Assistent (der KI-Agent von Mapsurvey) endete mit einem Fehler, statt den Editor zu öffnen.
sidebar:
  order: 20
---

Sie haben auf **Entwurf erzeugen** geklickt, bei **Ihre Umfrage wird erstellt …** gewartet und eine dieser Meldungen erhalten: **The Wizard couldn't be reached. Try again, or create an empty survey.** („Der Assistent war nicht erreichbar. Versuchen Sie es erneut oder legen Sie eine leere Umfrage an.“), **The draft came back malformed. Try rephrasing your brief, or create an empty survey.** („Der Entwurf kam fehlerhaft zurück. Formulieren Sie Ihre Beschreibung um oder legen Sie eine leere Umfrage an.“), **The Wizard isn't available right now — create an empty survey instead.** („Der Assistent ist derzeit nicht verfügbar – legen Sie stattdessen eine leere Umfrage an.“) oder **Something went wrong generating the draft.** („Beim Erzeugen des Entwurfs ist etwas schiefgegangen.“)

## Warum das passiert

Der Assistent ist ein KI-Agent: Ihre Beschreibung geht an einen KI-Anbieter, der die Abschnitte und Fragen schreibt. Mapsurvey prüft das Ergebnis, bevor irgendetwas gespeichert wird; nur ein Entwurf, der die Prüfung besteht, wird zu einer Umfrage. Jede Meldung weist auf eine andere Stufe hin.

- **The Wizard couldn't be reached.** Der Anbieter hat nicht rechtzeitig geantwortet, die Anfrage abgelehnt oder einen Fehler zurückgegeben. Die Meldung erscheint auch, wenn die Antwort zweimal hintereinander abgeschnitten wurde, weil die Beschreibung mehr Umfrage verlangt, als in eine Antwort passt.
- **The draft came back malformed.** Der Anbieter hat geantwortet, aber der Entwurf ist zweimal an den Prüfungen von Mapsurvey gescheitert. Ein korrigierter Entwurf wird einmal automatisch angefordert; ein zweiter Fehlschlag wird gemeldet statt gespeichert.
- **The Wizard isn't available right now.** Auf dieser Installation ist kein KI-Anbieter eingerichtet. Auf einer selbst gehosteten Instanz ist der Schlüssel des Anbieters nicht gesetzt.
- **Something went wrong.** Ein unerwarteter Fehler, der dem Team bereits gemeldet wurde.

In keinem Tarif gibt es eine Begrenzung für Entwürfe; ein aufgebrauchtes Kontingent ist also nie die Ursache.

## Was Sie tun können

1. Schließen Sie die Meldung. Ihre Beschreibung steht noch im Formular.
2. Klicken Sie erneut auf **Entwurf erzeugen**; ein Fehler beim Anbieter ist meist vorübergehend.
3. Wenn es ein zweites Mal fehlschlägt, kürzen Sie die Beschreibung: Sagen Sie, was Sie erfahren möchten und von wem, und verlangen Sie weniger Abschnitte. Halten Sie die Liste der Umfragesprachen beim ersten Versuch kurz; Sie können [später Übersetzungen hinzufügen](/de/how-to/translate-a-survey/).
4. Wenn Sie die Seite während des Erzeugens verlassen haben, öffnen Sie Ihr Dashboard. Der Entwurf wird auch dann erstellt, wenn der Tab geschlossen ist, und eine fertige Umfrage wartet dort.
5. Wenn Sie die Umfrage jetzt brauchen, erstellen Sie sie von Hand: Klicken Sie auf **Anders beginnen** (oder auf **Leer anlegen**, wenn die Seite es anzeigt) und wählen Sie **Von Grund auf beginnen**; [Erste Schritte](/de/start-here/) führt durch die erste Umfrage.
6. Setzen Sie auf einer selbst gehosteten Instanz die in der README des Projekts beschriebenen Zugangsdaten des Anbieters und starten Sie neu.

## Wenn es weiterhin passiert

[Kontaktieren Sie den Support](https://mapsurvey.org/?support=1) mit der genauen Meldung, dem Zeitpunkt des Versuchs, den gewählten Sprachen und der Beschreibung. Fehlgeschlagene Versuche werden protokolliert; anhand des Zeitpunkts finden wir Ihren.
