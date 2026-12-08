"""Language versions of the marketing site (changes ru-landing-hreflang, german-landing-and-help).

ONE table says which page exists in which language; the hreflang set in `<head>`, the navbar
switcher, the footer links, `sitemap.xml` and `robots.txt` are all drawn from it.

- The homepage has a view and a route per language (`/`, `/de/`, `/ru/`).
- Every other translated page is served by ONE route, `/<code>/<english path>` ->
  `views.translated_page`, which resolves the English URL, runs its view under the language
  and rewrites the page's internal links to their own language version. A page becomes
  German by adding its URL name to `TRANSLATED_PAGES['de']` and translating its strings
  (`MarketingCatalogTest` fails on a string left in English) -- no new view, route or template.

Each version is a URL of its own rather than `i18n_patterns` or `Accept-Language`: crawlers
send no language header and keep no cookie, and the editor's language must never come from
the URL. A page without a version in a language stays English and renders in English whatever
the browser asks for (`base_landing.html` pins the language to `page_lang`).

Content has versions per OBJECT, not per route (`CONTENT_PAGES`): a blog article is German
when `survey/blog/de/<file>` exists, a customer story when its row carries a `de` translation
(`Story.translations`, installed by `seed_story` from `story.de.json` + `body.de.html`). One
without a translation has no German URL -- the German index lists it in English and links to
its English page. `/de/terms/` is a convenience translation that says the English text applies.

Not translated on purpose: the changelog and the RSS feeds.
"""
from collections import namedtuple
from functools import lru_cache

# `label` is the language's own name, never translated: a German reader on an English page
# must recognise "Deutsch". `short` is the navbar switcher's button.
HomeLocale = namedtuple('HomeLocale', 'code path label short')

HOME_LOCALES = (
    HomeLocale('en', '/', 'English', 'EN'),
    HomeLocale('de', '/de/', 'Deutsch', 'DE'),
    HomeLocale('ru', '/ru/', 'Русский', 'RU'),
)

# The version search engines offer to everyone else (hreflang x-default).
DEFAULT_HOME = HOME_LOCALES[0]

# URL names of the pages (beyond the homepage) that exist in each language.
TRANSLATED_PAGES = {
    'de': (
        'for_planners', 'for_government', 'for_researchers', 'for_educators', 'for_consultants',
        'community_engagement_platform', 'citizen_engagement_platform',
        'public_consultation_software', 'civic_engagement', 'participatory_budgeting',
        'participatory_mapping_tools', 'maptionnaire_alternative',
        'social_pinpoint_alternative', 'metroquest_alternative',
        # Change uk-alternatives (#809, #598).
        'senf_alternative', 'engagementhq_alternative', 'commonplace_alternative',
        'citizen_space_alternative',
        'pricing', 'pro_early_access', 'services', 'trust_page',
        'demo_request', 'demo_request_details', 'demo_request_done',
        'terms_page', 'blog_index', 'stories_index',
    ),
}

# URL names whose pages are translated one object at a time; the route takes a `slug`.
CONTENT_PAGES = frozenset({'blog_post', 'story_detail'})

# Pages of a translated flow that take URL arguments or are a step after a form: served in the
# language, but not advertised (no hreflang, not in the sitemap) -- same as their English twins.
UNLISTED_PAGES = frozenset({'demo_request_details', 'demo_request_done'})


def home_locale(code):
    return next(loc for loc in HOME_LOCALES if loc.code == code)


def label(code):
    return home_locale(code).label


def content_slugs(code, url_name):
    """Slugs of the published articles / stories that have a version in `code`."""
    if url_name == 'blog_post':
        from . import blog
        return blog.translated_slugs(code)
    if url_name == 'story_detail':
        from .models import Story
        return frozenset(Story.objects.filter(is_published=True, translations__has_key=code)
                         .values_list('slug', flat=True))
    return frozenset()


def has_version(code, url_name, kwargs=None):
    """Whether the page `url_name` (with its route arguments) exists in `code`."""
    if url_name in CONTENT_PAGES:
        if code not in TRANSLATED_PAGES:
            return False
        return (kwargs or {}).get('slug') in content_slugs(code, url_name)
    return url_name in TRANSLATED_PAGES.get(code, ())


def page_codes(url_name, kwargs=None):
    """Languages a page exists in besides English, in switcher order."""
    return [code for code in TRANSLATED_PAGES if has_version(code, url_name, kwargs)]


@lru_cache(maxsize=None)
def listed_paths(code):
    """English paths of the argument-free pages translated into `code` (homepage excluded)."""
    from django.urls import reverse
    return tuple(reverse(name) for name in TRANSLATED_PAGES.get(code, ())
                 if name not in UNLISTED_PAGES)


def alternates(english_path, url_name, kwargs=None):
    """[(hreflang, path)] for a page, or [] when it has no version to advertise.

    `english_path` is the page's English URL. The homepage lists every HOME_LOCALES entry;
    a translated page lists English plus its languages; an English-only page lists itself.
    x-default is always the English version.
    """
    if url_name in UNLISTED_PAGES:
        return []
    if english_path == DEFAULT_HOME.path:
        versions = [(loc.code, loc.path) for loc in HOME_LOCALES]
    else:
        versions = [('en', english_path)]
        versions += [(code, f'/{code}{english_path}') for code in page_codes(url_name, kwargs)]
    return versions + [('x-default', english_path)]
