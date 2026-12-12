"""Plain-text facts for AI agents: `/llms.txt` and `/pricing.md` (change ai-readability, #837).

Assistants describe Mapsurvey from our own pages first; these two files give them the facts without
rendering a page. Everything that can drift comes from a registry: prices from `survey/plans.py`,
the landing pages from `SEO_LANDINGS`, Pro-only features from `billing.features`, the free-plan
limit from settings. What is written here by hand must stay true in production — the same rule as
`/terms/` and `/trust/`: no EU-hosting claim, no price figure for another vendor
(`AgentReadableSiteTest` checks both).

English only: the marketing locales translate the same facts.
"""
from django.conf import settings
from django.urls import reverse
from django.utils import translation

from billing.features import FEATURES, PLAN_PRO

from . import brand, plans
from .help_links import HELP_LINKS
from .seo_landings import SEO_LANDINGS

SUMMARY = (
    "Mapsurvey is a hosted, open-source (AGPLv3) platform for map-based surveys and participatory "
    "mapping: respondents mark places, draw routes and outline areas on a map, alongside ordinary "
    "survey questions, on a phone or a computer and without creating an account. Cities, planning "
    "consultancies, researchers and NGOs use it for public consultation, community engagement and "
    "PPGIS studies."
)

FACTS = (
    "Map questions: points, lines, polygons, a spray-paint area, and questions about objects of a "
    "reference layer (rate or comment on proposed sites); follow-up questions open in a pop-up on "
    "each drawn feature.",
    "Ordinary questions: choice, multiple choice, icon grids, text, number, rating, range, date, "
    "image upload, with conditional visibility and question groups.",
    "Surveys in many languages, with a translation table and CSV import/export of translations.",
    "Reference layers (GeoJSON) drawn under the answers; map styles; a study area per survey.",
    "Results: a Responses workspace with a map, tables and charts; a public results page with "
    "k-anonymity masking; reports as a page, a PDF or an embed.",
    "Export: GeoJSON, CSV, Excel (XLSX), GeoPackage, Shapefile and KML, plus a ZIP with uploaded files.",
    "Distribution: a public link, QR codes, an embed snippet for another website, tracked links "
    "per channel, and an operator form to enter paper or interview answers.",
    "An AI survey wizard drafts a survey from a short brief (optional; responses are never sent to "
    "an AI provider).",
    "Programmatic access on every plan: a REST API (OpenAPI document at /api/v1/openapi.json) and "
    "an MCP server at /mcp for AI agents, with OAuth or personal access tokens.",
    "Hosting: the hosted service runs in the United States (Render, Oregon region). EU data "
    "residency is available by self-hosting the AGPLv3 code on your own infrastructure.",
    "Open source: the whole platform is AGPLv3 and can be self-hosted at no licence cost.",
)


def _pro_only_features():
    with translation.override("en"):
        return [str(f.label) for f in FEATURES.values() if f.plans == frozenset({PLAN_PRO})]


def plan_sections():
    """The three plans as (name, price line, terms) in card order, from `survey/plans.py`."""
    usd = plans.usd
    limit = settings.FREE_RESPONSE_LIMIT
    pro_terms = [
        "Per workspace, any number of members. No per-seat or per-response fees.",
        "Every response of every survey to see and export.",
        *_pro_only_features(),
        "Card or PayPal; the yearly plan can also be paid by bank transfer or purchase order.",
        "Academic work: Pro is free under the academic programme. Non-profits: price by agreement.",
    ]
    return [
        ("Free", f"{usd(plans.FREE)} forever", [
            "Every feature, no limit on surveys or members, and collection never stops.",
            f"You see and export the first {limit} responses of each survey.",
        ]),
        ("Pro", f"{usd(plans.PRO_MONTHLY)} per month, or {usd(plans.PRO_YEARLY)} per year "
                f"({plans.CURRENCY})", pro_terms),
        ("Project", f"from {usd(plans.PROJECT_FROM)} per project", [
            "Everything in Pro, run together with the Mapsurvey team: the proposal and a demo "
            "built from your tender, the survey built with you, help reaching respondents, "
            "analysis and the final report.",
            "One project, one workspace; the invoice names the project. At the end the workspace "
            "and its data go to your client.",
            "Sold after a conversation, no checkout.",
        ]),
    ]


def _links(base):
    def url(name):
        return base + reverse(name)

    core = [
        ("Pricing", url("pricing"), "Free, Pro and Project plans"),
        ("Pricing (Markdown)", base + "/pricing.md", "the plans as plain text"),
        ("Customer stories", url("stories_index"), "projects run on Mapsurvey"),
        ("Project service", url("services"), "running an engagement with the Mapsurvey team"),
        ("Trust and data", url("trust_page"), "hosting, sub-processors, data ownership, security"),
        ("Terms of use", url("terms_page"), None),
    ]
    notes = {"participatory_mapping_tools": "market guide: vendors compared on published, dated facts"}
    landings = [
        (landing.breadcrumbs[-1].name, base + landing.path, notes.get(landing.key))
        for landing in SEO_LANDINGS
    ]
    docs = []
    help_base = getattr(settings, "HELP_SITE_URL", "")
    if help_base:
        docs = [
            ("Help centre", f"{help_base}/{HELP_LINKS['help_home']}", None),
            ("Plans and billing", f"{help_base}/{HELP_LINKS['pro']}", None),
            ("Export responses", f"{help_base}/{HELP_LINKS['export']}", None),
            ("Use the REST API", f"{help_base}/{HELP_LINKS['rest_api']}", None),
            ("Use the MCP server", f"{help_base}/{HELP_LINKS['mcp']}", None),
        ]
    docs.append(("OpenAPI document", base + "/api/v1/openapi.json", None))
    repo = getattr(settings, "GITHUB_REPO_URL", "")
    if repo:
        docs.append(("Source code (AGPLv3)", repo, None))
    return core, landings, docs


def _link_lines(items):
    return [f"- [{title}]({href})" + (f": {note}" if note else "") for title, href, note in items]


def llms_txt(base):
    """`/llms.txt` in the llmstxt.org layout; `base` is the site origin without a trailing slash."""
    core, landings, docs = _links(base)
    lines = [f"# {brand.NAME}", "", f"> {SUMMARY}", "", "## Facts", ""]
    lines += [f"- {fact}" for fact in FACTS]
    lines += ["", "## Plans", ""]
    for name, price, terms in plan_sections():
        lines.append(f"- {name}: {price}. " + " ".join(terms[:2]))
    lines += ["", "## Key pages", ""] + _link_lines(core)
    lines += ["", "## Use cases and comparisons", ""] + _link_lines(landings)
    lines += ["", "## Docs", ""] + _link_lines(docs)
    return "\n".join(lines) + "\n"


def pricing_md(base):
    """`/pricing.md`: one section per plan, for agents comparing prices."""
    lines = [f"# Pricing — {brand.NAME}", "",
             f"Prices in {plans.CURRENCY}. Full page: {base}{reverse('pricing')}", ""]
    for name, price, terms in plan_sections():
        lines += [f"## {name}", "", f"- Price: {price}"] + [f"- {t}" for t in terms] + [""]
    return "\n".join(lines)
