"""The free-plan limit announcement (spec free-plan-limit-announcement, change #819)."""
from datetime import date
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from billing.tests.helpers import make_sub
from survey import limit_announcement as la
from survey.models import Answer, CreatorPreferences, Membership, Question, SurveyHeader, SurveySession
from survey.tests.helpers import _make_org, _make_survey_with_section

RUNNING = override_settings(FREE_RESPONSE_LIMIT_FROM=date(2099, 1, 12))
ENDED = override_settings(FREE_RESPONSE_LIMIT_FROM=date(2000, 1, 12))


def _sessions(survey, question, answered, empty=0, **fields):
    """`answered` sessions with one top-level answer each, plus `empty` without any."""
    rows = SurveySession.objects.bulk_create(
        [SurveySession(survey=survey, start_datetime=timezone.now(), **fields)
         for _ in range(answered + empty)])
    Answer.objects.bulk_create(
        [Answer(survey_session=s, question=question, text='x') for s in rows[:answered]])
    return rows


class _Base(TestCase):
    def setUp(self):
        self.org = _make_org('Limit Org')
        self.user = User.objects.create_user('limit_owner', password='pw', email='o@example.test')
        Membership.objects.create(user=self.user, organization=self.org, role='owner')
        self.survey, self.section = _make_survey_with_section(self.org, 'big_survey', owner=self.user)
        self.question = Question.objects.create(
            survey_section=self.section, code='Q1', name='Why?', input_type='text', order_number=1)
        self.client.force_login(self.user)

    def page(self):
        return self.client.get(reverse('editor_account_preferences'))


@RUNNING
class AudienceTest(_Base):

    def test_free_workspace_sees_strip_and_modal(self):
        """
        GIVEN a free workspace before the switch-on date
        WHEN its owner opens an editor page
        THEN the strip and the modal (set to open on load) are rendered
        """
        html = self.page().content.decode()
        self.assertIn('data-testid="limit-strip"', html)
        self.assertIn('id="msLimitModal"', html)
        self.assertIn('data-open-on-load="1"', html)

    def test_pro_workspace_sees_nothing(self):
        """
        GIVEN a workspace with an active Pro subscription
        WHEN its owner opens an editor page
        THEN neither strip nor modal is rendered
        """
        make_sub(self.org)
        html = self.page().content.decode()
        self.assertNotIn('limit-strip', html)
        self.assertNotIn('msLimitModal', html)

    def test_trial_is_not_pro(self):
        """
        GIVEN a free workspace (the trial keeps the plan free)
        WHEN the audience is asked
        THEN the workspace is in it, because only the paid plan lifts the limit
        """
        self.assertTrue(la.in_audience(self.org))

    @ENDED
    def test_announcement_ends_on_the_date(self):
        """
        GIVEN the switch-on date has passed
        WHEN the owner of a free workspace opens an editor page
        THEN nothing about the announcement is rendered
        """
        self.assertNotIn('msLimitModal', self.page().content.decode())

    def test_dashboard_base_carries_it_too(self):
        """
        GIVEN a free workspace with a survey
        WHEN the owner opens the dashboard (which extends base.html)
        THEN the strip is there as well
        """
        self.assertIn('data-testid="limit-strip"', self.client.get(reverse('editor')).content.decode())


@RUNNING
class AcknowledgementTest(_Base):

    def test_got_it_is_remembered(self):
        """
        GIVEN a creator who has not acknowledged the announcement
        WHEN they press Got it
        THEN the time is stored and the next page renders the strip without opening the modal
        """
        with patch('survey.product_events.emit') as emit:
            r = self.client.post(reverse('limit_announcement_action'), {'action': 'ack'})
        self.assertEqual(r.status_code, 204)
        self.assertIsNotNone(CreatorPreferences.objects.get(user=self.user).limit_announcement_seen_at)
        self.assertEqual(emit.call_args[0][0], 'limit_announcement_acknowledged')
        html = self.page().content.decode()
        self.assertIn('data-open-on-load="0"', html)
        self.assertIn('data-testid="limit-strip"', html)

    def test_a_modal_control_also_acknowledges(self):
        """
        GIVEN a creator who has not acknowledged the announcement
        WHEN they press See Pro inside the modal
        THEN the click is an event with target and surface, and the modal counts as answered
        """
        with patch('survey.product_events.emit') as emit:
            r = self.client.post(reverse('limit_announcement_action'),
                                 {'action': 'click', 'target': 'pro', 'surface': 'modal'})
        self.assertEqual(r.status_code, 204)
        name, _user, props = emit.call_args[0]
        self.assertEqual(name, 'limit_announcement_clicked')
        self.assertEqual((props['target'], props['surface'], props['org_id']), ('pro', 'modal', self.org.pk))
        self.assertIsNotNone(CreatorPreferences.objects.get(user=self.user).limit_announcement_seen_at)

    def test_closing_the_modal_counts_as_read(self):
        """
        GIVEN an unacknowledged creator
        WHEN they close the modal with ×, Escape or the backdrop
        THEN the acknowledgement is stored with how=close and the modal does not open on the next page
        """
        with patch('survey.product_events.emit') as emit:
            r = self.client.post(reverse('limit_announcement_action'), {'action': 'ack', 'how': 'close'})
        self.assertEqual(r.status_code, 204)
        self.assertEqual(emit.call_args[0][2]['how'], 'close')
        self.assertIn('data-open-on-load="0"', self.page().content.decode())

    def test_closed_strip_stays_closed(self):
        """
        GIVEN a creator who acknowledged the modal
        WHEN they close the strip with its ×
        THEN no later editor page renders the strip or the modal
        """
        self.client.post(reverse('limit_announcement_action'), {'action': 'ack'})
        self.client.post(reverse('limit_announcement_action'),
                         {'action': 'click', 'target': 'close', 'surface': 'strip'})
        self.assertIsNotNone(CreatorPreferences.objects.get(user=self.user).limit_strip_closed_at)
        html = self.page().content.decode()
        self.assertNotIn('limit-strip', html)
        self.assertNotIn('msLimitModal', html)

    def test_closed_strip_still_lets_the_modal_open(self):
        """
        GIVEN a creator who closed the strip but never answered the modal
        WHEN they open an editor page
        THEN the modal still opens on load, without the strip
        """
        self.client.post(reverse('limit_announcement_action'),
                         {'action': 'click', 'target': 'close', 'surface': 'strip'})
        html = self.page().content.decode()
        self.assertNotIn('data-testid="limit-strip"', html)
        self.assertIn('data-open-on-load="1"', html)

    def test_strip_click_does_not_acknowledge(self):
        """
        GIVEN a creator who has not acknowledged the announcement
        WHEN they press Details on the strip
        THEN the click is recorded but the modal still opens on the next page
        """
        self.client.post(reverse('limit_announcement_action'),
                         {'action': 'click', 'target': 'details', 'surface': 'strip'})
        self.assertIn('data-open-on-load="1"', self.page().content.decode())

    def test_unknown_values_are_refused(self):
        """
        GIVEN the endpoint
        WHEN it gets a target or action it does not know
        THEN it answers 400 and records nothing
        """
        with patch('survey.product_events.emit') as emit:
            self.assertEqual(self.client.post(reverse('limit_announcement_action'),
                                              {'action': 'click', 'target': 'x', 'surface': 'modal'}).status_code, 400)
            self.assertEqual(self.client.post(reverse('limit_announcement_action'),
                                              {'action': 'nope'}).status_code, 400)
        emit.assert_not_called()

    def test_rendering_alone_emits_nothing(self):
        """
        GIVEN an unacknowledged creator
        WHEN a page that would open the modal is rendered (by a client that runs no script)
        THEN no announcement event goes out, so other views' event assertions stay exact
        """
        with patch('survey.product_events.emit') as emit:
            self.page()
        self.assertFalse([c for c in emit.call_args_list if c[0][0].startswith('limit_announcement')])

    def test_shown_is_reported_by_the_page(self):
        """
        GIVEN the modal opened on load
        WHEN the page reports it
        THEN `limit_announcement_shown` goes out with the workspace id and the count of surveys over the limit
        """
        with patch('survey.product_events.emit') as emit:
            r = self.client.post(reverse('limit_announcement_action'),
                                 {'action': 'shown', 'surveys_over_limit': '2'})
        self.assertEqual(r.status_code, 204)
        name, _user, props = emit.call_args[0]
        self.assertEqual((name, props['org_id'], props['surveys_over_limit']),
                         ('limit_announcement_shown', self.org.pk, 2))


@RUNNING
class CountsTest(_Base):

    def test_surveys_over_the_limit_are_named(self):
        """
        GIVEN one survey with 51 answered sessions (split across a version) and one with 30
        WHEN the modal renders
        THEN it names the first with 51 and not the second
        """
        version = SurveyHeader.objects.create(name='big_survey_v1', organization=self.org,
                                              canonical_survey=self.survey)
        _sessions(self.survey, self.question, 40)
        _sessions(version, self.question, 11)
        small, small_section = _make_survey_with_section(self.org, 'small_survey')
        q2 = Question.objects.create(survey_section=small_section, code='Q2', name='?', input_type='text',
                                     order_number=1)
        _sessions(small, q2, 30)
        over = la.surveys_over_limit(self.org)
        self.assertEqual([(s.name, n) for s, n in over], [('big_survey', 51)])
        html = self.page().content.decode()
        self.assertIn('data-testid="limit-over"', html)
        self.assertIn('big_survey', html)
        self.assertNotIn('small_survey', html)

    def test_empty_and_trashed_sessions_do_not_count(self):
        """
        GIVEN 50 answered sessions, 40 empty ones and 5 trashed answered ones
        WHEN the response count is taken
        THEN it is 50, which is not above the limit
        """
        _sessions(self.survey, self.question, 50, empty=40)
        _sessions(self.survey, self.question, 5, is_deleted=True)
        self.assertEqual(la.response_count(self.survey), 50)
        self.assertEqual(la.surveys_over_limit(self.org), [])

    def _responses(self):
        return self.client.get(reverse('editor_survey_analytics', args=[self.survey.uuid])).content.decode()

    def test_one_strip_names_the_survey_above_the_limit(self):
        """
        GIVEN a survey of a free workspace with 51 answered sessions
        WHEN its Responses page opens
        THEN the page carries ONE strip, and it names this survey's count and opens the export dialog
        """
        _sessions(self.survey, self.question, 51)
        html = self._responses()
        self.assertEqual(html.count('data-testid="limit-strip"'), 1)
        self.assertIn('data-testid="limit-strip-survey"', html)
        self.assertIn('This survey has 51 responses', html)
        self.assertIn('data-target-name="export" data-surface="responses"', html)

    def test_closed_strip_stays_closed_on_responses(self):
        """
        GIVEN a survey with 51 answered sessions and a creator who answered the modal
        WHEN they close the strip on its Responses page and open the page again
        THEN no strip is shown there or on any other editor page
        """
        _sessions(self.survey, self.question, 51)
        self.client.post(reverse('limit_announcement_action'), {'action': 'ack'})
        self.client.post(reverse('limit_announcement_action'),
                         {'action': 'click', 'target': 'close', 'surface': 'responses',
                          'survey_id': str(self.survey.id)})
        self.assertNotIn('data-testid="limit-strip"', self._responses())
        self.assertNotIn('data-testid="limit-strip"', self.page().content.decode())

    def test_general_strip_at_the_limit(self):
        """
        GIVEN a survey with exactly 50 answered sessions and 10 empty ones
        WHEN its Responses page opens
        THEN the strip speaks generally, without a survey count
        """
        _sessions(self.survey, self.question, 50, empty=10)
        html = self._responses()
        self.assertIn('data-testid="limit-strip"', html)
        self.assertNotIn('data-testid="limit-strip-survey"', html)

    def test_no_strip_on_pro(self):
        """
        GIVEN a Pro workspace whose survey has 51 answered sessions
        WHEN its Responses page opens
        THEN no strip is shown
        """
        make_sub(self.org)
        _sessions(self.survey, self.question, 51)
        self.assertNotIn('data-testid="limit-strip"', self._responses())


class TermsTest(TestCase):

    def test_terms_state_the_limit(self):
        """
        GIVEN the Terms of use
        WHEN anyone opens them
        THEN they state the free plan's response limit and its date
        """
        html = self.client.get(reverse('terms_page')).content.decode()
        self.assertIn('From 12 January 2027, a workspace on the free plan sees and exports the first 50 responses', html)
