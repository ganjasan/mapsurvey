"""Links from the product into the help centre (openspec: help-site, #298).

One registry, so a page on help.mapsurvey.org can be renamed without leaving a dead
link behind: `HelpLinksTest` asserts that every path here exists as a page under
`help/src/content/docs/`, and templates build help URLs only through `HELP_URL`
(the `help_site` context processor), never by hand.

Paths are relative to `settings.HELP_SITE_URL` and end with a slash, matching the
site's `trailingSlash: 'always'`. An empty `HELP_SITE_URL` (a self-hosted instance
without a mirror) turns every link off: `HELP_URL` is then empty and templates
render nothing.
"""
from django.conf import settings

HELP_LINKS = {
    'help_home': '',
    'start_here': 'start-here/',
    'ways_to_start': 'how-to/choose-how-to-start/',
    'reference_layers': 'how-to/add-a-reference-layer/',
    # The study area (change map-layers-study-area, #303).
    'study_area': 'how-to/set-the-study-area/',
    'embedding': 'how-to/embed-a-survey/',
    'export': 'how-to/export-responses/',
    'pro': 'reference/plans-and-billing/',
    'free_plan_limit': 'reference/free-plan-limit/',
    'rest_api': 'how-to/use-the-rest-api/',
    # The MCP server (change mcp-server, #306): the set-up guide, the generated
    # tool reference, and the OAuth connectors page that waited for it.
    'mcp': 'how-to/use-the-mcp-server/',
    'mcp_tools': 'reference/mcp-tools/',
    'connected_apps': 'how-to/connect-an-app/',
    # The Translations tab (change translation-table).
    'translate': 'how-to/translate-a-survey/',
    'survey_period': 'how-to/set-a-survey-period/',
    # The operator entry form (change operator-entry, #355).
    'operator_entry': 'how-to/enter-responses-for-others/',
    # The printable paper form (change printable-form, #489).
    'print_form': 'how-to/print-a-paper-form/',
    # Filled forms back in from photos (change paper-photo-entry, #495).
    'paper_photos': 'how-to/enter-paper-forms-from-photos/',
    # The map style library (change map-styles-library, #542).
    'map_styles': 'how-to/map-styles/',
    'sites': 'how-to/sites/',
    # The Data catalogue (change data-catalogue, #667).
    'data': 'how-to/data/',
    # Budget questions (change budget-question, #447).
    'budget': 'how-to/budget-questions/',
    # Reports (epic #712).
    'reports': 'how-to/share-results-publicly/',
    'faq': 'faq/',
}


# Locales the help centre is translated into (help/astro.config.mjs `locales`, content in
# help/src/content/docs/<code>/). English is the root locale and has no prefix. A page that
# is not translated yet still answers under the prefix, with English text and Starlight's
# "not translated" notice, so every registry path is safe to prefix.
HELP_LOCALES = ('de',)


def help_locale_prefix():
    """`'de/'` when the active language has a help-centre locale, else `''`."""
    from django.utils import translation
    language = (translation.get_language() or '').split('-')[0]
    return f'{language}/' if language in HELP_LOCALES else ''


def help_site_url():
    return (getattr(settings, 'HELP_SITE_URL', '') or '').rstrip('/')


def help_urls():
    """{key: absolute URL} for every registry entry, or {} when the help site is off.

    The URLs follow the active language: a creator working in German lands on the German
    page (`/de/how-to/…`), everyone else on the English one.
    """
    base = help_site_url()
    if not base:
        return {}
    prefix = help_locale_prefix()
    return {key: f'{base}/{prefix}{path}' for key, path in HELP_LINKS.items()}
