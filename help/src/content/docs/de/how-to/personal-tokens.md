---
title: Ein persönliches Zugriffstoken erstellen
description: Geben Sie einem Skript, einem GIS-Werkzeug oder einem KI-Agenten Zugriff auf Ihre Umfragen – mit einem Token, das Sie jederzeit widerrufen können.
sidebar:
  order: 14
---

Mit einem persönlichen Zugriffstoken kann etwas, das kein Browser ist, in Ihrem Namen handeln: ein Python-Skript, ein QGIS-Plug-in, Claude Code, Cursor. Es trägt die Berechtigungen, die Sie auswählen, erreicht die Arbeitsbereiche, die Sie erlauben, und lässt sich mit einem Klick widerrufen.

**Die API ist eine Pro-Funktion.** Tokens können Sie in jedem Tarif erstellen, aber Aufrufe für eine Umfrage antworten mit `pro_required`, bis der Arbeitsbereich, dem diese Umfrage gehört, Pro nutzt. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/).

## Ein Token erstellen

1. Öffnen Sie das Kontomenü (Ihre Initialen, oben rechts) → **API & Verbindungen**.
2. Geben Sie ihm unter **Neues Token** einen Namen, den Sie später wiedererkennen („QGIS-Plug-in“, „Claude Code“).
3. Wählen Sie die **Berechtigungen**. Lesen, Schreiben und Antworten sind standardmäßig eingeschaltet; **Veröffentlichen** und **Löschen** sind aus – schalten Sie sie nur für ein Werkzeug ein, das das tun muss, denn beides lässt sich nicht rückgängig machen.
4. Wählen Sie, wofür es gedacht ist: die **REST-API**, den **MCP-Server** oder beides.
5. Beschränken Sie es bei Bedarf auf einen **Arbeitsbereich**. „Alle meine Arbeitsbereiche“ ist die Voreinstellung.
6. Wählen Sie, wann es **abläuft**: 90 Tage, 1 Jahr oder nie.
7. Klicken Sie auf **Token erstellen**.

Der vollständige Wert wird **einmal** angezeigt. Kopieren Sie ihn jetzt in Ihr Werkzeug; nachdem Sie die Seite verlassen haben, bleiben nur die letzten vier Zeichen sichtbar. Verloren? Widerrufen Sie dieses Token und erstellen Sie ein neues – das kostet nichts.

## Das Token verwenden

Senden Sie es als Bearer-Header:

```bash
curl -H "Authorization: Bearer msk_…" https://mapsurvey.org/api/v1/me
```

`/api/v1/me` antwortet mit Ihrem Benutzerkonto, jedem Arbeitsbereich, den das Token erreicht, samt Tarif und der Angabe, ob die API dort verfügbar ist, sowie den Berechtigungen des Tokens selbst. Rufen Sie es in jeder neuen Integration zuerst auf: So erfahren Sie von `pro_required`, bevor ein echter Aufruf scheitert.

Von dort aus führt [Die REST-API nutzen](/de/how-to/use-the-rest-api/) durch das Erstellen und Veröffentlichen einer Umfrage, und die [REST-API-Referenz](/de/reference/api/) führt jeden Endpunkt auf.

## Berechtigungen

| Berechtigung | Erlaubt |
|---|---|
| `surveys:read` | Umfragen, Abschnitte und Fragen lesen |
| `surveys:write` | Sie erstellen und bearbeiten |
| `surveys:publish` | Veröffentlichen, schließen und wieder öffnen |
| `surveys:delete` | Eine Umfrage löschen |
| `responses:read` | Antworten lesen und exportieren |

Ein Token kann nie mehr, als Sie selbst im Browser tun könnten. Ein Betrachter einer Umfrage bleibt ein Betrachter, was immer die Berechtigungen des Tokens sagen; eine Umfrage, die Sie nicht sehen können, existiert für das Token nicht.

## Ein Token widerrufen

Klicken Sie unter **API & Verbindungen** neben dem Token auf **Widerrufen**. Alles, was es verwendet, funktioniert sofort nicht mehr. Tokens enden außerdem an ihrem Ablaufdatum, und wenn ein Arbeitsbereich Pro verlässt, beantworten seine Umfragen keine API-Aufrufe mehr, bis er zurückkehrt – das Token selbst bleibt gültig.

## Limits

Jedes Token darf 600 Lesevorgänge und 60 Schreibvorgänge pro Minute sowie 5.000 Aufrufe pro Tag ausführen, mit eigenen Tagesobergrenzen für das Erstellen (50) und Löschen (20) von Umfragen. Über dem Limit erhalten Sie `429 rate_limited` mit einem `Retry-After`-Header. Wenn ein Werkzeug mehr braucht, [sagen Sie uns Bescheid](/de/faq/#welche-regelungen-gelten-für-verfügbarkeit-und-support).

## Sicherheitshinweise

- Behandeln Sie ein Token wie ein Passwort. Legen Sie es in den Einstellungen Ihres Werkzeugs oder in einer Umgebungsvariable ab, nicht in einer Datei, die Sie committen.
- Bevorzugen Sie ein an einen Arbeitsbereich gebundenes Token für ein Werkzeug, das nur einen Arbeitsbereich braucht.
- Bevorzugen Sie ein Ablaufdatum für alles, was unbeaufsichtigt läuft.
- Tokens werden bei uns gehasht gespeichert: Niemand bei Mapsurvey kann Ihres auslesen.
