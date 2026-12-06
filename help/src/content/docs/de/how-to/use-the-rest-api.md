---
title: Die REST-API nutzen
description: Erstellen, veröffentlichen und lesen Sie Umfragen aus einem Skript, einer GIS-Pipeline oder Ihrem eigenen Werkzeug – Ihre ersten Aufrufe mit curl und Python, wie Live-Umfragen und Fehler funktionieren, und ein Hinweis zu QGIS.
sidebar:
  order: 15
---

Die REST-API erledigt über HTTP, was Sie im Editor tun: eine Umfrage erstellen, Abschnitte und Fragen hinzufügen, sie veröffentlichen und ihre Antworten lesen oder exportieren. Nutzen Sie sie aus einem Skript, einer Berichts-Pipeline, einem QGIS-Workflow oder Ihrer eigenen App.

**Die API ist eine Pro-Funktion.** Aufrufe für eine Umfrage setzen voraus, dass der Arbeitsbereich, dem sie gehört, Pro nutzt; überall sonst antworten sie mit `pro_required`. Siehe [Tarife und Abrechnung](/de/reference/plans-and-billing/). Jeder Endpunkt und jedes Feld ist in der [REST-API-Referenz](/de/reference/api/) aufgeführt.

## Bevor Sie beginnen

1. [Erstellen Sie ein persönliches Zugriffstoken](/de/how-to/personal-tokens/) für die **REST-API**. Lassen Sie **Veröffentlichen** und **Löschen** ausgeschaltet, sofern Ihr Werkzeug das nicht tun muss.
2. Bewahren Sie das Token in einer Umgebungsvariable auf, nicht in Ihrem Code:

```bash
export MAPSURVEY_TOKEN=msk_…
```

## Ihre ersten Aufrufe

Prüfen Sie, was das Token erreicht – Ihre Arbeitsbereiche, deren Tarife und ob die API verfügbar ist:

```bash
curl -H "Authorization: Bearer $MAPSURVEY_TOKEN" https://mapsurvey.org/api/v1/me
```

Erstellen Sie eine Umfrage, fügen Sie ihrem ersten Abschnitt eine Frage hinzu und veröffentlichen Sie sie:

```bash
API=https://mapsurvey.org/api/v1
AUTH="Authorization: Bearer $MAPSURVEY_TOKEN"

# 1. A new survey (name the workspace by its slug if you belong to several)
curl -s -X POST $API/surveys -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"name": "Park improvements", "workspace": "my-team"}'
# → {"uuid": "…", "sections": [123], "status": "draft", …}

# 2. A point question in section 123
curl -s -X POST $API/surveys/<uuid>/sections/123/questions -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"name": "Where would you add a bench?", "input_type": "point", "required": true}'

# 3. Publish (needs the surveys:publish permission)
curl -s -X POST $API/surveys/<uuid>/publish -H "$AUTH" -H "Content-Type: application/json" -d '{}'
# → {"status": "published", "review": null, "url": "https://mapsurvey.org/surveys/<uuid>/"}
```

Dasselbe in Python, wobei die Antworten Seite für Seite gelesen werden:

```python
import os, requests

API = "https://mapsurvey.org/api/v1"
session = requests.Session()
session.headers["Authorization"] = f"Bearer {os.environ['MAPSURVEY_TOKEN']}"

def responses(survey_uuid):
    cursor = None
    while True:
        page = session.get(f"{API}/surveys/{survey_uuid}/responses",
                           params={"limit": 200, "cursor": cursor}).json()
        yield from page["items"]
        cursor = page["next_cursor"]
        if not cursor:
            break

for r in responses("<uuid>"):
    print(r["number"], [a["question"] for a in r["answers"]])
```

## Eine Live-Umfrage bearbeiten

Eine veröffentlichte Umfrage übernimmt Änderungen am **Wortlaut** direkt – Fragennamen, Hilfetexte, Übersetzungen, neue Optionen –, genau wie im Editor. Eine Änderung der **Struktur** – Abschnitte und Fragen hinzufügen, löschen oder umsortieren, den Typ einer Frage ändern, eine Option entfernen, die bereits gewählt wurde, eine Sichtbarkeitsregel – wird mit `409 draft_required` abgelehnt, weil sie die Umfrage unter den Menschen verändern würde, die sie gerade beantworten.

Nehmen Sie diese Änderungen als unveröffentlichte Änderungen vor und veröffentlichen Sie sie dann:

```bash
curl -s -X POST $API/surveys/<uuid>/draft -H "$AUTH"           # → {"uuid": "<draft uuid>", …}
# … edit <draft uuid> like any draft survey …
curl -s -X POST $API/surveys/<uuid>/draft/publish -H "$AUTH" -H "Content-Type: application/json" -d '{}'
```

Teilnehmende behalten die Live-Umfrage, bis Sie veröffentlichen. Was als Struktur zählt, steht unter [Eine veröffentlichte Umfrage bearbeiten](/de/how-to/edit-a-published-survey/).

## Fehler

Jeder Fehler hat die Form `{"error": "<code>", "detail": "<text>"}`. Verzweigen Sie anhand von `error`, nie anhand von `detail`. Die Fehler, denen Sie zuerst begegnen:

- `pro_required` – der Arbeitsbereich der Umfrage nutzt nicht Pro; `upgrade_url` ist seine Abrechnungsseite.
- `scope_missing` – dem Token fehlt eine Berechtigung; erstellen Sie eines, das sie hat.
- `validation` – `fields` nennt, welches Feld falsch ist und warum. Ein Feld, das die API nicht kennt, wird namentlich abgelehnt, sodass ein Tippfehler nie unbemerkt durchgeht.
- `answers_at_risk` – ein Löschvorgang würde Antworten entfernen; wiederholen Sie ihn mit `acknowledge_answer_loss=true`, sobald Sie es wirklich so meinen.
- `rate_limited` – warten Sie die in `Retry-After` genannten Sekunden ab.

Die vollständige Liste steht in der [Referenz](/de/reference/api/#errors).

## Daten exportieren

`GET /surveys/<uuid>/export?format=gpkg` liefert dieselbe Datei wie **Export data** („Daten exportieren“) auf der Seite „Antworten“: `zip` (GeoJSON + CSV), `xlsx`, `csv`, `gpkg`, `shp` oder `kml`; ergänzen Sie `files=true` für hochgeladene Fotos und Dokumente. Was jedes Format enthält, steht unter [Antworten exportieren](/de/how-to/export-responses/).

## Ein Hinweis zu QGIS

Der schnellste Weg nach QGIS ist der GeoPackage-Export: Laden Sie `/surveys/<uuid>/export?format=gpkg` mit Ihrem Token herunter (mit einem Schnipsel in der Python-Konsole oder nach dem Herunterladen über **Layer → Add Layer → Add Vector Layer**) und öffnen Sie die Datei – eine Ebene je Kartenfrage, mit den Antworten auf die Unterfragen als Attribute. Referenzebenen kommen von `/surveys/<uuid>/layers/<id>/geojson`.

## Limits

600 Lesevorgänge und 60 Schreibvorgänge pro Minute je Token, 5.000 Aufrufe pro Tag sowie Tagesobergrenzen für das Erstellen (50) und Löschen (20) von Umfragen, für das Importieren (20) und das Exportieren (100). Die API sendet keine Cookies und antwortet jedem Origin, sodass eine Browser-App sie direkt aufrufen kann – halten Sie das Token aus öffentlichen Seiten heraus.
