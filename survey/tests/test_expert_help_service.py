"""Tests for the `expert-help-service` capability (openspec/specs/expert-help-service/spec.md).

Since change free-pro-project-plans (#827) /services/ is the Project page.
"""
from django.test import Client, TestCase


class ServicesPageTest(TestCase):
    """/services/: the Project, a participation project run with the Mapsurvey team."""

    def test_page_walks_from_the_tender_to_the_handoff(self):
        """
        GIVEN the services page
        WHEN an anonymous visitor requests it
        THEN it renders with the Project headline, the steps from a free demo for the proposal to
             the workspace handed to the client, a link to /pricing/#project, two "Talk to us"
             buttons to /demo/?src=services, and no price figure
        """
        resp = Client().get("/services/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Run your engagement project with us")
        self.assertContains(resp, "We build a demo on Mapsurvey that you can put into your proposal, free.")
        self.assertContains(resp, "At the end the workspace, with every response and the report, goes to your client.")
        self.assertContains(resp, 'href="/pricing/#project"')
        self.assertContains(resp, 'href="/demo/?src=services" class="btn-primary-landing">Talk to us', count=2)
        self.assertNotRegex(resp.content.decode(), r"[$€£]\s?\d")

    def test_in_sitemap_and_robots(self):
        """
        GIVEN the services page
        WHEN sitemap.xml and robots.txt are fetched
        THEN both list /services/
        """
        c = Client()
        self.assertContains(c.get("/sitemap.xml"), "/services/")
        self.assertContains(c.get("/robots.txt"), "/services/")
