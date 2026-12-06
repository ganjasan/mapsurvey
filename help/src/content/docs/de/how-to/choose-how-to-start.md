---
title: Den Einstieg in eine Umfrage wählen
description: Wählen Sie zwischen dem Assistenten und einer leeren Umfrage oder bauen Sie mit Ihrem eigenen KI-Assistenten, legen Sie einen Weg in „Meine Einstellungen“ als Standard fest und verstehen Sie, wo sich die Karte öffnet.
sidebar:
  order: 2
---

Am Ende wissen Sie, was jede Karte auf der Seite **Wie möchten Sie beginnen?** tut, wie Sie die Seite überspringen, sobald Sie einen bevorzugten Weg haben, und warum sich die Karte einer neuen Umfrage dort öffnet, wo sie sich öffnet.

## Bevor Sie beginnen

- Sie brauchen im Arbeitsbereich die Rolle Bearbeiter oder höher; Betrachter sehen **Neue Umfrage** nicht.

## Schritte

1. Klicken Sie im Dashboard auf **Neue Umfrage**. In einem Arbeitsbereich, der noch keine Umfragen hat, öffnet Mapsurvey diese Seite von selbst.
2. Klicken Sie auf eine Karte. Ein Klick genügt; es gibt nichts zu bestätigen:
   - **Von Grund auf beginnen** legt eine leere Umfrage an und öffnet den Editor. Die Umfrage heißt **Unbenannte Umfrage** (benennen Sie sie in der Kopfzeile des Editors um) und läuft in der Sprache Ihrer Oberfläche.
   - **Umfrage-Assistent** (markiert mit **Bester Einstieg**) führt Sie zur Kurzbeschreibung: Beschreiben Sie in einem Satz, was Sie herausfinden möchten, und der Assistent entwirft Abschnitte, Fragen und Übersetzungen, die Sie bearbeiten können. Der Assistent ist ein KI-Agent: Ihre Beschreibung geht an einen KI-Anbieter, um den Entwurf zu erstellen; Umfrageantworten tun das nie. **Anders beginnen** auf dieser Seite bringt Sie hierher zurück.

   Um mit dem KI-Assistenten zu bauen, den Sie bereits verwenden – Claude, ChatGPT, Gemini, Le Chat, Perplexity, Cursor, VS Code und andere –, klicken Sie in der Seitenleiste auf **MCP** (oder im Menü **?** auf **Ihren KI-Agenten verbinden**). Wählen Sie die Kachel Ihres KI-Assistenten: Claude, Cursor und VS Code brauchen einen Klick, die anderen einige Schritte, und die Seite bemerkt von selbst, wenn Sie verbunden sind. Schreiben Sie dann, was Sie herausfinden möchten, und öffnen Sie den Prompt in Ihrem KI-Assistenten; die Umfrage erscheint in Ihrem Dashboard. Schritt für Schritt: [Den MCP-Server nutzen](/de/how-to/use-the-mcp-server/).
3. Um diese Seite künftig zu überspringen, öffnen Sie das Kontomenü, klicken Sie auf **Meine Einstellungen**, wählen Sie unter **Wenn ich auf „Neue Umfrage“ klicke** Ihren üblichen Weg und klicken Sie auf **Speichern**. **Neue Umfrage** führt dann direkt auf diesen Weg. Wählen Sie **Jedes Mal fragen**, um diese Seite zurückzubekommen.
4. Um die Seite einmal zu sehen, ohne Ihren Standard zu ändern, öffnen Sie im Dashboard das Menü ⋯ und klicken Sie auf **Anders beginnen…**. Die Seite nennt Ihren aktuellen Standard mit einem Link zu **Meine Einstellungen**.

## Mit einer Kopie einer anderen Umfrage beginnen

Um eine Umfrage erneut durchzuführen – die Runde im nächsten Jahr, ein anderer Stadtteil –, öffnen Sie das Menü ⋯ auf ihrer Karte im Dashboard und klicken Sie auf **Dublette**. Der Editor öffnet eine neue unveröffentlichte Umfrage mit dem Namen „<name> (copy)“ im selben Arbeitsbereich, mit denselben Abschnitten, Fragen, Gruppen, Sichtbarkeitsregeln, Übersetzungen, Einstellungen und Kartenebenen (samt ihren Objekten und Bildern). Antworten, Versionen, Kampagnenlinks, Mitwirkende, Kommentare und die öffentliche Ergebnisseite bleiben beim Original, das sich nicht ändert. **Dublette** erfordert die Rolle Bearbeiter im Arbeitsbereich.

## Wo sich die Karte öffnet

Die Karte einer neuen Umfrage beginnt so nah bei Ihnen, wie Mapsurvey es feststellen kann, ohne etwas abzufragen, dem Sie nicht zugestimmt haben – in dieser Reihenfolge:

| Quelle | Wann sie greift |
|---|---|
| Ihr Standort | Ihr Browser hat Mapsurvey erlaubt, ihn zu verwenden. **Von Grund auf beginnen** fragt beim Klick, wenn noch nicht gefragt wurde; die Seite zum Erstellen bietet unter der Karte **Meinen Standort verwenden** an, statt beim Laden zu fragen. |
| Die letzte Umfrage Ihres Arbeitsbereichs | Die neueste Umfrage im Arbeitsbereich, die eine Kartenposition hat. |
| Ihr Land | Aus der Verbindung abgelesen; eine landesweite Ansicht mit niedriger Zoomstufe. |
| Die Welt | Nichts Besseres ist bekannt. |

Wie auch immer der Start aussieht: Den Kartenausschnitt legen Sie danach selbst fest – auf der Seite zum Erstellen, bevor Sie einen Entwurf erzeugen, oder im Editor unter **Kartenposition** und **Umfrageeinstellungen**.

## Ergebnis

**Neue Umfrage** fragt entweder, wie Sie beginnen möchten, oder öffnet – sobald Sie einen Standard festgelegt haben – direkt Ihren bevorzugten Weg, und die Karte einer neuen Umfrage öffnet sich in Ihrer Nähe statt auf einer fest vorgegebenen Stadt.

## Verwandte Themen

- [Eine Umfrage erstellen](/de/start-here/create-a-survey/)
- [Der Assistent konnte Ihren Entwurf nicht fertigstellen](/de/troubleshooting/ai-draft-failed/)
- [Eine Umfrage übersetzen](/de/how-to/translate-a-survey/)
