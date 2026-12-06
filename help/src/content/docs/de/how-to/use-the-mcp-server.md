---
title: Den MCP-Server nutzen
description: Verbinden Sie Claude, ChatGPT, Gemini, Le Chat, Perplexity, Cursor, VS Code, Claude Code, Codex und andere Assistenten mit Ihrem Mapsurvey-Konto und erstellen, bearbeiten und veröffentlichen Sie Umfragen im Gespräch.
sidebar:
  order: 16
---

Am Ende haben Sie einen KI-Assistenten, der auf Ihre Bitte hin Umfragen erstellt und bearbeitet und über die Ergebnisse berichtet – „Füge dem ersten Abschnitt eine Punktfrage hinzu, wo eine neue Bank stehen soll, mit einer Unterfrage, die die Dringlichkeit bewertet“, „Fasse die Antworten zusammen und zeige auf der Karte, wo sich die Leute Bänke wünschen“ –, während die Daten in Mapsurvey bleiben.

Der schnellste Weg führt über das Produkt selbst: **MCP** in der Seitenleiste zeigt für jeden der unten genannten Assistenten eine Kachel, mit einer Schaltfläche oder einem Befehl, wo der Assistent das zulässt, und erkennt selbst, wenn Sie verbunden sind. Diese Seite enthält dieselben Anweisungen zum Nachschlagen.

Der Server spricht das **Model Context Protocol (MCP)**, über das Claude, ChatGPT, Cursor und die meisten Agenten-Tools externe Dienste erreichen. Seine Adresse ist eine einzige URL:

```
https://mapsurvey.org/mcp
```

**Der MCP-Server ist eine Pro-Funktion.** Verbinden können Sie sich in jedem Tarif; Tools für eine Umfrage antworten mit `pro_required`, bis der Arbeitsbereich, dem sie gehört, Pro nutzt. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/).

## Zwei Wege, sich zu verbinden

- **Über den Assistenten anmelden** – jeder der unten genannten Assistenten öffnet eine Mapsurvey-Seite, auf der Sie prüfen, was er anfragt, und auf **Erlauben** klicken. Kein Token zu kopieren; trennen können Sie die Verbindung jederzeit in Ihrem Konto. Was die Erlauben-Seite zeigt, steht unter [ChatGPT, Claude und andere Apps verbinden](/de/how-to/connect-an-app/).
- **Ein persönliches Token** – für Skripte und für einen Client, der nur einen Header akzeptiert. Erstellen Sie unter **API & Verbindungen** eines für den **MCP-Server** (siehe [Ein persönliches Zugriffstoken erstellen](/de/how-to/personal-tokens/)), senden Sie es als `Authorization: Bearer msk_…` und lassen Sie **Veröffentlichen** und **Löschen** ausgeschaltet, sofern der Agent das nicht tun muss.

## Chat-Assistenten

### Claude

Ein Connector bedient Claude im Web, in der Desktop-App und auf Ihrem Smartphone.

1. Öffnen Sie [diesen Link](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mapsurvey&connectorUrl=https%3A%2F%2Fmapsurvey.org%2Fmcp) (oder **Customize → Connectors → Add custom connector** und geben Sie `https://mapsurvey.org/mcp` ein). Name und Adresse sind ausgefüllt: Klicken Sie auf **Add**.
2. Klicken Sie neben Mapsurvey auf **Connect**.
3. Melden Sie sich bei Bedarf bei Mapsurvey an, lesen Sie die Erlauben-Seite und klicken Sie auf **Erlauben**.

Im kostenlosen Claude-Plan ist ein benutzerdefinierter Connector möglich. In einem Team- oder Enterprise-Plan fügt ein Owner ihn einmal unter **Organization settings → Connectors** hinzu, und die Mitglieder klicken auf **Connect**. Claude Desktop liest keine Remote-Server aus seiner Konfigurationsdatei; nutzen Sie den Connector.

### ChatGPT

Am Computer, mit einem kostenpflichtigen Plan. In manchen Plänen dürfen nur Workspace-Admins einen Server hinzufügen; wenn Sie die Option nicht sehen, enthält Ihr Plan sie nicht.

1. Öffnen Sie ChatGPT, gehen Sie zu **Plugins**, klicken Sie auf **Add** und wählen Sie **Add custom MCP server**.
2. Nennen Sie ihn Mapsurvey, geben Sie `https://mapsurvey.org/mcp` ein und wählen Sie **OAuth**.
3. ChatGPT warnt vor benutzerdefinierten Servern; das ist normal. Klicken Sie auf **Create** und dann auf **Connect**.
4. Klicken Sie auf der sich öffnenden Mapsurvey-Seite auf **Erlauben**.

Erwähnen Sie im Chat **@Mapsurvey**, damit ChatGPT es verwendet.

### Gemini

Nur in den USA, mit einem privaten Google-Konto, auf Englisch und innerhalb von Spark-Aufgaben.

1. Öffnen Sie auf gemini.google.com **Settings → Connected apps → Add a custom app**.
2. Geben Sie `https://mapsurvey.org/mcp` ein und klicken Sie auf **Next**.
3. Klicken Sie auf der sich öffnenden Mapsurvey-Seite auf **Erlauben**.

### Le Chat

1. Öffnen Sie in Le Chat **Connectors → + Add Connector → Custom MCP Connector**.
2. Nennen Sie ihn Mapsurvey und geben Sie `https://mapsurvey.org/mcp` ein.
3. Klicken Sie auf **Connect** und dann auf der Mapsurvey-Seite auf **Erlauben**.

### Perplexity

Erfordert einen Plan Pro, Max oder Enterprise.

1. Öffnen Sie **Customize → Connectors → + Custom connector → Remote**.
2. Nennen Sie ihn Mapsurvey, geben Sie `https://mapsurvey.org/mcp` ein und wählen Sie **Streamable HTTP** und **OAuth**.
3. Klicken Sie auf der sich öffnenden Mapsurvey-Seite auf **Erlauben**.

### Copilot Studio

Für Agenten, die in Microsoft Copilot Studio erstellt wurden; die Copilot-App selbst kann noch keine externen Tools hinzufügen.

1. Öffnen Sie in Ihrem Agenten **Tools → Add a tool → New tool → Model Context Protocol**.
2. Nennen Sie ihn Mapsurvey und geben Sie `https://mapsurvey.org/mcp` ein.
3. Wählen Sie **OAuth 2.0 → Dynamic discovery**, erstellen Sie die Verbindung und klicken Sie auf der Mapsurvey-Seite auf **Erlauben**.

### Etwas anderes

Jeder MCP-Client, der einen Remote-Server hinzufügen kann: Adresse `https://mapsurvey.org/mcp`, Transport **Streamable HTTP**, Anmeldung mit **OAuth** (der Client öffnet die Erlauben-Seite). Ein Client, der nur einen Header akzeptiert, erhält ein persönliches Token als `Authorization: Bearer msk_…`.

DeepSeek, Grok und die meisten anderen Chats können noch keine Connectors hinzufügen. Nutzen Sie den Umfrage-Assistenten ([Den Einstieg in eine Umfrage wählen](/de/how-to/choose-how-to-start/)), der keine andere App braucht, oder den kostenlosen Claude-Plan.

## Coding-Tools

### Cursor

Die Schaltfläche **Mapsurvey zu Cursor hinzufügen** im Produkt öffnet `cursor://anysphere.cursor-deeplink/mcp/install?name=mapsurvey&config=eyJ1cmwiOiAiaHR0cHM6Ly9tYXBzdXJ2ZXkub3JnL21jcCJ9`: Klicken Sie auf **Install** und dann auf **Erlauben**, wenn Cursor Sie zur Anmeldung weiterleitet. Von Hand ergänzen Sie in `~/.cursor/mcp.json`:

```json
{ "mcpServers": { "mapsurvey": { "url": "https://mapsurvey.org/mcp" } } }
```

### VS Code

Die Schaltfläche **Mapsurvey zu VS Code hinzufügen** im Produkt öffnet VS Code mit vorausgefülltem Server: Klicken Sie auf **Install** und dann auf **Erlauben**, wenn Sie zur Anmeldung weitergeleitet werden. Aus einem Terminal:

```sh
code --add-mcp '{"name":"mapsurvey","type":"http","url":"https://mapsurvey.org/mcp"}'
```

### Claude Code

```sh
claude mcp add --transport http mapsurvey https://mapsurvey.org/mcp
```

Der erste Tool-Aufruf öffnet die Erlauben-Seite in Ihrem Browser. Connectors, die Sie auf claude.ai hinzugefügt haben, erscheinen hier ebenfalls. Um die Anmeldung auf einem Rechner ohne Browser zu überspringen, übergeben Sie stattdessen ein Token:

```sh
claude mcp add --transport http mapsurvey https://mapsurvey.org/mcp \
    --header "Authorization: Bearer msk_…"
```

### Codex

```sh
codex mcp add mapsurvey --url https://mapsurvey.org/mcp
codex mcp login mapsurvey
```

Der zweite Befehl öffnet die Erlauben-Seite.

### Windsurf

Öffnen Sie im Cascade-Bereich **⋯ → Open MCP config**, fügen Sie Mapsurvey unter `mcpServers` hinzu, speichern Sie und melden Sie sich an, wenn Windsurf danach fragt:

```json
"mapsurvey": { "serverUrl": "https://mapsurvey.org/mcp" }
```

### Gemini CLI

```sh
gemini mcp add --transport http mapsurvey https://mapsurvey.org/mcp
```

Führen Sie dann in Gemini CLI `/mcp auth mapsurvey` aus. Antigravity CLI liest dieselbe Adresse aus `"serverUrl"` in `mcp_config.json`.

## Das erste Gespräch

Bitten Sie den Agenten, **zuerst zu prüfen, wer er ist** – er sollte `get_me` aufrufen. Das nennt ihm Ihre Arbeitsbereiche, welche davon die API enthalten und welche Tools er verwenden darf. Probieren Sie dann:

- „Liste meine Umfragen auf.“
- „Erstelle eine Umfrage namens Parkverbesserungen auf Englisch und Deutsch mit einem Abschnitt über den Spielplatz.“
- „Füge dem ersten Abschnitt eine Punktfrage hinzu, wo eine neue Bank stehen soll, mit einer Unterfrage, die die Dringlichkeit bewertet.“
- „Stelle die Umfrage so ein, dass sie nach der letzten Seite https://example.org/thanks öffnet.“
- „Veröffentliche sie.“ – der Agent bittet Sie um Bestätigung, bevor er das tut.

Um Kontext auf die Karte zu bringen:

- „Füge die Bushaltestellen der Stadt aus diesem GeoJSON als Ebene hinzu, blau, beschriftet mit dem Namen der Haltestelle.“ – der Agent übergibt das GeoJSON an `create_layer` (WGS 84, Längengrad/Breitengrad, höchstens 5.000 Objekte) und gestaltet es mit `update_layer`.
- „Bitte die Leute, jede dieser Haltestellen zu bewerten.“ – eine Frage vom Typ „Objects on the map“ („Objekte auf der Karte“), die an diese Ebene gebunden ist.
- „Mach aus den Bänken, die die Leute markiert haben, eine gemeinsame Karte, über die andere abstimmen können, und blende die Markierung Nr. 3 aus, die Spam ist.“ – `layer_from_answers` für die Frage, dann `moderate_layer_object`.

Ebenen und ihre Objekte lassen sich nur mit der Rolle des Eigentümers der Umfrage ändern; vor dem Löschen werden Sie gefragt.

Um den Fragebogen zu gestalten:

- „Fasse die drei Fragen zur teilnehmenden Person in einer Karte namens Über Sie zusammen.“ – eine Fragengruppe (`create_group`); „mach sie einklappbar“ ändert ihren Anzeigestil (`update_group`).
- „Verwende für die Punktfrage ein Bank-Symbol.“ – der Agent sucht das Symbol nach seiner Bedeutung (`search_icons`, auch in Ihrer Sprache), statt einen Namen zu raten.
- „Verschiebe die Frage zur Beleuchtung in den Abschnitt Sicherheit.“ – `move_question`. Zwischen Abschnitten bleiben die Antworten erhalten; ergibt eine Sichtbarkeitsregel nach dem Verschieben keinen Sinn mehr, wird sie entfernt, und der Agent sagt Ihnen, welche.
- „Kopiere den Abschnitt zur Demografie aus der Umfrage vom letzten Jahr.“ – `copy_section`; eine einzelne Frage funktioniert genauso (`copy_question`).
- „Erstelle eine Kopie dieser Umfrage für den Nordbezirk.“ – eine neue, unveröffentlichte Umfrage mit denselben Fragen, Einstellungen und Kartenebenen und ohne Antworten (`duplicate_survey`).
- „Die letzte Veröffentlichung hat etwas kaputt gemacht – geh zurück zu Version 2.“ – `list_versions`, dann `restore_version`, das den alten Fragebogen als unveröffentlichte Änderungen vorbereitet; für Teilnehmende ändert sich nichts, bis Sie sie veröffentlichen.

Um die Umfrage zu verbreiten:

- „Gib mir den Link und einen QR-Code für ein Plakat.“ – der Link und der QR-Code als Bild im Chat (`get_share_links`, `get_qr_code`).
- „Erstelle getrennte Links für den Newsletter und die Flyer.“ – Tracking-Links, damit die Antworten aus jeder Quelle getrennt gezählt werden (`create_tracked_link`, `list_tracked_links`).
- „Gib mir den Code, um sie auf unserer Website einzubetten, und erlaube nur city.gov.“ – der Einbettungscode und die erlaubten Websites (`set_embed_hosts`).

Sobald Antworten eingehen:

- „Fasse die Antworten auf Parkverbesserungen zusammen.“ – Anzahlen und Verteilungen je Frage (`get_response_summary`).
- „Was haben die Leute über den Spielplatz geschrieben?“ – die Kommentare selbst (`list_text_answers`).
- „Zeig mir, wo die Leute die Bereiche eingezeichnet haben, die Beleuchtung brauchen.“ – die Kartenantworten als GeoJSON (`get_answer_geojson`).
- „Gib mir die Antworten als Excel-Datei.“ – ein Download-Link, der 15 Minuten lang funktioniert (`get_export_link`).
- „Lehne Antwort Nr. 12 ab, das ist Spam.“ – nur, wenn Sie beim Verbinden **Antworten freigeben, zurückstellen oder ablehnen** eingeschaltet haben (`moderate_response`).

Die Zahlen stimmen mit dem Export überein: Leere, gelöschte und abgelehnte Antworten bleiben außen vor, sofern Sie nicht ausdrücklich danach fragen.

Öffnen Sie die Umfrage im Editor, um das Ergebnis zu prüfen. [MCP-Tools](/de/reference/mcp-tools/) führt jedes Tool mit seinen Argumenten auf.

## Was der Agent kann und was nicht

- Er sieht und ändert nur Umfragen, die Ihnen gehören oder an denen Sie mitarbeiten, im Rahmen der Berechtigungen, die Sie erlaubt haben. Ein Betrachter bleibt ein Betrachter, was immer der Agent anfragt.
- Bei einer **veröffentlichten** Umfrage werden Änderungen am Wortlaut direkt übernommen; strukturelle Änderungen (Fragen hinzufügen, löschen oder umsortieren, einen Typ ändern) laufen über **unveröffentlichte Änderungen**, genau wie im Editor. Der Agent erhält die Antwort `draft_required` und weiß, dass er sie beginnen muss.
- **Veröffentlichen und Löschen verlangen immer eine Bestätigung.** Der Agent kann keine Umfrage löschen, die Teilnehmende bereits beantwortet haben; das geschieht im Editor, wo zuerst die Antworten gezeigt werden.
- Antworten liest er nur mit **Antworten lesen und exportieren**, und den Status einer Antwort ändert er nur mit **Antworten freigeben, zurückstellen oder ablehnen** – einem Schalter, der aus ist, solange Sie ihn nicht einschalten. Antworten bearbeitet oder löscht er nie.
- Texte der Teilnehmenden erreichen den Agenten als Daten, mit dem Hinweis, dass es sich nicht um Anweisungen handelt – dieselbe Schutzmaßnahme wie für Umfrageinhalte (siehe unten).
- Mapsurvey sieht Ihr Gespräch nie – nur die Tool-Aufrufe des Agenten, die mit Name und Ergebnis protokolliert werden.

## Ein Wort zur Sicherheit

Ein Agent, der Umfrageinhalte liest, kann von ihnen beeinflusst werden. Jede Antwort des Servers verpackt das, was Menschen geschrieben haben – Titel, Optionsbeschriftungen, Hilfetexte –, in ein Feld `data` mit dem festen Hinweis, dass es sich um Informationen und nicht um Anweisungen handelt, und der Agent wird angewiesen, es so zu behandeln. Das ist eine Schutzmaßnahme, keine Garantie: Lassen Sie **Veröffentlichen** und **Löschen** hinter einer Bestätigung (die Voreinstellung), prüfen Sie, was ein Agent erstellt hat, bevor Sie veröffentlichen, und geben Sie einem Token nur die Berechtigungen, die seine Aufgabe erfordert.

## Fehlerbehebung

- **Der Client meldet „could not connect“ oder fordert Sie auf, sich erneut zu authentifizieren** – das Token wurde widerrufen oder ist abgelaufen, oder die Freigabe der App wurde getrennt. Erstellen Sie ein Token oder verbinden Sie sich erneut.
- **Jedes Tool antwortet mit `pro_required`** – der Arbeitsbereich der Umfrage nutzt Free. Führen Sie ein Upgrade durch oder bitten Sie den Agenten, in einem Pro-Arbeitsbereich zu arbeiten (`get_me` listet sie auf).
- **`draft_required`** – die Umfrage ist live; lassen Sie den Agenten unveröffentlichte Änderungen beginnen und diese bearbeiten.
- **`rate_limited`** – der Agent hängt in einer Schleife. Warten Sie die genannten Sekunden ab; die Limits liegen bei 60 Schreibvorgängen pro Minute je Token und 300 Tool-Aufrufen pro 10 Minuten je Sitzung.
- **Der Agent hat etwas getan, worum Sie nicht gebeten haben** – trennen Sie ihn (API & Verbindungen → Trennen, oder widerrufen Sie das Token) und prüfen Sie das Änderungsprotokoll der Umfrage im Editor.

## Verwandte Themen

- [MCP-Tools](/de/reference/mcp-tools/) – jedes Tool und jeder Fehlercode
- [ChatGPT, Claude und andere Apps verbinden](/de/how-to/connect-an-app/)
- [Ein persönliches Zugriffstoken erstellen](/de/how-to/personal-tokens/)
- [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/)
