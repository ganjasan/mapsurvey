"""Tests for the `landing-page-localization` capability (openspec/specs/landing-page-localization/spec.md).

Moved from survey/tests.py by #273; classes are unchanged.
"""
from django.test import TestCase, Client, override_settings
from django.contrib.auth.models import User
import ast
import dataclasses
import gettext as gettext_module
import json
import pathlib
import re


_APP = pathlib.Path(__file__).resolve().parent.parent


def _template_msgids(name):
    """Catalog keys of everything a template hands to gettext, read from its COMPILED nodes.

    Not a regex over the source: Django's extractor output quotes a msgid differently when it
    holds an apostrophe, escapes inner double quotes, and a `{% trans … context … %}` string
    lives under `context\x04msgid` -- three ways a pattern silently skips a sentence that
    then stays English. The nodes carry exactly what is looked up at render time.
    """
    from django.template.loader import get_template
    from django.templatetags.i18n import BlockTranslateNode, TranslateNode
    from django.utils.translation import trim_whitespace

    def key(node, msgid):
        mc = node.message_context
        context = getattr(mc.var, 'literal', mc.var) if mc is not None else None
        return f'{context}\x04{msgid}' if isinstance(context, str) else msgid

    found = []
    nodelist = get_template(name).template.nodelist
    for node in nodelist.get_nodes_by_type(TranslateNode):
        literal = getattr(node.filter_expression.var, 'literal', None)
        if isinstance(literal, str):          # `{% trans variable %}` has no literal
            found.append(key(node, literal))
    for node in nodelist.get_nodes_by_type(BlockTranslateNode):
        singular, _vars = node.render_token_list(node.singular)
        found.append(key(node, trim_whitespace(singular) if node.trimmed else singular))
    return found


def _compiled_catalog(code):
    with open(_APP / 'locale' / code / 'LC_MESSAGES' / 'django.mo', 'rb') as fh:
        return gettext_module.GNUTranslations(fh)._catalog


class RussianLandingHreflangTest(TestCase):
    """Russian homepage at /ru/, hreflang alternates, https sitemap (change ru-landing-hreflang, #248).

    Google dropped mapsurvey.org from brand results for Russian-interface searchers in CIS
    countries: the site declared no language beyond lang="en". These tests pin the Russian twin
    of the homepage, the hreflang graph that ties the two together, and the sitemap/robots URLs
    that used to say http:// behind the TLS proxy.
    """

    HREFLANG = re.compile(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">')
    HOME_ALTERNATES = {
        ('en', 'https://mapsurvey.org/'),
        ('de', 'https://mapsurvey.org/de/'),
        ('ru', 'https://mapsurvey.org/ru/'),
        ('x-default', 'https://mapsurvey.org/'),
    }

    def _alternates(self, response):
        return set(self.HREFLANG.findall(response.content.decode()))

    # --- the page itself -------------------------------------------------------------

    def test_ru_homepage_renders_in_russian(self):
        """
        GIVEN an anonymous visitor
        WHEN /ru/ is requested
        THEN the page is Russian: lang="ru", Content-Language ru, Russian title and hero,
             and its canonical is https://mapsurvey.org/ru/
        """
        response = Client().get('/ru/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Language'], 'ru')
        body = response.content.decode()
        self.assertIn('<html lang="ru">', body)
        self.assertIn('<title>Mapsurvey — опросы на карте', body)
        self.assertIn('Самый простой способ собирать геоданные', body)
        self.assertIn('<link rel="canonical" href="https://mapsurvey.org/ru/">', body)
        self.assertNotIn('The easiest way to collect geographic data', body)

    def test_ru_homepage_for_a_signed_in_creator(self):
        """
        GIVEN a signed-in creator
        WHEN /ru/ is requested
        THEN it renders in Russian with the dashboard link instead of the sign-up one
        """
        user = User.objects.create_user('ru_landing_creator', password='pw-12345678')
        client = Client()
        client.force_login(user)
        response = client.get('/ru/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Перейти в панель управления')

    def test_english_homepage_ignores_a_russian_browser(self):
        """
        GIVEN a visitor whose Accept-Language and language cookie are both Russian
        WHEN / is requested
        THEN the page stays English, because only /ru/ is Russian
        """
        from django.conf import settings as dj_conf
        client = Client(HTTP_ACCEPT_LANGUAGE='ru-RU,ru;q=0.9')
        client.cookies[dj_conf.LANGUAGE_COOKIE_NAME] = 'ru'
        body = client.get('/').content.decode()
        self.assertIn('<html lang="en">', body)
        self.assertIn('The easiest way to collect geographic data', body)

    def test_ru_homepage_ignores_an_english_browser(self):
        """
        GIVEN a visitor whose Accept-Language is English
        WHEN /ru/ is requested
        THEN the page is Russian anyway
        """
        body = Client(HTTP_ACCEPT_LANGUAGE='en-US,en;q=0.9').get('/ru/').content.decode()
        self.assertIn('<html lang="ru">', body)
        self.assertIn('Самый простой способ собирать геоданные', body)

    # --- hreflang --------------------------------------------------------------------

    def test_homepage_pair_declares_reciprocal_alternates(self):
        """
        GIVEN the English and the Russian homepage
        WHEN each is rendered
        THEN every language version carries exactly the same en / de / ru / x-default alternates
        """
        client = Client()
        for path in ('/', '/de/', '/ru/'):
            with self.subTest(path=path):
                self.assertEqual(self._alternates(client.get(path)), self.HOME_ALTERNATES)

    def test_english_only_page_declares_itself_as_english_and_default(self):
        """
        GIVEN a marketing page that exists only in English
        WHEN /changelog/ is rendered
        THEN it declares en and x-default pointing at itself and no other alternate
        """
        url = 'https://mapsurvey.org/changelog/'
        self.assertEqual(self._alternates(Client().get('/changelog/')),
                         {('en', url), ('x-default', url)})

    def test_translated_page_declares_both_versions(self):
        """
        GIVEN a marketing page that has a German version
        WHEN the English and the German URL are rendered
        THEN both carry the same en / de / x-default alternates, x-default being the English one
        """
        expected = {('en', 'https://mapsurvey.org/for-planners/'),
                    ('de', 'https://mapsurvey.org/de/for-planners/'),
                    ('x-default', 'https://mapsurvey.org/for-planners/')}
        client = Client()
        self.assertEqual(self._alternates(client.get('/for-planners/')), expected)
        self.assertEqual(self._alternates(client.get('/de/for-planners/')), expected)

    def test_every_marketing_page_carries_hreflang(self):
        """
        GIVEN every page built on base_landing.html that has a fixed URL
        WHEN it is rendered
        THEN it declares an x-default alternate equal to its canonical URL
        """
        canonical = re.compile(r'<link rel="canonical" href="([^"]+)">')
        paths = ['/', '/ru/', '/de/', '/services/', '/pro/', '/trust/', '/stories/',
                 '/for-planners/', '/for-government/', '/for-researchers/',
                 '/for-educators/', '/for-consultants/',
                 '/community-engagement-platform/', '/public-consultation-software/',
                 '/civic-engagement/', '/participatory-budgeting/',
                 '/alternatives/maptionnaire/', '/alternatives/social-pinpoint/',
                 '/alternatives/metroquest/', '/participatory-mapping-tools/']
        client = Client()
        for path in paths:
            with self.subTest(path=path):
                response = client.get(path)
                self.assertEqual(response.status_code, 200)
                body = response.content.decode()
                alternates = dict(self.HREFLANG.findall(body))
                self.assertEqual(alternates.get('x-default'),
                                 'https://mapsurvey.org/' if path in ('/ru/', '/de/')
                                 else canonical.search(body).group(1))
                # ...and names its own canonical under its own language.
                self.assertIn(canonical.search(body).group(1), alternates.values())

    # --- switcher and in-page links ---------------------------------------------------

    def test_switcher_on_the_english_homepage(self):
        """
        GIVEN the English homepage
        WHEN it is rendered
        THEN the navbar marks EN as current and links RU to /ru/
        """
        body = Client().get('/').content.decode()
        self.assertIn('<span class="lang-switch__current" aria-current="page">EN</span>', body)
        self.assertRegex(body, r'<a href="/ru/" class="lang-switch__btn"[^>]*>RU</a>')

    def test_switcher_on_the_russian_homepage(self):
        """
        GIVEN the Russian homepage
        WHEN it is rendered
        THEN the navbar marks RU as current and links EN to /
        """
        body = Client().get('/ru/').content.decode()
        self.assertIn('<span class="lang-switch__current" aria-current="page">RU</span>', body)
        self.assertRegex(body, r'<a href="/" class="lang-switch__btn"[^>]*>EN</a>')

    def test_no_switcher_on_english_only_pages(self):
        """
        GIVEN a marketing page that exists only in English
        WHEN /changelog/ is rendered
        THEN the navbar shows no language switcher, but the footer links to /ru/ as "Русский"
        """
        body = Client().get('/changelog/').content.decode()
        self.assertNotIn('lang-switch__current', body)
        self.assertRegex(body, r'<a href="/ru/" hreflang="ru" lang="ru">Русский</a>')

    def test_in_page_links_stay_on_the_russian_homepage(self):
        """
        GIVEN the Russian homepage
        WHEN it is rendered
        THEN the brand and the Features / Demo links point at /ru/, not at the English page
        """
        body = Client().get('/ru/').content.decode()
        self.assertIn('<a href="/ru/" class="landing-nav__brand">', body)
        self.assertIn('href="/ru/#features"', body)
        self.assertIn('href="/ru/#demo"', body)
        self.assertNotIn('href="/#features"', body)

    def test_in_page_links_elsewhere_point_at_the_english_homepage(self):
        """
        GIVEN an English-only marketing page
        WHEN /for-planners/ is rendered
        THEN Features points at /#features and the brand at /
        """
        body = Client().get('/for-planners/').content.decode()
        self.assertIn('href="/#features"', body)
        self.assertIn('<a href="/" class="landing-nav__brand">', body)

    # --- catalog ---------------------------------------------------------------------

    def test_every_homepage_string_has_a_russian_translation(self):
        """
        GIVEN every msgid the homepage templates mark for translation
        WHEN the compiled `ru` catalog of this app is read directly
        THEN each one is there, because msgfmt drops empty and fuzzy entries and a missing
             one would put an English sentence on /ru/
        """
        msgids = set()
        for name in ('landing.html', 'base_landing.html', 'partials/_story_card.html'):
            msgids |= set(_template_msgids(name))
        self.assertGreater(len(msgids), 100)
        catalog = _compiled_catalog('ru')
        missing = sorted(m for m in msgids if not catalog.get(m))
        self.assertEqual(missing, [], 'English left on /ru/:\n  ' + '\n  '.join(missing))

    # --- sitemap and robots ----------------------------------------------------------

    @override_settings(ALLOWED_HOSTS=['mapsurvey.org', 'testserver'])
    def test_sitemap_uses_the_forwarded_https_scheme(self):
        """
        GIVEN production behind the TLS proxy, which sends X-Forwarded-Proto: https
        WHEN /sitemap.xml is requested on mapsurvey.org
        THEN every <loc> starts with https://mapsurvey.org/
        """
        body = Client().get('/sitemap.xml', HTTP_HOST='mapsurvey.org',
                            HTTP_X_FORWARDED_PROTO='https').content.decode()
        locs = re.findall(r'<loc>([^<]+)</loc>', body)
        self.assertTrue(locs)
        self.assertEqual([l for l in locs if not l.startswith('https://mapsurvey.org/')], [])

    @override_settings(ALLOWED_HOSTS=['mapsurvey.org', 'testserver'],
                       SITE_URL='https://mapsurvey.org')
    def test_robots_falls_back_to_site_url_scheme_on_the_canonical_host(self):
        """
        GIVEN a request to the SITE_URL host that arrives without X-Forwarded-Proto
        WHEN /robots.txt is requested
        THEN the Sitemap line takes SITE_URL's https scheme
        """
        body = Client().get('/robots.txt', HTTP_HOST='mapsurvey.org').content.decode()
        self.assertIn('Sitemap: https://mapsurvey.org/sitemap.xml', body)

    @override_settings(ALLOWED_HOSTS=['localhost', 'testserver'],
                       SITE_URL='https://mapsurvey.org')
    def test_local_development_keeps_plain_http(self):
        """
        GIVEN a developer's server on localhost over plain HTTP
        WHEN /sitemap.xml is requested
        THEN entries keep http://localhost, because that host is not SITE_URL's
        """
        body = Client().get('/sitemap.xml', HTTP_HOST='localhost').content.decode()
        self.assertIn('<loc>http://localhost/</loc>', body)

    def test_sitemap_lists_the_russian_homepage_with_alternates(self):
        """
        GIVEN the homepage pair
        WHEN /sitemap.xml is fetched
        THEN it is well-formed, declares the xhtml namespace, lists /ru/, and both homepage
             entries carry en / ru / x-default alternates matching the pages
        """
        import xml.etree.ElementTree as ET
        body = Client().get('/sitemap.xml').content
        root = ET.fromstring(body)
        sm = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
        xhtml = '{http://www.w3.org/1999/xhtml}'
        entries = {u.find(sm + 'loc').text: u for u in root.findall(sm + 'url')}
        self.assertIn('http://testserver/ru/', entries)
        self.assertIn('http://testserver/de/', entries)
        expected = {('en', 'http://testserver/'), ('de', 'http://testserver/de/'),
                    ('ru', 'http://testserver/ru/'), ('x-default', 'http://testserver/')}
        for loc in ('http://testserver/', 'http://testserver/de/', 'http://testserver/ru/'):
            with self.subTest(loc=loc):
                links = {(l.get('hreflang'), l.get('href'))
                         for l in entries[loc].findall(xhtml + 'link')}
                self.assertEqual(links, expected)

    def test_robots_allows_the_russian_homepage(self):
        """
        GIVEN the robots.txt allow-list
        WHEN /robots.txt is fetched
        THEN it allows /ru/
        """
        response = Client().get('/robots.txt')
        self.assertContains(response, 'Allow: /ru/')
        self.assertContains(response, 'Allow: /de/')


class GermanLandingTest(TestCase):
    """German homepage at /de/ (change german-landing-and-help).

    The second translated twin of the homepage. Unlike `ru`, `de` IS in LANGUAGES, so a German
    browser activates the German catalog on every page; these tests pin that /de/ is German by
    its URL alone and that the English-only marketing pages stay English end to end.
    """

    def test_de_homepage_renders_in_german(self):
        """
        GIVEN an anonymous visitor
        WHEN /de/ is requested
        THEN the page is German: lang="de", Content-Language de, German title and hero,
             and its canonical is https://mapsurvey.org/de/
        """
        response = Client().get('/de/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Language'], 'de')
        body = response.content.decode()
        self.assertIn('<html lang="de">', body)
        self.assertIn('<title>Mapsurvey – Kartenumfragen', body)
        self.assertIn('Der einfachste Weg, Geodaten zu erheben', body)
        self.assertIn('<link rel="canonical" href="https://mapsurvey.org/de/">', body)
        self.assertNotIn('The easiest way to collect geographic data', body)

    def test_de_homepage_ignores_an_english_browser(self):
        """
        GIVEN a visitor whose Accept-Language is English
        WHEN /de/ is requested
        THEN the page is German anyway
        """
        body = Client(HTTP_ACCEPT_LANGUAGE='en-US,en;q=0.9').get('/de/').content.decode()
        self.assertIn('<html lang="de">', body)
        self.assertIn('Der einfachste Weg, Geodaten zu erheben', body)

    def test_english_homepage_ignores_a_german_browser(self):
        """
        GIVEN a visitor whose Accept-Language and language cookie are both German
        WHEN / is requested
        THEN the page stays English, because only /de/ is German
        """
        from django.conf import settings as dj_conf
        client = Client(HTTP_ACCEPT_LANGUAGE='de-DE,de;q=0.9')
        client.cookies[dj_conf.LANGUAGE_COOKIE_NAME] = 'de'
        body = client.get('/').content.decode()
        self.assertIn('<html lang="en">', body)
        self.assertIn('The easiest way to collect geographic data', body)
        self.assertNotIn('Kostenlos registrieren', body)

    def test_english_only_page_stays_english_for_a_german_browser(self):
        """
        GIVEN a German browser
        WHEN an English URL is requested -- a page with a German version (/for-planners/) and
             one without (/changelog/)
        THEN the whole page is English, navbar and footer included: the language comes from
             the URL, not from the browser
        """
        client = Client(HTTP_ACCEPT_LANGUAGE='de-DE,de;q=0.9')
        for path in ('/for-planners/', '/changelog/'):
            with self.subTest(path=path):
                body = client.get(path).content.decode()
                self.assertIn('<html lang="en">', body)
                self.assertIn('Sign Up Free', body)
                self.assertNotIn('Kostenlos registrieren', body)
                self.assertNotIn('Alle Funktionen entdecken', body)

    def test_switcher_on_the_german_homepage(self):
        """
        GIVEN the German homepage
        WHEN it is rendered
        THEN the navbar marks DE as current and links EN to / and RU to /ru/
        """
        body = Client().get('/de/').content.decode()
        self.assertIn('<span class="lang-switch__current" aria-current="page">DE</span>', body)
        self.assertRegex(body, r'<a href="/" class="lang-switch__btn"[^>]*>EN</a>')
        self.assertRegex(body, r'<a href="/ru/" class="lang-switch__btn"[^>]*>RU</a>')

    def test_switcher_on_the_english_homepage_offers_german(self):
        """
        GIVEN the English homepage
        WHEN it is rendered
        THEN the navbar links DE to /de/
        """
        body = Client().get('/').content.decode()
        self.assertRegex(body, r'<a href="/de/" class="lang-switch__btn"[^>]*>DE</a>')

    def test_footer_links_to_the_german_homepage_from_an_english_only_page(self):
        """
        GIVEN a marketing page that exists only in English
        WHEN /changelog/ is rendered
        THEN the footer links to /de/ as "Deutsch" and the navbar shows no switcher
        """
        body = Client().get('/changelog/').content.decode()
        self.assertNotIn('lang-switch__current', body)
        self.assertRegex(body, r'<a href="/de/" hreflang="de" lang="de">Deutsch</a>')

    def test_in_page_links_stay_on_the_german_homepage(self):
        """
        GIVEN the German homepage
        WHEN it is rendered
        THEN the brand and the Features / Demo links point at /de/, not at the English page
        """
        body = Client().get('/de/').content.decode()
        self.assertIn('<a href="/de/" class="landing-nav__brand">', body)
        self.assertIn('href="/de/#features"', body)
        self.assertIn('href="/de/#demo"', body)
        self.assertNotIn('href="/#features"', body)

    def test_english_only_page_declares_no_german_alternate(self):
        """
        GIVEN an English-only marketing page
        WHEN /changelog/ is rendered
        THEN it carries no hreflang="de" link
        """
        self.assertNotContains(Client().get('/changelog/'), 'hreflang="de" href')


class GermanMarketingSiteTest(TestCase):
    """Every marketing page in German at /de/<english path> (change german-landing-and-help).

    One route serves them all (`views.translated_page`) from one registry
    (`survey/marketing_locales.py`); these tests pin the contract of that route.
    """

    HREFLANG = re.compile(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">')

    def _listed(self):
        from survey.marketing_locales import listed_paths
        return listed_paths('de')

    def test_every_translated_page_renders_in_german(self):
        """
        GIVEN every page the registry lists as translated into German
        WHEN /de/<its English path> is requested by a browser that asks for English
        THEN it answers 200 as a German document with its own canonical and og:url, and
             declares en / de / x-default alternates
        """
        client = Client(HTTP_ACCEPT_LANGUAGE='en-US,en;q=0.9')
        paths = self._listed()
        self.assertGreaterEqual(len(paths), 18)
        for path in paths:
            with self.subTest(path=path):
                response = client.get('/de' + path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response['Content-Language'], 'de')
                body = response.content.decode()
                self.assertIn('<html lang="de">', body)
                url = f'https://mapsurvey.org/de{path}'
                self.assertIn(f'<link rel="canonical" href="{url}">', body)
                self.assertIn(f'<meta property="og:url" content="{url}">', body)
                self.assertEqual(set(self.HREFLANG.findall(body)), {
                    ('en', f'https://mapsurvey.org{path}'), ('de', url),
                    ('x-default', f'https://mapsurvey.org{path}')})
                self.assertNotIn('Sign Up Free', body)
                self.assertNotIn('Explore all features', body)

    def test_english_twin_is_unchanged_and_points_at_the_german_version(self):
        """
        GIVEN a page with a German version
        WHEN its English URL is rendered
        THEN it is English with its English canonical, and offers DE in the switcher
        """
        body = Client().get('/pricing/').content.decode()
        self.assertIn('<html lang="en">', body)
        self.assertIn('<link rel="canonical" href="https://mapsurvey.org/pricing/">', body)
        self.assertIn('<span class="lang-switch__current" aria-current="page">EN</span>', body)
        self.assertRegex(body, r'<a href="/de/pricing/" class="lang-switch__btn"[^>]*>DE</a>')
        self.assertNotIn('lang-switch__btn" hreflang="ru"', body)

    def test_switcher_on_a_german_page(self):
        """
        GIVEN the German pricing page
        WHEN it is rendered
        THEN the navbar marks DE as current and links EN to the English page, not to /de/
        """
        body = Client().get('/de/pricing/').content.decode()
        self.assertIn('<span class="lang-switch__current" aria-current="page">DE</span>', body)
        self.assertRegex(body, r'<a href="/pricing/" class="lang-switch__btn"[^>]*>EN</a>')

    def test_links_on_a_german_page_stay_german(self):
        """
        GIVEN the German pricing page
        WHEN it is rendered
        THEN links to pages that have a German version carry /de, the brand goes to /de/,
             and links to English-only pages (changelog, sign-up) are left alone
        """
        body = Client().get('/de/pricing/').content.decode()
        self.assertIn('<a href="/de/" class="landing-nav__brand">', body)
        self.assertIn('href="/de/for-planners/"', body)
        self.assertIn('href="/de/#features"', body)
        self.assertNotIn('href="/for-planners/"', body)
        self.assertIn('href="/de/blog/"', body)
        self.assertNotIn('href="/de/accounts/', body)
        self.assertIn('href="/accounts/register/"', body)
        # The footer's language links name the three homepages as they are.
        self.assertRegex(body, r'<a href="/" hreflang="en" lang="en">English</a>')

    def test_german_homepage_links_to_german_pages(self):
        """
        GIVEN the German homepage
        WHEN it is rendered
        THEN its links to translated pages lead to their German versions
        """
        body = Client().get('/de/').content.decode()
        self.assertIn('href="/de/pricing/"', body)
        self.assertNotIn('href="/pricing/"', body)

    def test_pages_without_a_german_version_are_404(self):
        """
        GIVEN a page that is not translated (the changelog), an article and a story that do
              not exist, and the editor
        WHEN they are requested under /de/
        THEN the answer is 404 -- never English under a German URL
        """
        client = Client()
        for path in ('/de/changelog/', '/de/blog/no-such-article/',
                     '/de/stories/no-such-story/', '/de/editor/',
                     '/de/accounts/login/', '/de/no-such-page/', '/de/de/', '/de/ru/'):
            with self.subTest(path=path):
                self.assertEqual(client.get(path).status_code, 404)

    def test_missing_trailing_slash_redirects(self):
        """
        GIVEN a German URL typed without its trailing slash
        WHEN it is requested
        THEN it redirects permanently to the canonical form
        """
        response = Client().get('/de/for-planners')
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response['Location'], '/de/for-planners/')

    def test_registry_text_is_german_on_a_comparison_page(self):
        """
        GIVEN the Maptionnaire comparison page, whose FAQ, breadcrumbs and table cells come
              from Python registries (seo_landings.py, vendors.py), not from the template
        WHEN its German version is rendered
        THEN the FAQPage JSON-LD and the breadcrumbs are German and name German URLs, and no
             English registry sentence is left on the page
        """
        from survey.seo_landings import get_landing
        from survey.vendors import MAPSURVEY

        landing = get_landing('maptionnaire_alternative')
        response = Client().get('/de/alternatives/maptionnaire/')
        body = response.content.decode()
        for qa in landing.faq:
            self.assertNotIn(qa.q, body)
        self.assertNotIn(MAPSURVEY.facts['pricing'].text, body)
        faq = json.loads(response.context['faqpage_jsonld'])
        catalog = _compiled_catalog('de')
        self.assertEqual([q['name'] for q in faq['mainEntity']],
                         [catalog[qa.q] for qa in landing.faq])
        crumbs = json.loads(response.context['breadcrumb_jsonld'])['itemListElement']
        self.assertEqual(crumbs[0]['item'], 'https://mapsurvey.org/de/')
        self.assertEqual(crumbs[1]['item'], 'https://mapsurvey.org/de/participatory-mapping-tools/')

    def test_english_registry_text_is_untouched(self):
        """
        GIVEN the same comparison page
        WHEN its English version is rendered by a German browser
        THEN the FAQ is the registry's English text
        """
        from survey.seo_landings import get_landing
        landing = get_landing('maptionnaire_alternative')
        response = Client(HTTP_ACCEPT_LANGUAGE='de').get('/alternatives/maptionnaire/')
        faq = json.loads(response.context['faqpage_jsonld'])
        self.assertEqual([q['name'] for q in faq['mainEntity']], [qa.q for qa in landing.faq])

    def test_market_guide_filters_survive_translation(self):
        """
        GIVEN the market guide, whose rows carry machine keys (category, region, backing)
        WHEN its German version is rendered
        THEN the keys are unchanged -- the filter chips match rows by them -- while the
             visible country names are German
        """
        body = Client().get('/de/participatory-mapping-tools/').content.decode()
        self.assertIn('data-region="europe"', body)
        self.assertIn('data-category="ppgis"', body)
        self.assertIn('Finnland', body)
        self.assertNotIn('· Finland<', body)

    def test_demo_request_flow_stays_german(self):
        """
        GIVEN the German demo-request page
        WHEN it is rendered and the first step is posted
        THEN the form posts back to /de/demo/ and the redirect to the next step stays under /de/
        """
        client = Client()
        body = client.get('/de/demo/').content.decode()
        self.assertIn('<html lang="de">', body)
        response = client.post('/de/demo/', {'email': 'planner@example.org'})
        if response.status_code == 302:
            self.assertTrue(response['Location'].startswith('/de/demo/'), response['Location'])

    def test_sitemap_lists_german_pages_with_alternates(self):
        """
        GIVEN the translated pages
        WHEN /sitemap.xml is fetched
        THEN each has an English and a German entry, both carrying en / de / x-default
             alternates, and a landing keeps its lastmod on both
        """
        import xml.etree.ElementTree as ET
        root = ET.fromstring(Client().get('/sitemap.xml').content)
        sm = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
        xhtml = '{http://www.w3.org/1999/xhtml}'
        entries = {u.find(sm + 'loc').text: u for u in root.findall(sm + 'url')}
        for path in ('/for-planners/', '/pricing/', '/trust/', '/alternatives/maptionnaire/'):
            expected = {('en', f'http://testserver{path}'), ('de', f'http://testserver/de{path}'),
                        ('x-default', f'http://testserver{path}')}
            for loc in (f'http://testserver{path}', f'http://testserver/de{path}'):
                with self.subTest(loc=loc):
                    self.assertIn(loc, entries)
                    links = {(l.get('hreflang'), l.get('href'))
                             for l in entries[loc].findall(xhtml + 'link')}
                    self.assertEqual(links, expected)
        self.assertIsNotNone(entries['http://testserver/de/for-planners/'].find(sm + 'lastmod'))
        # English-only pages carry no alternates and have no German entry.
        self.assertEqual(entries['http://testserver/changelog/'].findall(xhtml + 'link'), [])
        self.assertNotIn('http://testserver/de/changelog/', entries)
        for path in ('/terms/', '/blog/', '/stories/'):
            self.assertIn(f'http://testserver/de{path}', entries)


_ARTICLE = """---
title: Budget questions
kind: feature
summary: English summary.
---
<p>English body. <a href="/pricing/">Pricing</a> <a href="/blog/english-only/">Other</a></p>
"""
_ARTICLE_DE = """---
title: Budgetfragen
summary: Deutsche Zusammenfassung.
---
<p>Deutscher Text. <a href="/pricing/">Preise</a> <a href="/blog/english-only/">Anderer</a></p>
"""
_ARTICLE_EN_ONLY = """---
title: Only in English
kind: idea
summary: No translation yet.
---
<p>English only.</p>
"""


class GermanContentTest(TestCase):
    """Blog articles, customer stories and the terms in German (change german-landing-and-help).

    Content is translated one object at a time: an article by a file in `survey/blog/de/`, a
    story by `Story.translations`. What has no translation has no German URL.
    """

    HREFLANG = re.compile(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">')

    def setUp(self):
        import os
        import tempfile
        from unittest import mock

        from survey import blog, changelog
        from survey.models import Story

        directory = tempfile.mkdtemp()
        os.mkdir(os.path.join(directory, 'de'))
        files = {'2026-11-10-budget-questions.html': _ARTICLE,
                 '2026-11-01-english-only.html': _ARTICLE_EN_ONLY,
                 'de/2026-11-10-budget-questions.html': _ARTICLE_DE}
        for name, text in files.items():
            with open(os.path.join(directory, name), 'w', encoding='utf-8') as fh:
                fh.write(text)
        self.articles_dir = directory
        for target, attr, value in ((blog, 'ARTICLES_DIR', directory),
                                    (changelog, 'ENTRIES_DIR', tempfile.mkdtemp())):
            patcher = mock.patch.object(target, attr, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        for module in (blog, changelog):
            module.clear_cache()
            self.addCleanup(module.clear_cache)

        self.story = Story.objects.create(
            title='The squirrel count', slug='squirrels', summary='English lead.',
            body='<p>English story.</p>', place='Olney, Illinois', sector='Municipality',
            is_published=True, facts=[{'value': '35', 'label': 'count areas'}],
            translations={'de': {'title': 'Die Eichhörnchenzählung', 'summary': 'Deutscher Vorspann.',
                                 'body': '<p>Deutsche Geschichte.</p>', 'sector': 'Kommune',
                                 'facts': [{'value': '35', 'label': 'Zählgebiete'}]}})
        self.english_story = Story.objects.create(
            title='Only in English', slug='english-story', body='<p>English.</p>', is_published=True)

    def _alternates(self, response):
        return set(self.HREFLANG.findall(response.content.decode()))

    def test_translated_article_is_served_in_german(self):
        """
        GIVEN an article with a file in the `de` folder
        WHEN /de/blog/<slug>/ is requested
        THEN the German title and body are shown, the canonical is the German URL, and the
             page declares en / de / x-default alternates -- as its English twin does
        """
        client = Client()
        response = client.get('/de/blog/budget-questions/')
        body = response.content.decode()
        self.assertEqual(response.status_code, 200)
        self.assertIn('<html lang="de">', body)
        self.assertIn('Budgetfragen', body)
        self.assertIn('Deutscher Text.', body)
        self.assertNotIn('English body.', body)
        self.assertIn('<link rel="canonical" href="https://mapsurvey.org/de/blog/budget-questions/">', body)
        expected = {('en', 'https://mapsurvey.org/blog/budget-questions/'),
                    ('de', 'https://mapsurvey.org/de/blog/budget-questions/'),
                    ('x-default', 'https://mapsurvey.org/blog/budget-questions/')}
        self.assertEqual(self._alternates(response), expected)
        english = client.get('/blog/budget-questions/')
        self.assertContains(english, 'English body.')
        self.assertNotContains(english, 'Deutscher Text.')
        self.assertEqual(self._alternates(english), expected)

    def test_links_in_a_german_article_follow_the_versions_that_exist(self):
        """
        GIVEN a German article linking to a translated page and to an article without a translation
        WHEN it is rendered
        THEN the first link is German and the second stays on the English article
        """
        body = Client().get('/de/blog/budget-questions/').content.decode()
        self.assertIn('href="/de/pricing/"', body)
        self.assertIn('href="/blog/english-only/"', body)
        self.assertIn('href="/de/blog/"', body)

    def test_article_without_a_translation_has_no_german_page(self):
        """
        GIVEN an article that exists only in English
        WHEN its German URL is requested, and its English page is rendered
        THEN the German URL is 404 and the English page offers no German alternate
        """
        client = Client()
        self.assertEqual(client.get('/de/blog/english-only/').status_code, 404)
        english = client.get('/blog/english-only/')
        self.assertNotIn('de', {lang for lang, _ in self._alternates(english)})
        self.assertNotContains(english, 'lang-switch__current')

    def test_german_blog_lists_everything_and_marks_what_is_english(self):
        """
        GIVEN a translated and an untranslated article, a translated and an untranslated story
        WHEN /de/blog/ is rendered
        THEN translated items are in German and link to their German pages; the others are
             listed in English, marked lang="en", and link to their English pages
        """
        body = Client().get('/de/blog/').content.decode()
        self.assertIn('Budgetfragen', body)
        self.assertIn('href="/de/blog/budget-questions/"', body)
        self.assertIn('Die Eichhörnchenzählung', body)
        self.assertIn('href="/de/stories/squirrels/"', body)
        self.assertRegex(body, r'href="/blog/english-only/" lang="en" hreflang="en"')
        self.assertRegex(body, r'href="/stories/english-story/" lang="en" hreflang="en"')
        self.assertNotIn('href="/de/blog/english-only/"', body)
        self.assertNotIn('href="/de/stories/english-story/"', body)

    def test_translated_story_is_served_in_german(self):
        """
        GIVEN a published story carrying a `de` translation
        WHEN /de/stories/<slug>/ is requested
        THEN translated fields are German, untranslated ones (the place) stay as they are,
             the canonical is the German URL and both versions declare each other
        """
        client = Client()
        response = client.get('/de/stories/squirrels/')
        body = response.content.decode()
        self.assertEqual(response.status_code, 200)
        for text in ('Die Eichhörnchenzählung', 'Deutscher Vorspann.', 'Deutsche Geschichte.',
                     'Kommune', 'Zählgebiete', 'Olney, Illinois'):
            self.assertIn(text, body)
        self.assertNotIn('English story.', body)
        self.assertIn('<link rel="canonical" href="https://mapsurvey.org/de/stories/squirrels/">', body)
        expected = {('en', 'https://mapsurvey.org/stories/squirrels/'),
                    ('de', 'https://mapsurvey.org/de/stories/squirrels/'),
                    ('x-default', 'https://mapsurvey.org/stories/squirrels/')}
        self.assertEqual(self._alternates(response), expected)
        english = client.get('/stories/squirrels/')
        self.assertContains(english, 'English story.')
        self.assertNotContains(english, 'Deutsche Geschichte.')
        self.assertEqual(self._alternates(english), expected)

    def test_story_without_a_translation_has_no_german_page(self):
        """
        GIVEN a published story without a translation, and a translated story that is a draft
        WHEN their German URLs are requested
        THEN both are 404
        """
        client = Client()
        self.assertEqual(client.get('/de/stories/english-story/').status_code, 404)
        type(self.story).objects.filter(pk=self.story.pk).update(is_published=False)
        self.assertEqual(client.get('/de/stories/squirrels/').status_code, 404)

    def test_english_story_pages_ignore_a_german_interface(self):
        """
        GIVEN a visitor whose browser asks for German
        WHEN the English story page and index are requested
        THEN the story is English: the translation belongs to the German URL only
        """
        client = Client(HTTP_ACCEPT_LANGUAGE='de-DE,de;q=0.9')
        for path in ('/stories/squirrels/', '/stories/', '/'):
            with self.subTest(path=path):
                body = client.get(path).content.decode()
                self.assertIn('The squirrel count', body)
                self.assertNotIn('Die Eichhörnchenzählung', body)

    def test_german_homepage_and_story_index_show_translated_cards(self):
        """
        GIVEN a translated story
        WHEN the German homepage and /de/stories/ are rendered
        THEN its card is German and links to the German story
        """
        client = Client()
        for path in ('/de/', '/de/stories/'):
            with self.subTest(path=path):
                body = client.get(path).content.decode()
                self.assertIn('Die Eichhörnchenzählung', body)
                self.assertIn('href="/de/stories/squirrels/"', body)

    def test_a_story_read_in_translation_cannot_be_saved(self):
        """
        GIVEN a story loaded inside a translated route
        WHEN something tries to save it
        THEN it is refused -- the German text must never overwrite the English row
        """
        from survey import stories
        from survey.models import Story
        with stories.reading_in('de'):
            story = Story.objects.get(pk=self.story.pk)
        self.assertEqual(story.title, 'Die Eichhörnchenzählung')
        with self.assertRaises(RuntimeError):
            story.save()
        self.assertEqual(Story.objects.get(pk=self.story.pk).title, 'The squirrel count')

    def test_sitemap_lists_german_content_only_where_it_exists(self):
        """
        GIVEN translated and untranslated articles and stories
        WHEN the sitemap is rendered
        THEN the German URL of each translated one is listed with alternates and the
             untranslated ones have an English entry only
        """
        body = Client().get('/sitemap.xml').content.decode()
        for path in ('/de/blog/budget-questions/', '/de/stories/squirrels/', '/de/blog/',
                     '/de/stories/', '/de/terms/', '/blog/english-only/', '/stories/english-story/'):
            self.assertIn(f'<loc>http://testserver{path}</loc>', body)
        self.assertNotIn('/de/blog/english-only/', body)
        self.assertNotIn('/de/stories/english-story/', body)
        self.assertIn('hreflang="de" href="http://testserver/de/stories/squirrels/"', body)

    def test_translation_file_must_match_an_article(self):
        """
        GIVEN a file in the `de` folder whose name matches no article, or which drops a picture
        WHEN the translations are loaded
        THEN the loader refuses it and names the file
        """
        import os
        from survey import blog
        path = os.path.join(self.articles_dir, 'de', '2026-01-01-nothing.html')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(_ARTICLE_DE)
        blog.clear_cache()
        with self.assertRaisesMessage(blog.BlogError, '2026-01-01-nothing.html'):
            blog.translations('de')

    def test_shipped_translations_load(self):
        """
        GIVEN the translated articles shipped in survey/blog/de/
        WHEN they are loaded against the shipped articles
        THEN every file parses, matches an article and keeps its pictures and help links
        """
        from unittest import mock
        from survey import blog
        shipped = str(_APP / 'blog')
        with mock.patch.object(blog, 'ARTICLES_DIR', shipped):
            blog.clear_cache()
            self.assertTrue(blog.translations('de'))
        blog.clear_cache()

    def test_seed_story_installs_translations(self):
        """
        GIVEN the story shipped in survey/story_data/ with `story.de.json` and `body.de.html`
        WHEN its translations are loaded the way seed_story does
        THEN the German fields are complete and the fact strip has the English number of items
        """
        from survey.management.commands.seed_story import load_story_data, load_translations
        slug = 'olney-white-squirrel-count'
        meta, _body = load_story_data(slug)
        german = load_translations(slug)['de']
        self.assertTrue(german['title'] and german['body'] and german['summary'])
        self.assertEqual(len(german['facts']), len(meta['facts']))
        self.assertEqual(sorted(re.findall(r'\{img:[^}]+\}', german['body'])),
                         sorted(re.findall(r'\{img:[^}]+\}', _body)))

    def test_seed_story_refuses_a_broken_translation(self):
        """
        GIVEN a translation with an unknown field and no body
        WHEN it is checked
        THEN the problems are named
        """
        from survey.stories import translation_problems
        problems = translation_problems({'facts': [1, 2]}, {'title': 'T', 'credit': 'X', 'facts': [1]})
        self.assertEqual(len(problems), 3)

    def test_translation_is_installed_on_an_existing_story(self):
        """
        GIVEN a published story without a translation and a directory holding story.de.json and a
              body.de.html that carries the published URL of one of the story's pictures
        WHEN install_story_translation runs, and later runs with --remove
        THEN the story gets a German page whose picture is a token again, the English text is
             untouched, and after --remove the German page is gone
        """
        import os
        import tempfile
        from django.core.files.base import ContentFile
        from django.core.management import call_command
        from django.core.management.base import CommandError
        from survey.models import Story, StoryImage

        story = self.english_story
        picture = StoryImage(story=story, key='heat-map')
        picture.image.save('english-story/heat.png', ContentFile(b'png'), save=True)
        directory = tempfile.mkdtemp()
        with open(os.path.join(directory, 'story.de.json'), 'w', encoding='utf-8') as fh:
            json.dump({'title': 'Nur auf Deutsch', 'summary': 'Vorspann.'}, fh)
        with open(os.path.join(directory, 'body.de.html'), 'w', encoding='utf-8') as fh:
            fh.write(f'<p>Text.</p><img src="https://cdn.example/media/{picture.image.name}?sig=1" alt="Karte">'
                     '<img src="https://other.example/x.png" alt="">')
        call_command('install_story_translation', story.slug, 'de', '--from', directory, verbosity=0)
        story = Story.objects.get(pk=story.pk)
        self.assertEqual(story.title, 'Only in English')
        self.assertIn('src="{img:heat-map}"', story.translations['de']['body'])
        self.assertIn('https://other.example/x.png', story.translations['de']['body'])
        response = Client().get('/de/stories/english-story/')
        self.assertContains(response, 'Nur auf Deutsch')
        self.assertContains(response, picture.image.url)

        with self.assertRaises(CommandError):
            call_command('install_story_translation', 'no-such-story', 'de', '--from', directory, verbosity=0)
        call_command('install_story_translation', story.slug, 'de', '--remove', verbosity=0)
        self.assertEqual(Client().get('/de/stories/english-story/').status_code, 404)

    def test_german_terms_say_which_version_applies(self):
        """
        GIVEN the terms of use
        WHEN /de/terms/ and /terms/ are rendered
        THEN the German page is German, keeps the section anchors, and says the English text
             applies; the English page carries no such note
        """
        client = Client()
        german = client.get('/de/terms/').content.decode()
        english = client.get('/terms/').content.decode()
        self.assertIn('<html lang="de">', german)
        self.assertIn('terms-translation-note', german)
        self.assertIn('href="/terms/" hreflang="en"', german)
        self.assertNotIn('terms-translation-note', english)
        self.assertEqual(re.findall(r'<(?:section|h2|h3|div|li)[^>]* id="([^"]+)"', german),
                         re.findall(r'<(?:section|h2|h3|div|li)[^>]* id="([^"]+)"', english))


class MarketingCatalogTest(TestCase):
    """No English left on a German marketing page (change german-landing-and-help).

    msgfmt drops empty and fuzzy entries, so a string without a translation renders in
    English without any error. These tests name such strings.
    """

    # Text that reads the same in German: names and file formats.
    SAME_IN_GERMAN = {'CSV', 'CSV, Excel, PDF', 'XLSX, DOCX, PDF, JSON, GeoJSON, Shapefile',
                      'International', 'Pro'}

    def test_every_template_string_of_a_german_page_is_translated(self):
        """
        GIVEN every page the registry lists as translated into German, and the homepage
        WHEN each is rendered and the msgids of every template it used are collected
        THEN all of them are in the compiled `de` catalog
        """
        from survey.marketing_locales import listed_paths

        client = Client()
        templates = set()
        for path in ('/',) + listed_paths('de'):
            response = client.get('/de' + path)
            self.assertEqual(response.status_code, 200, path)
            templates |= {t.name for t in response.templates if t.name}
        # The later steps of the demo-request flow are not reachable by a plain GET.
        templates |= {p.relative_to(_APP / 'templates').as_posix()
                      for p in (_APP / 'templates' / 'demo_request').glob('*.html')}
        # An article and a story are pages of their own, served per object.
        templates |= {'blog_post.html', 'story_detail.html', 'partials/_post_card.html',
                      'partials/_story_card.html', 'partials/_topic_stories.html'}
        self.assertIn('base_landing.html', templates)
        catalog = _compiled_catalog('de')
        missing = set()
        count = 0
        for name in sorted(templates):
            for msgid in _template_msgids(name):
                count += 1
                if not catalog.get(msgid) and msgid not in self.SAME_IN_GERMAN:
                    missing.add(f'{name}: {msgid[:90]}')
        self.assertGreater(count, 1000)
        self.assertEqual(sorted(missing), [],
                         'English left on a /de/ page:\n  ' + '\n  '.join(sorted(missing)))

    def test_every_registry_string_of_a_german_page_is_translated(self):
        """
        GIVEN the Python registries behind the German pages: each translated landing's FAQ
              and breadcrumbs, and the vendor registry (criteria, categories, facts, extras)
        WHEN their display strings are looked up in the compiled `de` catalog
        THEN each has a translation, except names and formats that read the same in German
        """
        from survey import seo_landings, vendors
        from survey.marketing_locales import TRANSLATED_PAGES

        catalog = _compiled_catalog('de')
        same = set(self.SAME_IN_GERMAN)
        for v in vendors.VENDORS:
            same |= {v.name, v.maker}
        missing = set()

        def walk(value, field=None):
            if isinstance(value, str):
                if (value and field not in seo_landings._NOT_TEXT and value not in same
                        and not catalog.get(value)):
                    missing.add(value[:90])
            elif dataclasses.is_dataclass(value):
                for f in dataclasses.fields(value):
                    walk(getattr(value, f.name), f.name)
            elif isinstance(value, dict):
                for k, v in value.items():
                    walk(v, k if isinstance(k, str) else field)
            elif isinstance(value, (list, tuple)):
                for v in value:
                    walk(v, field)

        for landing in seo_landings.SEO_LANDINGS:
            if landing.url_name in TRANSLATED_PAGES['de']:
                walk(landing.faq)
                walk(landing.breadcrumbs)
        walk(vendors.hub_context())
        for v in vendors.VENDORS:
            walk(v.country, 'label')
            if vendors.vendor_for_landing(v.landing_key) if v.landing_key else None:
                walk(vendors.compare_rows(v))
        self.assertEqual(sorted(missing), [],
                         'English left in a registry:\n  ' + '\n  '.join(sorted(missing)))

    #: Modules whose gettext-marked strings a German marketing page shows: the /pro/
    #: questionnaire, the demo-request form and the plan cards' feature list.
    PYTHON_SOURCES = ('survey/pro_interest.py', 'survey/demo_request.py', 'billing/features.py')
    PYTHON_LITERAL = re.compile(
        r"""(?<![\w.])(?:_|gettext|gettext_lazy)\(\s*("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')\s*[,)]""")

    def test_every_python_string_of_a_german_page_is_translated(self):
        """
        GIVEN the modules that feed gettext-marked text to the Pro questionnaire, the
              demo-request form and the plan cards
        WHEN each literal is looked up in the compiled `de` catalog
        THEN it has a translation
        """
        catalog = _compiled_catalog('de')
        missing, count = set(), 0
        for rel in self.PYTHON_SOURCES:
            source = (_APP.parent / rel).read_text(encoding='utf-8')
            for match in self.PYTHON_LITERAL.finditer(source):
                msgid = ast.literal_eval(match.group(1))
                count += 1
                if not catalog.get(msgid) and msgid not in self.SAME_IN_GERMAN:
                    missing.add(f'{rel}: {msgid[:90]}')
        self.assertGreater(count, 80)
        self.assertEqual(sorted(missing), [],
                         'English left on a /de/ page:\n  ' + '\n  '.join(sorted(missing)))

    def test_no_template_claims_eu_hosting(self):
        """
        GIVEN the hosted service runs in the United States
        WHEN every template of the app is scanned
        THEN none calls Mapsurvey "EU-hosted" or "hosted in the EU" in any language's source;
             the only EU statement allowed is where PostHog, a sub-processor, stores its data
        """
        claim = re.compile(r'EU[- ]hosted|hosted in the EU|EU-hosted version', re.I)
        hits = []
        for path in sorted((_APP / 'templates').rglob('*.html')):
            for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
                if claim.search(line) and 'PostHog' not in line:
                    hits.append(f'{path.relative_to(_APP)}:{number}')
        self.assertEqual(hits, [])

    def test_german_text_makes_no_eu_hosting_claim(self):
        """
        GIVEN the hosted service runs in the United States
        WHEN the German translations of the marketing strings are scanned
        THEN none says the service is hosted in the EU ("EU-gehostet", "in der EU gehostet")
        """
        claim = re.compile(r'EU-gehostet|in der EU gehostet|Hosting in der EU\b|gehostet in der EU', re.I)
        # The trust page says where PostHog (a sub-processor) is hosted; that is not our service.
        hits = sorted(str(v)[:90] for k, v in _compiled_catalog('de').items()
                      if isinstance(v, str) and claim.search(v) and 'PostHog' not in v)
        self.assertEqual(hits, [])
