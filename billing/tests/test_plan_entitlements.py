"""Tests for the `plan-entitlements` capability.

Spec: openspec/changes/paywall-payproglobal/specs/plan-entitlements/spec.md
(after archive: openspec/specs/plan-entitlements/spec.md). One module per capability -- see #273.
"""
from datetime import timedelta
from unittest import mock

from django.contrib.auth.models import User
from django.core import mail
from django.template import Context, Template
from django.test import TestCase, override_settings
from django.utils import timezone

from survey.editor_forms import SurveyHeaderForm
from survey.models import Membership, SurveyHeader

from .. import checkout as co
from .. import entitlements as ents
from .. import ipn as ipn_mod
from .. import ppg
from ..models import (
    STATUS_ACTIVE, STATUS_CHARGED_BACK, STATUS_FINISHED, STATUS_PAST_DUE, STATUS_REFUNDED,
    STATUS_SUSPENDED, STATUS_TERMINATED, BillingEvent, CheckoutIntent, ProHelpRequest, Subscription,
)
from ..tasks import notify_lapsed
from .helpers import PPG_IP, PPG_SETTINGS, make_org, make_sub as _sub, payload, post_ipn, sign


class EntitlementsTest(TestCase):
    def setUp(self):
        self.org, self.owner = make_org()

    def test_no_subscription_is_free(self):
        """
        GIVEN an organisation without any subscription
        WHEN entitlements are computed
        THEN the plan is free with the features every plan has, and not unbranded
        """
        e = ents.for_organization(self.org)
        self.assertEqual((e.plan, e.state, e.until), ('free', 'none', None))
        self.assertTrue(e.has('api'))
        self.assertFalse(e.has('unbranded'))

    def test_active_pro_has_both_features(self):
        """
        GIVEN an active subscription with a future period end
        WHEN entitlements are computed
        THEN the plan is pro, state active, with unbranded and every opened feature
        """
        _sub(self.org)
        e = ents.for_organization(self.org)
        self.assertTrue(e.is_pro)
        self.assertEqual(e.state, 'active')
        self.assertEqual(e.features, frozenset({'unbranded', 'api', 'operator_entry', 'map_styles', 'budget_map',
                                                'sites', 'reports'}))

    def test_terminated_but_paid_is_cancelling(self):
        """
        GIVEN a terminated subscription whose period end is 10 days ahead
        WHEN entitlements are computed
        THEN the plan is still pro with state cancelling until that date
        """
        s = _sub(self.org, status=STATUS_TERMINATED, days=10)
        e = ents.for_organization(self.org)
        self.assertEqual((e.plan, e.state, e.until), ('pro', 'cancelling', s.current_period_end))

    def test_period_elapsed_is_lapsed(self):
        """
        GIVEN a suspended subscription whose period ended yesterday
        WHEN entitlements are computed
        THEN the plan is free with state lapsed
        """
        _sub(self.org, status=STATUS_SUSPENDED, days=-1)
        e = ents.for_organization(self.org)
        self.assertEqual((e.plan, e.state), ('free', 'lapsed'))

    def test_refunded_is_free_despite_future_date(self):
        """
        GIVEN a refunded subscription with a future period end still stored
        WHEN entitlements are computed
        THEN the plan is free
        """
        _sub(self.org, status=STATUS_REFUNDED, days=20)
        self.assertFalse(ents.for_organization(self.org).is_pro)

    def test_past_due_keeps_access(self):
        """
        GIVEN a past_due subscription within its period
        WHEN entitlements are computed
        THEN the plan is pro with state past_due
        """
        _sub(self.org, status=STATUS_PAST_DUE, days=5)
        e = ents.for_organization(self.org)
        self.assertEqual((e.plan, e.state), ('pro', 'past_due'))

    def test_finished_and_charged_back_are_free(self):
        for st in (STATUS_FINISHED, STATUS_CHARGED_BACK):
            Subscription.objects.all().delete()
            _sub(self.org, status=st, days=20)
            self.org._entitlements = None
            self.assertFalse(ents.for_organization(self.org).is_pro, st)

    def test_registry_drives_features(self):
        """
        GIVEN a new feature key added to the registry for plan pro
        WHEN entitlements are computed for a Pro organisation
        THEN the set contains it without any model change
        """
        from ..features import FEATURES, Feature
        _sub(self.org)
        with mock.patch.dict(FEATURES, {'custom_domain': Feature('custom_domain', frozenset({'pro'}), 'x')}):
            self.assertIn('custom_domain', ents.for_organization(self.org).features)

    def test_quota_seam_reads_entitlements(self):
        """
        GIVEN a Free organisation
        WHEN check_quota runs
        THEN it returns None and consulted the entitlement lookup
        """
        from survey.ai.quota import check_quota
        with mock.patch('billing.entitlements.for_organization', wraps=ents.for_organization) as spy:
            self.assertIsNone(check_quota(self.org, 'draft'))
            spy.assert_called_once()

    def test_template_tag_and_decorator(self):
        """
        GIVEN a Pro and a Free organisation
        WHEN has_feature is evaluated in a template
        THEN it is true only for the Pro one
        """
        free_org, _ = make_org('Free Org', 'free_owner')
        _sub(self.org)
        t = Template('{% load billing_tags %}{% has_feature org "unbranded" as u %}{{ u }}')
        self.assertEqual(t.render(Context({'org': self.org})), 'True')
        self.assertEqual(t.render(Context({'org': free_org})), 'False')

    def test_opened_features_are_on_the_free_plan(self):
        """
        GIVEN the feature registry
        WHEN the free plan's features are read
        THEN the six opened features are in it and unbranded is not
        """
        from ..features import PLAN_FREE, features_for_plan
        self.assertEqual(features_for_plan(PLAN_FREE), frozenset(
            {'api', 'operator_entry', 'map_styles', 'sites', 'budget_map', 'reports'}))

    def test_pro_adds_only_the_unbranded_survey(self):
        """
        GIVEN the feature registry after change free-pro-project-plans (#827)
        WHEN the Pro plan's features are compared with the free plan's
        THEN the difference is exactly unbranded: hands-on help is the Project, not a feature
        """
        from ..features import FEATURES, PLAN_FREE, PLAN_PRO, features_for_plan
        self.assertEqual(features_for_plan(PLAN_PRO) - features_for_plan(PLAN_FREE), frozenset({'unbranded'}))
        self.assertNotIn('pro_help', FEATURES)

    def test_a_live_grant_only_covers_what_it_holds(self):
        """
        GIVEN a Free organisation with a live grant of the retired trial holding unbranded
        WHEN has / covers are read, and has_feature in a template; then after the grant expires
        THEN has is false, covers and the tag are true (the badge stays off); after expiry covers is false
        """
        from ..models import EntitlementGrant
        from .helpers import live_grant
        grant = live_grant(self.org, 'unbranded')
        ents.forget(self.org)
        e = ents.for_organization(self.org)
        self.assertFalse(e.has('unbranded'))
        self.assertTrue(e.covers('unbranded'))
        self.assertTrue(e.covers('api'))
        t = Template('{% load billing_tags %}{% has_feature org "unbranded" as u %}{{ u }}')
        self.assertEqual(t.render(Context({'org': self.org})), 'True')
        EntitlementGrant.objects.filter(pk=grant.pk).update(expires_at=timezone.now() - timedelta(seconds=1))
        ents.forget(self.org)
        self.assertFalse(ents.for_organization(self.org).covers('unbranded'))

    def test_decorator_refuses_a_pro_only_feature_and_admits_an_opened_one(self):
        """
        GIVEN views decorated with require_feature("unbranded") and require_feature("operator_entry")
        WHEN a member of a Free organisation calls them, even with a live grant holding unbranded
        THEN the first is 403 without a word about a trial, the second runs, and no grant is created
        """
        from django.http import HttpResponse
        from django.test import RequestFactory
        from ..gates import require_feature
        from ..models import EntitlementGrant
        from .helpers import live_grant
        ran = lambda request: HttpResponse('ran')  # noqa: E731
        request = RequestFactory().get('/x/')
        request.user = self.owner
        refused = require_feature('unbranded', lambda request: self.org)(ran)(request)
        self.assertEqual(refused.status_code, 403)
        self.assertNotIn(b'trial', refused.content.lower())
        self.assertEqual(require_feature('operator_entry', lambda request: self.org)(ran)(request).content, b'ran')
        self.assertFalse(EntitlementGrant.objects.exists())
        live_grant(self.org, 'unbranded')
        ents.forget(self.org)
        self.assertEqual(require_feature('unbranded', lambda request: self.org)(ran)(request).status_code, 403)


class NotifyLapsedTest(TestCase):
    def setUp(self):
        self.org, self.owner = make_org()

    def test_lapse_notified_once(self):
        """
        GIVEN a suspended subscription whose period ended yesterday
        WHEN notify_lapsed runs twice
        THEN one event and one owner email, and a second run sends nothing
        """
        _sub(self.org, status=STATUS_SUSPENDED, days=-1)
        _sub(self.org, status=STATUS_ACTIVE, days=10, ppg_subscription_id='222', superseded_at=None)
        with mock.patch('billing.events.emit') as emit:
            self.assertEqual(notify_lapsed(), 1)
            self.assertEqual(notify_lapsed(), 0)
        self.assertEqual([c.args[0] for c in emit.call_args_list], ['plan_lapsed'])
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('has ended', mail.outbox[0].subject)


class ProBadgeTest(TestCase):
    """The one Pro mark: two states, only on Pro-only features (change open-features-drop-trial)."""

    def setUp(self):
        self.org, self.owner = make_org()

    def _render(self, key, **ctx):
        t = Template('{% load billing_tags %}{% pro_badge org key %}')
        ents.forget(self.org)
        return t.render(Context({'org': self.org, 'key': key, **ctx}))

    def test_two_states(self):
        """
        GIVEN the unbranded feature on a Free workspace, then on Pro
        WHEN the tag renders
        THEN it reads a locked Pro linking to Plan & billing, then a quiet "Pro"
        """
        html = self._render('unbranded')
        self.assertIn('data-pro-state="locked"', html)
        self.assertIn(f'/org/{self.org.slug}/billing/', html)
        _sub(self.org)
        self.assertIn('data-pro-state="plan"', self._render('unbranded'))

    def test_no_mark_on_a_feature_of_the_free_plan(self):
        """
        GIVEN the api feature, which every plan has
        WHEN the tag renders on a Free and on a Pro workspace
        THEN it renders nothing
        """
        self.assertEqual(self._render('api').strip(), '')
        _sub(self.org)
        self.assertEqual(self._render('api').strip(), '')

    def test_locked_inside_a_link_is_a_span(self):
        """
        GIVEN a Free workspace
        WHEN the tag renders for unbranded with link=False
        THEN the locked mark is a span, not a nested link
        """
        t = Template('{% load billing_tags %}{% pro_badge org "unbranded" link=False %}')
        html = t.render(Context({'org': self.org}))
        self.assertIn('<span class="pro-badge pro-badge--locked"', html)
        self.assertNotIn('<a ', html)

    @override_settings(DEBUG=True)
    def test_unknown_feature_raises_under_debug(self):
        """
        GIVEN DEBUG
        WHEN the tag is used with a key that is not in the registry
        THEN it raises
        """
        from django.template import TemplateSyntaxError
        with self.assertRaises(TemplateSyntaxError):
            self._render('no_such_feature')

    def test_no_hand_written_pro_labels(self):
        """
        GIVEN the product templates
        WHEN they are searched for a hand-written Pro label (the old `badge badge-light">Pro<` / "Pro help")
        THEN none is found outside the tag's own template
        """
        import pathlib
        root = pathlib.Path(__file__).resolve().parents[2]
        hits = []
        for path in list(root.glob('survey/templates/**/*.html')) + list(root.glob('billing/templates/**/*.html')) \
                + list(root.glob('api/templates/**/*.html')):
            text = path.read_text(encoding='utf-8')
            if 'badge badge-light">Pro<' in text or '{% trans "Pro help" %}' in text:
                hits.append(str(path.relative_to(root)))
        self.assertEqual(hits, [])


class HelpEntriesTest(TestCase):
    """The menus' "ask us" entries (change pro-trial-auto, #438; Project enquiry since #827)."""

    def setUp(self):
        self.org, self.owner = make_org()

    def _render(self, **ctx):
        t = Template('{% include "billing/_help_entries.html" %}')
        return t.render(Context({'active_org': self.org, **ctx}))

    def test_idea_is_free_and_comes_first(self):
        """
        GIVEN a Free workspace with the support chat configured
        WHEN the entries render
        THEN "Suggest an idea or report a bug" comes first and opens the chat with the topic, then
             "Run a project with us" linking to the enquiry page, and neither carries a Pro mark
        """
        html = self._render(SUPPORT_CHAT=True)
        idea, project = html.index('Suggest an idea or report a bug'), html.index('Run a project with us')
        self.assertLess(idea, project)
        self.assertIn("topic: 'feature_request'", html)
        self.assertIn(f'href="/org/{self.org.slug}/help/"', html)
        self.assertNotIn('data-pro-state', html)

    def test_mail_fallback_without_chat(self):
        """
        GIVEN no support chat but a contact address
        WHEN the entries render
        THEN the idea entry is a mailto link
        """
        html = self._render(SUPPORT_CHAT=False, CONTACT_EMAIL='team@example.test')
        self.assertIn('mailto:team@example.test', html)
