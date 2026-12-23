"""Tests for the `survey-language-selection` capability (openspec/specs/survey-language-selection/spec.md).

Moved from survey/tests.py by #273; classes are unchanged.
"""
import re
from datetime import timedelta

from django.conf import settings as dj_settings
from django.contrib.auth.models import User
from django.test import TestCase, Client
from django.utils import timezone, translation
from survey.models import Membership, Organization, SurveyHeader, SurveySection, SurveySession
from survey.tests.helpers import _make_org


class LanguageSelectionTest(TestCase):
    """Tests for language selection view and flow."""

    def setUp(self):
        """Set up test data for language selection tests."""
        self.client = Client()
        self.org = Organization.objects.create(name="Lang Test Org")
        self.multilang_survey = SurveyHeader.objects.create(
            name="multilang_test",
            organization=self.org,
            available_languages=["en", "ru", "de"],
            status='published',
        )
        self.single_lang_survey = SurveyHeader.objects.create(
            name="singlelang_test",
            organization=self.org,
            available_languages=[],
            status='published',
        )
        self.section = SurveySection.objects.create(
            survey_header=self.multilang_survey,
            name="section1",
            title="Test Section",
            code="S1",
            is_head=True
        )
        self.single_section = SurveySection.objects.create(
            survey_header=self.single_lang_survey,
            name="section1",
            title="Single Lang Section",
            code="SL1",
            is_head=True
        )

    def test_language_selection_page_displays_for_multilang_survey(self):
        """
        GIVEN a multilingual survey
        WHEN user visits language selection URL
        THEN language options are displayed
        """
        response = self.client.get('/surveys/multilang_test/language/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'English')
        self.assertContains(response, 'Русский')
        self.assertContains(response, 'Deutsch')

    def test_language_selection_redirects_for_single_lang_survey(self):
        """
        GIVEN a single-language survey
        WHEN user visits language selection URL
        THEN user is redirected to survey entry (using UUID)
        """
        response = self.client.get('/surveys/singlelang_test/language/')

        self.assertEqual(response.status_code, 302)
        self.assertIn(str(self.single_lang_survey.uuid), response.url)

    def test_one_language_survey_entry_skips_picker(self):
        """
        GIVEN a survey with exactly one language
        WHEN a respondent enters the survey
        THEN they go straight to the first section, not the language picker
        """
        survey = SurveyHeader.objects.create(
            name="one_lang_entry", organization=self.org,
            available_languages=["de"], status='published',
        )
        SurveySection.objects.create(
            survey_header=survey, name="s1", title="S", code="S1", is_head=True,
        )
        response = self.client.get('/surveys/one_lang_entry/')
        self.assertEqual(response.status_code, 302)
        self.assertNotIn('language', response.url)
        self.assertIn('s1', response.url)

    def test_one_language_section_records_that_language_on_session(self):
        """
        GIVEN a survey with exactly one language and no chosen language
        WHEN a respondent opens its first section
        THEN it renders and the created SurveySession stores that language
        """
        survey = SurveyHeader.objects.create(
            name="one_lang_section", organization=self.org,
            available_languages=["de"], status='published',
        )
        SurveySection.objects.create(
            survey_header=survey, name="s1", title="S", code="S1", is_head=True,
        )
        response = self.client.get(f'/surveys/{survey.uuid}/s1/')
        self.assertEqual(response.status_code, 200)
        session = SurveySession.objects.filter(survey=survey).latest('id')
        self.assertEqual(session.language, 'de')

    def test_two_language_survey_entry_redirects_to_picker(self):
        """
        GIVEN a survey with two or more languages
        WHEN a respondent enters the survey
        THEN they are redirected to the language selection screen
        """
        response = self.client.get('/surveys/multilang_test/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('language', response.url)

    def test_language_selection_creates_session_with_language(self):
        """
        GIVEN a multilingual survey
        WHEN user selects a language
        THEN session is created with selected language
        """
        response = self.client.post(
            '/surveys/multilang_test/language/',
            {'language': 'ru'}
        )

        self.assertEqual(response.status_code, 302)
        session_id = self.client.session.get('survey_session_id')
        self.assertIsNotNone(session_id)

        session = SurveySession.objects.get(pk=session_id)
        self.assertEqual(session.language, 'ru')

    def test_language_selection_stores_language_in_django_session(self):
        """
        GIVEN a multilingual survey
        WHEN user selects a language
        THEN Django session contains selected language
        """
        self.client.post(
            '/surveys/multilang_test/language/',
            {'language': 'de'}
        )

        self.assertEqual(self.client.session.get('survey_language'), 'de')

    def test_language_selection_redirects_to_first_section(self):
        """
        GIVEN a multilingual survey with sections
        WHEN user selects a language
        THEN user is redirected to first section
        """
        response = self.client.post(
            '/surveys/multilang_test/language/',
            {'language': 'en'}
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn('section1', response.url)

    def test_language_selection_ignores_invalid_language(self):
        """
        GIVEN a multilingual survey
        WHEN user submits invalid language code
        THEN selection page is shown again (no redirect)
        """
        response = self.client.post(
            '/surveys/multilang_test/language/',
            {'language': 'invalid'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(self.client.session.get('survey_session_id'))


class SurveyFlowIntegrationTest(TestCase):
    """Tests for survey flow with multilingual support."""

    def setUp(self):
        """Set up test data for flow tests."""
        self.client = Client()
        self.org = Organization.objects.create(name="Flow Test Org")
        self.multilang_survey = SurveyHeader.objects.create(
            name="flow_multilang",
            organization=self.org,
            available_languages=["en", "ru"],
            status='published',
        )
        self.single_lang_survey = SurveyHeader.objects.create(
            name="flow_singlelang",
            organization=self.org,
            available_languages=[],
            status='published',
        )
        self.multi_section = SurveySection.objects.create(
            survey_header=self.multilang_survey,
            name="section1",
            title="Multi Section",
            code="MS1",
            is_head=True
        )
        self.single_section = SurveySection.objects.create(
            survey_header=self.single_lang_survey,
            name="section1",
            title="Single Section",
            code="SS1",
            is_head=True
        )

    def test_survey_header_redirects_to_language_select_for_multilang(self):
        """
        GIVEN a multilingual survey
        WHEN user visits survey entry URL
        THEN user is redirected to language selection
        """
        response = self.client.get('/surveys/flow_multilang/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('language', response.url)

    def test_survey_header_redirects_to_section_for_singlelang(self):
        """
        GIVEN a single-language survey
        WHEN user visits survey entry URL
        THEN user is redirected directly to first section
        """
        response = self.client.get('/surveys/flow_singlelang/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('section1', response.url)

    def test_section_redirects_to_language_select_if_no_language(self):
        """
        GIVEN a multilingual survey
        WHEN user visits section directly without language selection
        THEN user is redirected to language selection
        """
        response = self.client.get('/surveys/flow_multilang/section1/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('language', response.url)

    def test_section_accessible_after_language_selection(self):
        """
        GIVEN a multilingual survey with language selected
        WHEN user visits section
        THEN section is displayed
        """
        # First select language
        self.client.post('/surveys/flow_multilang/language/', {'language': 'en'})

        # Then access section
        response = self.client.get('/surveys/flow_multilang/section1/')

        self.assertEqual(response.status_code, 200)

    def test_section_accessible_for_singlelang_without_language(self):
        """
        GIVEN a single-language survey
        WHEN user visits section directly
        THEN section is displayed (no language selection needed)
        """
        response = self.client.get('/surveys/flow_singlelang/section1/')

        self.assertEqual(response.status_code, 200)

    def test_selected_language_passed_to_section_context(self):
        """
        GIVEN a multilingual survey with Russian selected
        WHEN section is rendered
        THEN template context contains selected_language='ru'
        """
        self.client.post('/surveys/flow_multilang/language/', {'language': 'ru'})
        response = self.client.get('/surveys/flow_multilang/section1/')

        self.assertEqual(response.context['selected_language'], 'ru')


class RespondentPageLanguageTest(TestCase):
    """Every respondent page renders in the survey's language (#285).

    Only the language picker and the sections used to activate it; the thanks,
    password, closed, not-yet-open and report pages followed the browser, so a
    respondent with an English browser finished a Polish survey on an English page.
    `Content-Language` is what LocaleMiddleware reports as the active language.
    """

    def setUp(self):
        self.org = _make_org('LangPagesOrg')
        self.user = User.objects.create_user('lang_pages_owner', password='pw')
        Membership.objects.create(user=self.user, organization=self.org, role='owner')

    def _survey(self, languages, **kwargs):
        survey = SurveyHeader.objects.create(
            name=f'lang-{"-".join(languages)}', organization=self.org, created_by=self.user,
            status=kwargs.pop('status', 'published'), visibility='public',
            available_languages=languages, redirect_url='#', **kwargs)
        SurveySection.objects.create(survey_header=survey, name='s1', code='S1', is_head=True)
        return survey

    @staticmethod
    def _in(lang, msgid):
        with translation.override(lang):
            text = translation.gettext(msgid)
        assert text != msgid, f'{msgid!r} has no {lang} translation'
        return text

    def test_thanks_page_follows_the_survey_not_the_browser(self):
        """
        GIVEN a respondent with an English browser who took a survey in Arabic
        WHEN the thanks page renders
        THEN it is in Arabic, the share button and its confirmation included
        """
        survey = self._survey(['en', 'ar'])
        session = self.client.session
        session['survey_language'] = 'ar'
        session.save()

        response = self.client.get(f'/surveys/{survey.uuid}/thanks/', HTTP_ACCEPT_LANGUAGE='en')

        self.assertEqual(response.headers['Content-Language'], 'ar')
        self.assertContains(response, self._in('ar', 'Share this survey'))
        self.assertContains(response, self._in('ar', 'Link copied!'))

    def test_password_gate_of_a_single_language_survey(self):
        """
        GIVEN a password-protected survey whose only language is German
        WHEN a respondent with an English browser enters a wrong password
        THEN the page and the error are in German
        """
        survey = self._survey(['de'])
        survey.set_password('right')
        survey.save()

        response = self.client.post(
            f'/surveys/{survey.uuid}/password/', {'password': 'wrong'}, HTTP_ACCEPT_LANGUAGE='en')

        self.assertEqual(response.headers['Content-Language'], 'de')
        self.assertContains(response, self._in('de', 'Incorrect password'))

    def test_password_gate_before_a_language_is_chosen_uses_the_browser(self):
        """
        GIVEN a password-protected survey offering English and French
        WHEN a respondent with a French browser opens it before picking a language
        THEN the password page is in French
        """
        survey = self._survey(['en', 'fr'])
        survey.set_password('right')
        survey.save()

        response = self.client.get(f'/surveys/{survey.uuid}/password/', HTTP_ACCEPT_LANGUAGE='fr')

        self.assertEqual(response.headers['Content-Language'], 'fr')

    def test_closed_survey_page(self):
        """
        GIVEN a closed survey whose language is Spanish
        WHEN a respondent with an English browser opens it
        THEN the closed page is in Spanish
        """
        survey = self._survey(['es'], status='closed')

        response = self.client.get(f'/surveys/{survey.uuid}/', HTTP_ACCEPT_LANGUAGE='en', follow=True)

        self.assertEqual(response.headers['Content-Language'], 'es')
        self.assertContains(response, self._in('es', 'This survey is no longer accepting responses.'))

    def test_not_yet_open_page(self):
        """
        GIVEN a published Hindi survey whose period starts tomorrow
        WHEN a respondent with an English browser opens it
        THEN the "opens on" page is in Hindi
        """
        survey = self._survey(['hi'], opens_at=timezone.now() + timedelta(days=1))

        response = self.client.get(f'/surveys/{survey.uuid}/', HTTP_ACCEPT_LANGUAGE='en', follow=True)

        self.assertEqual(response.headers['Content-Language'], 'hi')
        self.assertContains(response, self._in('hi', 'This survey is not open yet.'))

    def test_report_page_and_its_reasons(self):
        """
        GIVEN a Dutch survey
        WHEN a respondent with an English browser opens "Report this survey"
        THEN the form and its reasons are in Dutch
        """
        survey = self._survey(['nl'])

        response = self.client.get(f'/surveys/{survey.uuid}/report/', HTTP_ACCEPT_LANGUAGE='en')

        self.assertEqual(response.headers['Content-Language'], 'nl')
        self.assertContains(response, self._in('nl', 'Looks like a scam or impersonates a company'))

    def test_survey_language_does_not_leak_into_the_editor(self):
        """
        GIVEN a creator who has just taken a survey in Polish
        WHEN they open the editor
        THEN the editor renders in their own interface language, not Polish
        """
        survey = self._survey(['pl'])
        self.client.force_login(self.user)
        session = self.client.session
        session['survey_language'] = 'pl'
        session.save()
        self.client.get(f'/surveys/{survey.uuid}/thanks/', HTTP_ACCEPT_LANGUAGE='en')

        response = self.client.get('/editor/', HTTP_ACCEPT_LANGUAGE='en')

        self.assertEqual(response.headers['Content-Language'], 'en')
        self.assertNotIn(dj_settings.LANGUAGE_COOKIE_NAME, response.cookies)


class RespondentTextDirectionTest(TestCase):
    """Change respondent-rtl (#865): respondent pages carry the writing direction
    of the survey language; the map and the creator pages stay left-to-right."""

    def setUp(self):
        self.org = _make_org('DirOrg')
        self.user = User.objects.create_user('dir_owner', password='pw')
        Membership.objects.create(user=self.user, organization=self.org, role='owner')

    def _survey(self, languages, name=None, **kwargs):
        survey = SurveyHeader.objects.create(
            name=name or f'dir-{"-".join(languages)}', organization=self.org, created_by=self.user,
            status=kwargs.pop('status', 'published'), visibility='public',
            available_languages=languages, redirect_url='#', **kwargs)
        SurveySection.objects.create(survey_header=survey, name='s1', code='S1', is_head=True)
        return survey

    def _html_tag(self, response):
        self.assertEqual(response.status_code, 200)
        match = re.search(r'<html[^>]*>', response.content.decode())
        self.assertIsNotNone(match)
        return match.group(0)

    def test_section_page_of_an_arabic_survey_is_right_to_left(self):
        """
        GIVEN a survey whose only language is Arabic
        WHEN a respondent with an English browser opens its first section
        THEN the page is <html lang="ar" dir="rtl">
        """
        survey = self._survey(['ar'])

        response = self.client.get(f'/surveys/{survey.uuid}/', HTTP_ACCEPT_LANGUAGE='en', follow=True)

        self.assertEqual(self._html_tag(response), '<html lang="ar" dir="rtl">')

    def test_section_page_of_a_german_survey_stays_left_to_right(self):
        """
        GIVEN a survey whose only language is German
        WHEN a respondent opens its first section
        THEN the page is <html lang="de" dir="ltr">
        """
        survey = self._survey(['de'])

        response = self.client.get(f'/surveys/{survey.uuid}/', HTTP_ACCEPT_LANGUAGE='en', follow=True)

        self.assertEqual(self._html_tag(response), '<html lang="de" dir="ltr">')

    def test_pages_around_a_hebrew_survey_are_right_to_left(self):
        """
        GIVEN Hebrew surveys: one taken to the end, one behind a password, one closed
        WHEN a respondent with an English browser sees the thanks page, the password
             gate, the closed page and the report form
        THEN every one of them is dir="rtl"
        """
        taken = self._survey(['he'])
        locked = self._survey(['he'], name='dir-he-locked')
        locked.set_password('right')
        locked.save()
        closed = self._survey(['he'], name='dir-he-closed', status='closed')
        session = self.client.session
        session['survey_language'] = 'he'
        session.save()

        pages = {
            'thanks': self.client.get(f'/surveys/{taken.uuid}/thanks/', HTTP_ACCEPT_LANGUAGE='en'),
            'password': self.client.get(f'/surveys/{locked.uuid}/password/', HTTP_ACCEPT_LANGUAGE='en'),
            'closed': self.client.get(f'/surveys/{closed.uuid}/', HTTP_ACCEPT_LANGUAGE='en', follow=True),
            'report': self.client.get(f'/surveys/{taken.uuid}/report/', HTTP_ACCEPT_LANGUAGE='en'),
        }

        for page, response in pages.items():
            with self.subTest(page=page):
                self.assertIn('dir="rtl"', self._html_tag(response))

    def test_editor_stays_left_to_right_after_an_arabic_survey(self):
        """
        GIVEN a creator who has just finished a survey in Arabic in the same browser
        WHEN they open the editor
        THEN the editor page is dir="ltr"
        """
        survey = self._survey(['ar'])
        self.client.force_login(self.user)
        session = self.client.session
        session['survey_language'] = 'ar'
        session.save()
        self.client.get(f'/surveys/{survey.uuid}/thanks/', HTTP_ACCEPT_LANGUAGE='en')

        response = self.client.get('/editor/', HTTP_ACCEPT_LANGUAGE='en')

        self.assertIn('dir="ltr"', self._html_tag(response))

    def test_language_screen_writes_each_option_in_its_own_direction(self):
        """
        GIVEN a survey offering English, Arabic and Armenian
        WHEN a respondent with an English browser opens the language screen
        THEN the page is left-to-right, the Arabic option is lang="ar" dir="rtl",
             and Armenian shows its native name
        """
        survey = self._survey(['en', 'ar', 'hy'])

        response = self.client.get(f'/surveys/{survey.uuid}/language/', HTTP_ACCEPT_LANGUAGE='en')

        self.assertIn('dir="ltr"', self._html_tag(response))
        self.assertContains(response, 'value="ar" class="language-btn" lang="ar" dir="rtl"')
        self.assertContains(response, 'Հայերեն')

    def _section_page(self, languages, panel_side='left'):
        survey = self._survey(languages)
        survey.surveysection_set.update(panel_side=panel_side)
        response = self.client.get(f'/surveys/{survey.uuid}/', HTTP_ACCEPT_LANGUAGE='en', follow=True)
        self.assertEqual(response.status_code, 200)
        return response, re.search(r'<body[^>]*>', response.content.decode()).group(0)

    def test_panel_takes_the_mirrored_side_in_a_right_to_left_survey(self):
        """
        GIVEN map sections with the panel at the start of the line (the default) and at its end
        WHEN they render in Arabic and in German
        THEN Arabic puts the default panel on the right and the end-of-line panel on the
             left; German keeps the creator's sides
        """
        cases = [(['ar'], 'left', True), (['ar'], 'right', False),
                 (['de'], 'left', False), (['de'], 'right', True)]
        for languages, side, on_right in cases:
            with self.subTest(languages=languages, side=side):
                response, body = self._section_page(languages, side)
                self.assertEqual('panel-right' in body, on_right)
                self.assertContains(response, 'data-panel-side="%s"' % ('right' if on_right else 'left'))

    def test_a_language_picked_for_another_survey_does_not_leak_through_a_section_link(self):
        """
        GIVEN a respondent who picked German for another survey
        WHEN they open a section link of an Arabic-only survey and of an English/Hebrew survey
        THEN the Arabic one renders in Arabic, right-to-left, and the bilingual one asks
             for the language again, since German is not offered there
        """
        session = self.client.session
        session['survey_language'] = 'de'
        session.save()
        arabic = self._survey(['ar'])
        bilingual = self._survey(['en', 'he'], name='dir-en-he')

        response = self.client.get(f'/surveys/{arabic.uuid}/s1/', HTTP_ACCEPT_LANGUAGE='en')
        redirect = self.client.get(f'/surveys/{bilingual.uuid}/s1/', HTTP_ACCEPT_LANGUAGE='en')

        self.assertEqual(self._html_tag(response), '<html lang="ar" dir="rtl">')
        self.assertRedirects(redirect, f'/surveys/{bilingual.uuid}/language/', fetch_redirect_response=False)

    def test_arabic_script_font_is_linked_only_on_right_to_left_pages(self):
        """
        GIVEN an Arabic survey and a German survey
        WHEN their sections render
        THEN only the Arabic page links the Arabic-script and Hebrew fonts
        """
        arabic, _ = self._section_page(['ar'])
        german, _ = self._section_page(['de'])

        self.assertContains(arabic, 'family=Noto+Sans+Arabic')
        self.assertNotContains(german, 'family=Noto+Sans+Arabic')
