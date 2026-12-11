"""Tests for the `audience-pages` capability (openspec/specs/audience-pages/spec.md).

Moved from survey/tests.py by #273; classes are unchanged.
"""
from django.test import TestCase, Client


class AudienceLandingPagesTest(TestCase):
    """Audience "for …" pages: planners and researchers (SEO + UTM + discoverability)."""

    def test_planners_page(self):
        """
        GIVEN the urban-planners page
        WHEN requested
        THEN it renders with planner SEO and a planners-UTM CTA
        """
        resp = Client().get("/for-planners/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Mapsurvey for urban planners")
        self.assertContains(resp, "for-planners/")
        self.assertContains(resp, "utm_source=planners")

    def test_researchers_page(self):
        """
        GIVEN the researchers page
        WHEN requested
        THEN it renders with researcher SEO and a researchers-UTM CTA
        """
        resp = Client().get("/for-researchers/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Mapsurvey for researchers")
        self.assertContains(resp, "for-researchers/")
        self.assertContains(resp, "utm_source=researchers")

    def test_both_in_sitemap_and_robots(self):
        """
        GIVEN the pages should be indexable
        WHEN sitemap.xml and robots.txt are fetched
        THEN both audience pages are listed / allowed
        """
        c = Client()
        sm = c.get("/sitemap.xml")
        self.assertContains(sm, "/for-planners/")
        self.assertContains(sm, "/for-researchers/")
        rb = c.get("/robots.txt")
        self.assertContains(rb, "/for-planners/")
        self.assertContains(rb, "/for-researchers/")


class ForGovernmentLandingTest(TestCase):
    """Local-government page positioned as the open-source community engagement platform."""

    def test_page_renders_with_engagement_positioning_and_utm(self):
        """
        GIVEN the for-government page
        WHEN requested
        THEN it renders with the community-engagement-platform positioning and a government-UTM CTA
        """
        resp = Client().get("/for-government/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "community engagement platform")
        self.assertContains(resp, "for-government/")
        self.assertContains(resp, "utm_source=government")

    def test_in_sitemap_and_robots(self):
        c = Client()
        self.assertContains(c.get("/sitemap.xml"), "/for-government/")
        self.assertContains(c.get("/robots.txt"), "/for-government/")


class MobileSolutionsTest(TestCase):
    """Spec audience-pages / Requirement: Solutions is collapsed on a phone (#830)."""

    def test_button_reports_its_state(self):
        """
        GIVEN any page built on base_landing.html
        WHEN it is rendered
        THEN the Solutions button starts with aria-expanded="false" and its click both toggles
             is-open on the item and writes the new state into aria-expanded
        """
        html = Client().get("/").content.decode()
        start = html.index('class="landing-nav__dd-btn"')
        button = html[start:html.index(">", start)]
        self.assertIn('aria-expanded="false"', button)
        self.assertIn("this.setAttribute('aria-expanded', this.parentElement.classList.toggle('is-open'))", button)

    def test_burger_menu_keeps_solutions_collapsed(self):
        """
        GIVEN landing.css
        WHEN its burger-menu block (max-width: 1100px) is read
        THEN the Solutions button is clickable, hover and focus do not open the sub-list, is-open
             does, and the old always-open flattening is gone
        """
        import os
        import re
        from django.conf import settings
        with open(os.path.join(settings.BASE_DIR, "survey", "assets", "css", "landing.css")) as fh:
            css = fh.read()
        start = css.index("@media (max-width: 1100px)")
        block = css[start:css.index("\n}\n", start)]
        self.assertNotIn("pointer-events: none", block)
        self.assertRegex(block, r"\.landing-nav__dd:hover \.landing-nav__dd-menu,\s*\.landing-nav__dd:focus-within \.landing-nav__dd-menu \{ display: none; \}")
        hide = block.index(".landing-nav__dd:focus-within .landing-nav__dd-menu { display: none; }")
        show = block.index(".landing-nav__dd.is-open .landing-nav__dd-menu { display: block; }")
        self.assertLess(hide, show, "is-open must come after the hover/focus rule to win")
        # The bare sub-list rule (not the .is-open one) must not force it open.
        self.assertIsNone(re.search(r"^\s*\.landing-nav__dd-menu \{[^}]*display: block", block, re.M))

