"""Tests for the `agent-readable-site` capability (openspec/specs/agent-readable-site/spec.md).

Change ai-readability (#837): `/llms.txt`, `/pricing.md`, and pull-request previews never indexed.
"""
import re

from django.test import Client, TestCase, override_settings

from survey import plans
from survey.seo_landings import SEO_LANDINGS

OWN_FIGURES = {plans.usd(n) for n in plans.FIGURES.values()}


class LlmsTxtTest(TestCase):

    def test_an_agent_reads_the_facts(self):
        """
        GIVEN the production site
        WHEN an anonymous client requests /llms.txt
        THEN it is plain text in the llmstxt.org layout with the plan figures, the hosting country
             and the export formats
        """
        resp = Client().get("/llms.txt")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp["Content-Type"].startswith("text/plain"))
        body = resp.content.decode()
        self.assertTrue(body.startswith("# Mapsurvey\n"))
        for needle in ("$49", "$490", "$1,500", "United States", "GeoPackage"):
            self.assertIn(needle, body)

    def test_every_landing_is_listed(self):
        """
        GIVEN the SEO landing registry
        WHEN /llms.txt is rendered
        THEN it links every registered landing page
        """
        body = Client().get("/llms.txt").content.decode()
        for landing in SEO_LANDINGS:
            self.assertIn(landing.path + ")", body, landing.path)

    def test_no_competitor_prices_and_no_eu_hosting_claim(self):
        """
        GIVEN the rules for every marketing surface
        WHEN /llms.txt and /pricing.md are rendered
        THEN their only currency figures are Mapsurvey's own and neither claims EU hosting
        """
        for path in ("/llms.txt", "/pricing.md"):
            body = Client().get(path).content.decode()
            figures = set(re.findall(r"[$€£]\s?\d[\d,.]*", body))
            self.assertLessEqual(figures, OWN_FIGURES, path)
            for claim in ("EU-hosted", "hosted in the EU", "Frankfurt"):
                self.assertNotIn(claim, body, path)


class PricingMdTest(TestCase):

    def test_plans_in_plain_text(self):
        """
        GIVEN survey/plans.py
        WHEN an anonymous client requests /pricing.md
        THEN it is Markdown with one section per plan and the four figures
        """
        resp = Client().get("/pricing.md")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp["Content-Type"].startswith("text/markdown"))
        body = resp.content.decode()
        for heading in ("## Free", "## Pro", "## Project"):
            self.assertIn(heading, body)
        for figure in ("$0", "$49", "$490", "$1,500"):
            self.assertIn(figure, body)


class LlmsLinkTest(TestCase):

    def test_marketing_head_points_to_llms_txt(self):
        """
        GIVEN a page rendered from base_landing.html
        WHEN /pricing/ is requested
        THEN its head links /llms.txt
        """
        head = Client().get("/pricing/").content.decode().split("</head>")[0]
        self.assertIn('href="/llms.txt"', head)


class PreviewNoindexTest(TestCase):

    @override_settings(IS_PREVIEW=True)
    def test_a_preview_page_is_noindex(self):
        """
        GIVEN a pull-request preview
        WHEN a client requests the homepage
        THEN the response carries X-Robots-Tag: noindex, nofollow
        """
        resp = Client().get("/")
        self.assertEqual(resp["X-Robots-Tag"], "noindex, nofollow")

    @override_settings(IS_PREVIEW=True)
    def test_a_preview_robots_disallows_everything(self):
        """
        GIVEN a pull-request preview
        WHEN a client requests /robots.txt
        THEN it disallows the whole host and names no sitemap
        """
        body = Client().get("/robots.txt").content.decode()
        self.assertIn("User-agent: *", body)
        self.assertIn("Disallow: /\n", body)
        self.assertNotIn("Sitemap", body)

    @override_settings(IS_PREVIEW=False)
    def test_production_is_untouched(self):
        """
        GIVEN production
        WHEN a client requests the homepage and /robots.txt
        THEN there is no X-Robots-Tag and robots.txt names the sitemap
        """
        self.assertNotIn("X-Robots-Tag", Client().get("/"))
        self.assertIn("Sitemap:", Client().get("/robots.txt").content.decode())
