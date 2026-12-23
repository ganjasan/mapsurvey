"""Tests for the `project-governance-docs` capability.

Spec: openspec/specs/project-governance-docs/spec.md
"""
import os

from django.conf import settings
from django.test import SimpleTestCase


class SelfHostRequirementsDocsTest(SimpleTestCase):
    """README and overview document the self-host VPS minimums."""

    def _read(self, *parts):
        with open(os.path.join(settings.BASE_DIR, *parts), encoding='utf-8') as handle:
            return handle.read()

    def test_readme_lists_minimum_vps_requirements_beside_the_docker_install(self):
        """
        GIVEN the repository README
        WHEN the Docker production install and the requirements section are read
        THEN the install links to "Minimum VPS requirements" and the section names CPU, RAM, disk, Docker, and Docker Compose
        """
        readme = self._read('README.md')
        self.assertIn('### Minimum VPS requirements', readme)
        self.assertIn('[minimum VPS requirements](#minimum-vps-requirements)', readme)
        docker_at = readme.index('### Docker (production)')
        requirements_at = readme.index('### Minimum VPS requirements')
        local_at = readme.index('### Local development')
        self.assertLess(docker_at, requirements_at)
        self.assertLess(requirements_at, local_at)
        section = readme[requirements_at:local_at]
        for needle in ('2 vCPU', '8 GB', '20 GB', 'Docker Engine', 'Docker Compose'):
            self.assertIn(needle, section)

    def test_overview_docker_quick_start_points_at_the_readme_requirements(self):
        """
        GIVEN docs/OVERVIEW.md
        WHEN the "Run it yourself" section is read
        THEN it links to the README minimum VPS requirements
        """
        overview = self._read('docs', 'OVERVIEW.md')
        self.assertIn('## Run it yourself', overview)
        self.assertIn('../README.md#minimum-vps-requirements', overview)
