"""Tests for the `pride-in-place-landing` capability
(openspec/changes/pride-in-place-landing/specs/pride-in-place-landing/spec.md, #812)."""
import re

from django.test import Client, TestCase
from django.utils import timezone

from survey.models import Story

PATH = "/pride-in-place/"


class PrideInPlaceLandingTest(TestCase):
    """The programme page for UK Pride in Place Neighbourhood Boards: built around the plan form's
    engagement questions, Pro features marked, data claims true, calls attributed."""

    def setUp(self):
        self.html = Client().get(PATH).content.decode()

    def test_page_renders_sections_in_order(self):
        """
        GIVEN the Pride in Place landing in the registry
        WHEN /pride-in-place/ is rendered
        THEN it returns 200 with an H1 naming Pride in Place and the sections in the spec's order
        """
        response = Client().get(PATH)
        self.assertEqual(response.status_code, 200)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", self.html, re.S).group(1)
        self.assertIn("Pride in Place", h1)
        ids = ["plan-form", "broad", "priorities", "evidence", "partners", "timeline",
               "pricing", "data", "faq"]
        positions = [self.html.index(f'id="{i}"') for i in ids]
        self.assertEqual(positions, sorted(positions))

    def test_plan_form_table_maps_the_engagement_questions(self):
        """
        GIVEN the plan form asks for numbers consulted and a tick-list of methods
        WHEN the plan-form section is read
        THEN its table names them and the section links to the MHCLG guidance on gov.uk
        """
        start = self.html.index('id="plan-form"')
        section = self.html[start: self.html.index("</section>", start)]
        self.assertIn("<table", section)
        for needle in ("Number of people consulted", "paper survey", "participatory budgeting"):
            self.assertIn(needle, section)
        self.assertIn("https://www.gov.uk/government/publications/pride-in-place-programme", section)

    def test_pro_features_are_marked(self):
        """
        GIVEN paper forms, budgets on the map and reports are Pro on the plan cards
        WHEN the page is rendered
        THEN the paper-form and report cards carry the Pro chip and the budget section says Pro
        """
        self.assertRegex(self.html, r"Paper forms that carry the map\s*<span class=\"pip-pro\">Pro</span>")
        self.assertRegex(self.html, r"A report the Board can read\s*<span class=\"pip-pro\">Pro</span>")
        start = self.html.index('id="priorities"')
        self.assertIn("Budgets on the map are part of Pro", self.html[start: self.html.index("</section>", start)])

    def test_data_claims_stay_true(self):
        """
        GIVEN the hosted service runs in the United States and nothing is certified
        WHEN the page is rendered
        THEN it says so and makes no UK/EU hosting or GDPR claim, and names no competitor
        """
        self.assertIn("United States", self.html)
        self.assertIn("not certified", self.html)
        for banned in ("UK hosted", "UK-hosted", "EU hosted", "EU-hosted", "GDPR compliant",
                       "Go Vocal", "Citizen Space", "Commonplace"):
            self.assertNotIn(banned, self.html, banned)

    def test_no_currency_figure_but_our_own(self):
        """
        GIVEN the registry-wide no-competitor-price rule and programme money written in words
        WHEN the rendered page is scanned for currency figures
        THEN only Mapsurvey's own prices appear
        """
        found = set(re.findall(r"[£$€]\s?\d(?:[\d,.]*\d)?", self.html))
        self.assertFalse(found - {"$0", "$49", "$490"}, found)

    def test_faq_answers_the_boards_questions(self):
        """
        GIVEN the questions a Board, its council or its engagement partner asks
        WHEN the registry FAQ is read
        THEN each topic has a question
        """
        from survey.seo_landings import get_landing
        questions = " ".join(qa.q for qa in get_landing("pride_in_place").faq)
        for needle in ("Neighbourhood Board", "evidence", "funding", "online survey", "village",
                       "money", "account"):
            self.assertIn(needle, questions, needle)

    def test_calls_to_action_are_attributed(self):
        """
        GIVEN the page's sign-up and call links
        WHEN the page is rendered
        THEN sign-up links carry utm_source=pride_in_place and call links src=pride_in_place
        """
        self.assertIn("utm_source=pride_in_place", self.html)
        self.assertIn('/demo/?src=pride_in_place', self.html)

    def test_sitemap_and_robots_list_the_page(self):
        """
        GIVEN the registry entry
        WHEN sitemap.xml and robots.txt are fetched
        THEN both list /pride-in-place/
        """
        c = Client()
        self.assertIn("/pride-in-place/</loc>", c.get("/sitemap.xml").content.decode())
        self.assertIn("Allow: /pride-in-place/", c.get("/robots.txt").content.decode())


class PrideInPlaceAttributionTest(TestCase):
    """The demo-request source and the story topic tie traffic and proof to the page."""

    def test_demo_request_keeps_the_source(self):
        """
        GIVEN the page links to /demo/?src=pride_in_place
        WHEN the source is normalised
        THEN pride_in_place is kept, not replaced by the default
        """
        from survey.demo_request import normalise_source
        self.assertEqual(normalise_source("pride_in_place"), "pride_in_place")

    def test_tagged_story_renders_in_from_the_field(self):
        """
        GIVEN a published story tagged pride-in-place
        WHEN the page is rendered
        THEN its title appears inside the From the field block and its chip links to the page
        """
        from survey.topics import chips_for
        story = Story.objects.create(
            title="Board Priorities Map", slug="board-priorities", story_type="results",
            body="<p>Body.</p>", is_published=True, published_date=timezone.now(),
            topics=["pride-in-place"],
        )
        html = Client().get(PATH).content.decode()
        start = html.index('id="from-the-field"')
        self.assertIn("Board Priorities Map", html[start: html.index("</section>", start)])
        self.assertEqual(chips_for(story), [("Pride in Place", PATH)])
