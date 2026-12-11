"""The Reports feature (change reports-pro, #709). Every plan has it since change
open-features-drop-trial (#823); the gate stays as the one place a plan rule changes.

Three questions, one place:

- ``covered(org)`` — the workspace's plan includes the feature. A covered workspace's reports
  stay live and editable.
- ``use(org, user)`` — a member is about to WRITE (create a report, change a block, publish).
  True when covered; False otherwise — the caller answers with the upgrade page. Nothing is
  counted.
- ``freeze_if_lapsed(report)`` — a published report of a workspace that is NOT covered is served
  as a frozen snapshot, taken the first time it is asked for after the cover ended. Readers keep
  the link, nothing is deleted, never a 404.

The public page never refuses for the plan; only writes do.
"""
from billing import entitlements as ents

FEATURE = 'reports'


def covered(organization):
    return organization is not None and ents.for_organization(organization).has(FEATURE)


def may_write(organization):
    """Whether a write would be let through — for showing the editor as editable."""
    return covered(organization)


def use(organization, user=None):
    """Let one write through when the workspace has the feature."""
    return covered(organization)


def freeze_if_lapsed(report):
    """Freeze a published live report of a workspace without cover, as of now. Returns True when
    it froze one. Idempotent: a frozen report is left alone."""
    if not report.is_published or report.mode == 'frozen' or covered(report.organization):
        return False
    from reports.render import freeze_report
    freeze_report(report)
    return True


def lapsed_reports(organization=None):
    """Published live reports of workspaces without cover — what `freeze_if_lapsed` would freeze
    on their next view. For the ship-day count and the management command."""
    from reports.models import Report
    reports = Report.objects.filter(is_published=True).exclude(mode='frozen').select_related('organization', 'survey')
    if organization is not None:
        reports = reports.filter(organization=organization)
    return [r for r in reports if not covered(r.organization)]
