<p align="center">
  <img src="docs/images/mapsurvey_icon.png" alt="Mapsurvey" width="120">
  <h1 align="center">Mapsurvey</h1>
  <p align="center">
    Open source geospatial survey platform for cities and communities
    <br /><br />
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-AGPLv3-blue.svg" alt="License"></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.12+-green.svg" alt="Python"></a>
    <a href="https://www.djangoproject.com/"><img src="https://img.shields.io/badge/django-5.2-green.svg" alt="Django"></a>
    <a href="https://postgis.net/"><img src="https://img.shields.io/badge/PostGIS-enabled-blue.svg" alt="PostGIS"></a>
    <br /><br />
    <a href="https://mapsurvey.org"><strong>Cloud version &rarr;</strong></a>
    &nbsp;&middot;&nbsp;
    <a href="docs/OVERVIEW.md">Documentation</a>
    &nbsp;&middot;&nbsp;
    <a href="https://mapsurvey.org">Landing page</a>
  </p>
</p>

<br />

![Mapsurvey Editor](docs/images/editor.png)

Mapsurvey is a self-hostable platform for creating location-based surveys with interactive maps. Collect points, lines, and polygons from respondents alongside traditional survey questions. Built for urban planners, researchers, and civic tech teams who need spatial data from communities.

**Don't want to self-host?** Use [mapsurvey.org](https://mapsurvey.org) — the hosted service, with a Free plan that has every feature. [Pricing](https://mapsurvey.org/pricing/) · [Facts for AI agents](https://mapsurvey.org/llms.txt)

## Features

- **13 question types** — text, number, choice, multichoice, range, rating, datetime, point, line, polygon, image, and more
- **Interactive map input** — respondents draw points, lines, and polygons on a Leaflet map with Mapbox basemaps
- **Visual survey editor** — WYSIWYG drag-and-drop editor with live preview (HTMX + SortableJS, no SPA)
- **Multi-language surveys** — full i18n support for questions, sections, choices, and thank-you pages
- **Conditional sub-questions** — hierarchical questions with parent-child relationships
- **Data export** — GeoJSON, CSV, Excel, GeoPackage, Shapefile or KML, with uploaded files as a ZIP
- **Survey import/export** — share survey structure between instances via JSON
- **Mobile-friendly** — responsive forms with crosshair mode for touch-friendly point placement
- **Session tracking** — progress indicator, back-navigation with answer preservation
- **Self-hostable** — run on your own infrastructure with Docker and PostGIS

![Survey with map input](docs/images/survey.png)

## Quick Start

### Docker (production)

Check the [minimum VPS requirements](#minimum-vps-requirements) before you start.

```bash
git clone https://github.com/ganjasan/mapsurvey.git
cd mapsurvey
cp .env.example .env  # edit as needed
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000). An admin user is created automatically from the env vars (`admin` / `adminadmin` by default).

### Minimum VPS requirements

These figures are for one machine that runs the Compose stack in `docker-compose.yml`: PostGIS, the web app, Redis, and the Celery worker. They are recommendations drawn from this repository, not measured VPS benchmarks.

| Resource | Recommendation |
|----------|----------------|
| CPU | 2 vCPU |
| RAM | 8 GB |
| Disk | 20 GB free, plus room for survey uploads and database growth |
| Software | Git, Docker Engine, and Docker Compose (`docker compose`) |

Python, PostGIS, Redis, and GDAL come from the container images. With `USE_S3` unset, uploads stay on the server disk.

### Local development

Requires Python 3.12+, PostgreSQL with PostGIS, and GDAL/PROJ system libraries.

```bash
git clone https://github.com/ganjasan/mapsurvey.git
cd mapsurvey

# One command does it all: starts PostGIS, runs migrations, launches dev server
./run_dev.sh

# Or with a clean database reset:
./run_dev.sh --clean
```

This will:
1. Start a PostGIS container via Docker
2. Run database migrations
3. Create a superuser (with `--clean`)
4. Start the Django dev server at [http://localhost:8000](http://localhost:8000)

## Architecture

```
Django 5.2 + GeoDjango + PostGIS
├── Survey engine      — dynamic form generation, session management
├── Visual editor      — HTMX + SortableJS, 3-column layout
├── Data export        — GeoJSON, CSV, Excel, GeoPackage, Shapefile, KML
├── Import/export      — survey structure as JSON (ZIP)
└── Leaflet widgets    — custom draw tools for point/line/polygon input
```

### Data model

```
Organization
└── SurveyHeader (definition + UUID + translations)
    ├── SurveySection (ordered groups with map center/zoom)
    │   └── Question (13 types, inline JSON choices, sub-questions)
    └── SurveySession (respondent attempt)
        └── Answer (text, numeric, geometry, selected choices)
```

### URL structure

| Path | Description |
|------|-------------|
| `/editor/` | Dashboard for authenticated users |
| `/editor/surveys/<uuid>/` | Visual survey editor |
| `/surveys/<slug>/` | Public survey entry (accepts UUID or name) |
| `/surveys/<slug>/<section>/` | Survey section form |
| `/surveys/<slug>/download` | Export responses as ZIP |
| `/admin/` | Django admin |
| `/robots.txt` | Search engine directives |
| `/sitemap.xml` | Sitemap for public surveys |

## Management Commands

```bash
# Export a survey by name or UUID (structure, data, or both)
python manage.py export_survey <name_or_uuid> --mode=structure
python manage.py export_survey <name_or_uuid> --mode=data
python manage.py export_survey <name_or_uuid> --mode=full --output survey.zip

# Import a survey from ZIP
python manage.py import_survey path/to/survey.zip
```

## Configuration

Mapsurvey is configured via environment variables:

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes | Django secret key |
| `DEBUG` | No | `1` for development, `0` for production |
| `DJANGO_ALLOWED_HOSTS` | Yes | Space-separated hostnames |
| `SQL_ENGINE` | Yes | `django.contrib.gis.db.backends.postgis` |
| `SQL_DATABASE` | Yes | Database name |
| `SQL_USER` | Yes | Database user |
| `SQL_PASSWORD` | Yes | Database password |
| `SQL_HOST` | Yes | Database host |
| `SQL_PORT` | Yes | Database port |
| `DATABASE_URL` | No | Alternative to `SQL_*` vars (for PaaS like Render) |
| `MAPBOX_ACCESS_TOKEN` | No | Mapbox token for basemaps |
| `USE_S3` | No | Set to `TRUE` for S3 media storage |
| `AWS_ACCESS_KEY_ID` | No | S3 credentials |
| `AWS_SECRET_ACCESS_KEY` | No | S3 credentials |
| `AWS_STORAGE_BUCKET_NAME` | No | S3 bucket name |

## Testing

```bash
# Start PostGIS (tests use a separate test_mapsurvey database)
docker compose up -d db

# Run tests
./run_tests.sh survey -v2
```

## Comparison

How Mapsurvey compares with Maptionnaire, Social Pinpoint, MetroQuest and other participatory
mapping tools, on published and dated facts: the
[participatory mapping tools market guide](https://mapsurvey.org/participatory-mapping-tools/).

## Cloud

![Mapsurvey Landing Page](docs/images/landing.png)

For teams that don't want to manage infrastructure, [mapsurvey.org](https://mapsurvey.org) runs the
same code as a hosted service:

- **Free** — every feature, no limit on surveys or members; the first 50 responses of each survey
  to see and export
- **Pro** — every response, per workspace, any number of members
- **Project** — an engagement run together with the Mapsurvey team, priced per project

Prices: [mapsurvey.org/pricing](https://mapsurvey.org/pricing/). The hosted service runs in the
United States (Render, Oregon); for EU data residency, self-host this repository.

## Connect Claude, ChatGPT and other assistants

The hosted cloud at [mapsurvey.org](https://mapsurvey.org) exposes a remote MCP server at:

```
https://mapsurvey.org/mcp
```

Transport is Streamable HTTP. Sign in with OAuth in the assistant, or send a personal access token as `Authorization: Bearer msk_…` for headless clients.

**MCP is a Pro feature** on the cloud: you can connect on any plan, but tools answer `pro_required` until the workspace that owns the survey is on Pro.

- **Claude** (web, desktop, mobile): open [Add the Mapsurvey connector](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mapsurvey&connectorUrl=https%3A%2F%2Fmapsurvey.org%2Fmcp), press **Add**, then **Connect** and **Allow**.
- **ChatGPT** (paid plan, on a computer): **Plugins → Add → Add custom MCP server**, name it Mapsurvey, enter `https://mapsurvey.org/mcp`, choose **OAuth**, then **Create** and **Connect**. In a chat, mention **@Mapsurvey**.

Step-by-step for Gemini, Le Chat, Perplexity, Cursor, VS Code, Claude Code, Codex and others: [Use the MCP server](https://help.mapsurvey.org/how-to/use-the-mcp-server/). Self-hosters can point the same clients at their own origin + `/mcp`.

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and guidelines.
Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
For a functional and architectural overview, read [docs/OVERVIEW.md](docs/OVERVIEW.md).

```bash
# Fork, clone, and set up dev environment
git clone https://github.com/<your-fork>/mapsurvey.git
cd mapsurvey
./run_dev.sh --clean
./run_tests.sh survey -v2  # make sure tests pass
```

## Security

To report a vulnerability, see [SECURITY.md](SECURITY.md).

## License & ownership

Copyright © 2021–2026 Artem Koniukhov (sole proprietor, Kyrgyz Republic).

Mapsurvey is free software, licensed under the
[GNU Affero General Public License v3.0](LICENSE) (AGPLv3). The project owner holds the
copyright in the Mapsurvey source code; contributions are accepted under the same licence
(see [CONTRIBUTING.md](CONTRIBUTING.md)). Third-party libraries keep their own licences.

The name "Mapsurvey" and the Mapsurvey logo identify the project and the hosted service at
mapsurvey.org, both operated by Artem Koniukhov. You may run, modify and redistribute the
software under the AGPLv3; please do not present a modified fork as the official Mapsurvey
service.

Data collected with Mapsurvey belongs to the survey creator, not to the project.
Contact: konuchovartem@mapsurvey.org

This means you can freely self-host, modify, and contribute. If you run a modified version as a network service, you must share your changes under the same license. For commercial cloud licensing, contact us at [mapsurvey.org](https://mapsurvey.org).
