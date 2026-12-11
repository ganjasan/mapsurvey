"""Tests for the `pro-help-channel` capability: since change free-pro-project-plans (#827) the
form is the Project enquiry, "Run a project with us", open to every workspace.

Spec: openspec/specs/pro-help-channel/spec.md. One module per capability -- see #273.
"""
from unittest import mock

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings

from survey.models import Membership, SurveyHeader

from ..models import ProHelpRequest
from .helpers import PPG_SETTINGS, make_org


def _send_now(pk):
    from billing.tasks import send_pro_help_request
    return send_pro_help_request(pk)


@override_settings(**PPG_SETTINGS)
class ProjectEnquiryTest(TestCase):
    def setUp(self):
        self.org, self.owner = make_org()
        self.editor = User.objects.create_user(username='bill_editor', password='pass', email='ed@example.test')
        Membership.objects.create(user=self.editor, organization=self.org, role='editor')
        self.url = f'/org/{self.org.slug}/help/'

    def test_free_member_sees_the_form(self):
        """
        GIVEN an editor of a Free organisation
        WHEN they open /org/<slug>/help/
        THEN the form is rendered under "Run a project with us", with a link to /services/, no Pro
             mark, no Upgrade link and no word about a trial
        """
        self.client.login(username='bill_editor', password='pass')
        r = self.client.get(self.url)
        self.assertContains(r, 'Run a project with us')
        self.assertContains(r, 'Send request')
        self.assertContains(r, 'href="/services/"')
        html = r.content.decode()
        main = html[html.index('<h4'):]
        self.assertNotIn('data-pro-state', main)
        self.assertNotIn('Upgrade', main)
        self.assertNotIn('trial', main.lower())

    def test_free_member_submits_and_mails(self):
        """
        GIVEN an editor of a Free organisation and one of its surveys
        WHEN they submit a report request
        THEN a row exists, the team mail is a [Project] request naming the plan, the confirmation
             goes to the requester, and pro_help_requested is emitted once
        """
        survey = SurveyHeader.objects.create(organization=self.org, name='park_plan')
        self.client.login(username='bill_editor', password='pass')
        with mock.patch('billing.events.emit') as emit, \
                mock.patch('billing.tasks.send_pro_help_request.delay', side_effect=_send_now), \
                self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(self.url, {'kind': 'report', 'survey': survey.pk, 'message': 'Need a council report',
                                            'contact_email': 'ed@example.test'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Received.')
        req = ProHelpRequest.objects.get()
        self.assertEqual((req.kind, req.survey, req.user), ('report', survey, self.editor))
        self.assertEqual(len(mail.outbox), 2)
        team, confirm = mail.outbox
        self.assertTrue(team.subject.startswith('[Project] '))
        self.assertIn('Need a council report', team.body)
        self.assertIn('(plan: free)', team.body)
        self.assertEqual(confirm.to, ['ed@example.test'])
        self.assertEqual(emit.call_count, 1)
        self.assertEqual(emit.call_args.args[0], 'pro_help_requested')

    def test_outsider_is_refused(self):
        """
        GIVEN a user who is not a member of the organisation
        WHEN they open or POST to its enquiry page
        THEN both answer 403 and nothing is stored
        """
        make_org('Other Org', 'other_owner')
        self.client.login(username='other_owner', password='pass')
        self.assertEqual(self.client.get(self.url).status_code, 403)
        r = self.client.post(self.url, {'kind': 'report', 'message': 'x', 'contact_email': 'a@b.c'})
        self.assertEqual(r.status_code, 403)
        self.assertFalse(ProHelpRequest.objects.exists())

    def test_survey_of_another_org_rejected(self):
        """
        GIVEN a survey that belongs to another organisation
        WHEN it is submitted with the request
        THEN validation fails and nothing is stored
        """
        other, _ = make_org('Other Org', 'other_owner')
        foreign = SurveyHeader.objects.create(organization=other, name='foreign')
        self.client.login(username='bill_owner', password='pass')
        self.client.post(self.url, {'kind': 'analysis', 'survey': foreign.pk, 'message': 'x', 'contact_email': 'a@b.c'})
        self.assertFalse(ProHelpRequest.objects.exists())
