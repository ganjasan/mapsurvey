import gzip
import uuid as uuid_module
import os

from django.conf import settings
from django.db import models
from django.contrib.gis.db import models as geomodels
from django.contrib.gis.geos import Point
from datetime import datetime, timedelta
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.db.models import Q
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, BaseValidator
from django.utils.text import slugify
from django.contrib.auth.hashers import make_password, check_password as django_check_password
import random
import re as re_module
from survey.question_types import SPRAY_BRUSH_CHOICES, SPRAY_BRUSH_DEFAULT, AUDIENCE_CHOICES, AUDIENCE_EVERYONE


ORG_ROLE_CHOICES = (
    ("owner", _("Owner")),
    ("admin", _("Admin")),
    ("editor", _("Editor")),
    ("viewer", _("Viewer")),
)

SURVEY_ROLE_CHOICES = (
    ("owner", _("Owner")),
    ("editor", _("Editor")),
    ("viewer", _("Viewer")),
)


class ChoicesValidator(BaseValidator):
    """Validate that Question.choices JSONField has correct structure."""
    message = "Invalid choices structure."
    code = "invalid_choices"

    def __init__(self, limit_value=None):
        super().__init__(limit_value=limit_value or True)

    def __call__(self, value):
        if not isinstance(value, list):
            raise ValidationError("choices must be a list")
        for item in value:
            if not isinstance(item, dict):
                raise ValidationError("Each choice must be a dict")
            if "code" not in item:
                raise ValidationError("Each choice must have 'code'")
            if "name" not in item:
                raise ValidationError("Each choice must have 'name'")

    def compare(self, a, b):
        return False

#VALIDATORS
# Unicode on purpose: creators name surveys in their own language (Cyrillic,
# CJK, accents — production already holds names with spaces and diacritics).
# The check is "contains at least one word character" — Python 3 \w is
# Unicode-aware. Kept inside the validate_url_name wrapper so the field
# definition (and therefore migrations) stay untouched.
url_name_validator = RegexValidator(
    regex = r'\w',
    message=_('The name must contain at least one letter or digit'),
    code='invalid',
)

def validate_url_name(value):
    return url_name_validator(value)


STATUS_CHOICES = (
    ("draft", _("Draft")),
    ("testing", _("Testing")),
    ("published", _("Published")),
    ("closed", _("Closed")),
    ("archived", _("Archived")),
)

def default_basemaps():
    return ['streets', 'satellite', 'topo']


# The five system presets of the map style library (change map-styles-library, #542).
# A survey's basemap fields hold one of these keys or `style:<uuid>` of a workspace
# style; the labels here name the preset rows the migration seeds. Validation and
# resolution live in survey/basemaps.py, never in a `choices=` on a field.
BASEMAP_CHOICES = [
    ('streets', _('Streets')),
    ('satellite', _('Satellite')),
    ('topo', _('Topo')),
    ('paper', _('Paper A')),
    ('paper_b', _('Paper B')),
]
PRESET_BASEMAP_KEYS = tuple(key for key, _label in BASEMAP_CHOICES)
STYLE_KEY_PREFIX = 'style:'

# `published`/`closed` -> `draft` is permitted only while the survey has never
# collected anything; the condition lives in can_transition_to. It is an undo for
# publishing by accident, not a way to edit a survey that has responses — that is
# what draft copies and versioning are for.
VALID_TRANSITIONS = {
    "draft": ["testing", "published"],
    "testing": ["draft", "published"],
    "published": ["closed", "draft"],
    "closed": ["published", "archived", "draft"],
    "archived": [],
}

VISIBILITY_CHOICES = (
    ("private", _("Private")),
    ("demo", _("Demo")),
    ("public", _("Public")),
)

INPUT_TYPE_CHOICES = (
    ("text", _("Text")),
    ("number", _("Number")),
    ("choice", _("Choices")),
    ("multichoice", _("Multiple Choices")),
    ("range", _("Range")),
    ("rating", _("Rating")),
    ("ranking", _("Ranking")),
    ("datetime", _("Date/Time")),
    ("point", _("Geo Point")),
    ("line", _("Geo Line")),
    ("polygon", _("Geo Polygon")),
    ("spraycan", _("Spray area")),
    ("image", _("Image")),
    ("text_line", _("Single Line Text")),
    ("html", _("HTML")),
    ("photo", _("Photo Upload")),
    ("audio", _("Audio Upload")),
    ("document", _("Document Upload")),
    ("thumbs", _("Thumbs up / down")),
    ("layer_objects", _("Objects on the map")),
    ("budget", _("Budget")),
)

# `layer_objects` only: how the question presents its layer in the panel
# (spec layer-objects-question, change layers-by-question). `list` is the
# browsable object list; `legend` is one line — swatch, name, count, toggle.
PANEL_MODE_CHOICES = (
    ("list", _("List the objects")),
    ("legend", _("Legend line only")),
)

OBJECTS_SEARCH_CHOICES = (
    ("auto", _("Automatic — shown for more than 5 objects or when categories exist")),
    ("on", _("Always")),
    ("off", _("Never")),
)

# Question types whose answer is a respondent-uploaded file. NOT the `image`
# type — that is a display block showing the creator's picture; these collect.
FILE_INPUT_TYPES = ("photo", "audio", "document")

DISPLAY_STYLE_CHOICES = (
    ("default", _("Survey default")),
    ("scale_strip", _("Compact scale")),
    ("list_pips", _("Labeled list")),
    ("stars", _("Stars")),
    ("dropdown", _("Dropdown with search")),
    ("icon_grid", _("Icon grid")),
)

# What a star rating looks like when its creator set neither icon nor colour.
# Resolved at render time rather than written into the database, so no existing
# rating question changes until someone opts into the style.
DEFAULT_STAR_ICON = "fas fa-star"
DEFAULT_STAR_COLOR = "#f5b301"

# A star rating that was never given choices still has to render something,
# and "five stars" is what everyone means by a star rating. The steps are
# numbered rather than named: a label per star is meaningless for this style,
# and the number is what an export should show.
DEFAULT_STAR_COUNT = 5

VALIDATION_STATUS_CHOICES = (
    ('', 'No status'),
    ('approved', 'Approved'),
    ('not_approved', 'Not approved'),
    ('on_hold', 'On hold'),
)


class SurveySessionQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)


class SurveySession(models.Model):
    survey = models.ForeignKey("SurveyHeader", on_delete=models.PROTECT)
    start_datetime = models.DateTimeField(default=datetime.now)
    end_datetime = models.DateTimeField(null=True, blank=True)
    # When the respondent was last seen: every section submit and the
    # page-leave beacon write it. With `end_datetime` (set when the thanks
    # page is reached) the row itself says how long the session took and
    # whether it finished — no join to SurveyEvent, and both survive a ZIP
    # round trip (owner decision 2026-09-06).
    last_activity_at = models.DateTimeField(null=True, blank=True)
    language = models.CharField(max_length=10, null=True, blank=True, help_text=_('Selected language code (ISO 639-1)'))
    validation_status = models.CharField(
        max_length=15, blank=True, default='',
        choices=VALIDATION_STATUS_CHOICES, db_index=True,
    )
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    tags = models.JSONField(default=list, blank=True)
    notes = models.TextField(default='', blank=True)
    # Who opened the session, derived from the signed-in user's relation to the
    # survey and nothing else: the author checking their own survey must not
    # count as its first response. Existing rows default to `external`; the
    # history before this column is not rewritten.
    OPENED_BY_EXTERNAL = 'external'
    OPENED_BY_OWNER = 'owner'
    OPENED_BY_COLLABORATOR = 'collaborator'
    OPENED_BY_PREVIEW = 'preview'
    OPENED_BY_KINDS = (
        (OPENED_BY_EXTERNAL, 'external'), (OPENED_BY_OWNER, 'owner'),
        (OPENED_BY_COLLABORATOR, 'collaborator'), (OPENED_BY_PREVIEW, 'preview'),
    )
    opened_by_kind = models.CharField(max_length=12, choices=OPENED_BY_KINDS, default=OPENED_BY_EXTERNAL)
    # Where the answers came from (change operator-entry). `opened_by_kind` says
    # who opened the session and is derived; `source` is set by the surface that
    # creates the session: the respondent link writes `online`, the operator entry
    # form one of the others together with `entered_by`. Only `online` sessions
    # are respondents for funnels, Perf, first-response and shared maps.
    SOURCE_ONLINE = 'online'
    SOURCE_PAPER = 'paper'
    SOURCE_ASSISTED = 'assisted'
    SOURCE_FIELD = 'field'
    SOURCE_OTHER = 'other'
    SOURCE_CHOICES = (
        (SOURCE_ONLINE, _('Online')), (SOURCE_PAPER, _('Paper form')),
        (SOURCE_ASSISTED, _('Assisted interview')), (SOURCE_FIELD, _('Field observation')),
        (SOURCE_OTHER, _('Other')),
    )
    OPERATOR_SOURCES = (SOURCE_PAPER, SOURCE_ASSISTED, SOURCE_FIELD, SOURCE_OTHER)
    source = models.CharField(max_length=12, choices=SOURCE_CHOICES, default=SOURCE_ONLINE, db_index=True)
    entered_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='entered_sessions')
    # The photographed sheet this session was reviewed from (change paper-photo-entry,
    # #495); the drawer and exports say "sheet N of batch M". SET_NULL: the sheet row
    # outlives its images, the session outlives the sheet.
    paper_sheet = models.OneToOneField('PaperSheet', null=True, blank=True, on_delete=models.SET_NULL,
                                       related_name='session')
    # Required questions unanswered (change responses-required-unanswered, #691):
    # the codes of the required questions this session saw and left without an
    # answer, in survey order, and whether that list is empty. Written ONLY by
    # `survey/required_state.py` after every answer write; "completed" everywhere
    # is `nonempty AND required_complete` (`analytics.completed_session_filter`).
    required_missing = models.JSONField(default=list, blank=True)
    required_complete = models.BooleanField(default=True, db_index=True)

    objects = SurveySessionQuerySet.as_manager()

    class Meta:
        app_label = 'survey'

    @property
    def is_operator_entry(self):
        return self.source != self.SOURCE_ONLINE

    def touch(self):
        """The respondent did something: a section submit, a page leave."""
        self.last_activity_at = timezone.now()
        SurveySession.objects.filter(pk=self.pk).update(last_activity_at=self.last_activity_at)

    def mark_completed(self):
        """The respondent reached the thanks page. Idempotent: a reload keeps
        the first completion time."""
        now = timezone.now()
        if self.end_datetime is None:
            self.end_datetime = now
        self.last_activity_at = now
        SurveySession.objects.filter(pk=self.pk).update(
            end_datetime=self.end_datetime, last_activity_at=now)

    def answers(self):
        if not hasattr(self, "__acache"):
            self.__acache = Answer.objects.filter(Q(survey_session=self) & Q(parent_answer_id__isnull=True))
        return self.__acache

EVENT_TYPE_CHOICES = (
    ('session_start',   'Session Start'),
    ('section_view',    'Section View'),
    ('section_submit',  'Section Submit'),
    ('survey_complete', 'Survey Complete'),
    ('page_load',       'Page Load'),
    ('page_leave',      'Page Leave'),
)


class SurveyEvent(models.Model):
    """Append-only event log for respondent behavior tracking."""
    session = models.ForeignKey(
        'SurveySession', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='events',
    )
    event_type = models.CharField(max_length=30, choices=EVENT_TYPE_CHOICES, db_index=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = 'survey'
        indexes = [
            models.Index(fields=['session', 'event_type']),
            models.Index(fields=['session', 'created_at']),
        ]

    def __str__(self):
        return f'{self.event_type} @ {self.created_at} (session {self.session_id})'


class TrackedLink(models.Model):
    """Saved tracking links with UTM parameters for a survey."""
    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='tracked_links')
    utm_source = models.CharField(max_length=100)
    utm_medium = models.CharField(max_length=100, blank=True)
    utm_campaign = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        ordering = ['-created_at']

    def __str__(self):
        parts = [self.utm_source]
        if self.utm_medium:
            parts.append(self.utm_medium)
        if self.utm_campaign:
            parts.append(self.utm_campaign)
        return ' / '.join(parts)

    def build_url(self, base=None):
        """The survey URL with this link's UTM parameters, absolute on `base`
        (scheme + host) or a path without one. Callers pass the public base --
        `public_base_url(request)` in the editor, `SITE_URL` in the API -- never
        `request.scheme`, which is http behind the proxy (change api-v2-distribution)."""
        from urllib.parse import urlencode
        params = {'utm_source': self.utm_source}
        if self.utm_medium:
            params['utm_medium'] = self.utm_medium
        if self.utm_campaign:
            params['utm_campaign'] = self.utm_campaign
        path = f'/surveys/{self.survey.uuid}/?{urlencode(params)}'
        return base.rstrip('/') + path if base else path


# `org/(?P<slug>[-.\w]+)/...` in urls.py. A slug outside this set reverses to
# nothing, and `{% url 'org_settings' active_org.slug %}` sits in the account
# dropdown of every base template -- so one unroutable row is a 500 on every
# page its owner opens, including the settings page that would fix it.
ORG_SLUG_RE = re_module.compile(r'^[-.\w]+\Z')


def unique_org_slug(base, exclude_pk=None, model=None):
    """A routable, unused slug derived from `base`.

    Shared by `Organization.save()` and the repair migration so both agree on
    what a slug looks like; the migration passes its historical model in.
    """
    model = model or Organization
    base_slug = slugify(base)[:100] or 'org'
    slug = base_slug
    counter = 2
    while model.objects.filter(slug=slug).exclude(pk=exclude_pk).exists():
        suffix = f'-{counter}'
        slug = base_slug[:100 - len(suffix)] + suffix
        counter += 1
    return slug


def org_logo_key(instance, filename):
    """org_logos/<uuid4>.<ext> on the public tier (change workspace-branding): shown on the
    workspace's public sites, so public, under a random key."""
    ext = (os.path.splitext(filename)[1] or '')[:8].lower()
    return f'org_logos/{uuid_module.uuid4().hex}{ext}'


class Organization(models.Model):
    name = models.CharField(max_length=250)
    slug = models.SlugField(max_length=100, unique=True)
    # Branding (change workspace-branding, #619): what the workspace's public sites carry — a
    # logo, an accent colour (#rrggbb; empty = the default blue) and the name shown to the public
    # (empty = `name`). One brand per workspace; the respondent panel and the flyer read it later.
    logo = models.ImageField(upload_to=org_logo_key, null=True, blank=True)
    accent_color = models.CharField(max_length=7, blank=True, default='', db_default='')
    brand_name = models.CharField(max_length=120, blank=True, default='', db_default='')

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return self.name

    @property
    def display_name(self):
        return self.brand_name or self.name

    def save(self, *args, **kwargs):
        # Generate when empty, normalise when unroutable. `SlugField` does carry
        # `validate_slug`, but Django runs field validators only from
        # `full_clean()`, which the hand-rolled org views never called -- the
        # validation read as present in the model and was inert at runtime.
        # `OrganizationSettingsForm` gives a human the readable error; this is
        # the backstop for admin, shell, commands and imports.
        if not self.slug or not ORG_SLUG_RE.match(self.slug):
            self.slug = unique_org_slug(self.slug or self.name, exclude_pk=self.pk)
        super().save(*args, **kwargs)


class Membership(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='memberships')
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE, related_name='memberships')
    role = models.CharField(max_length=10, choices=ORG_ROLE_CHOICES, default='viewer')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        unique_together = ('user', 'organization')

    def __str__(self):
        return f"{self.user.username} - {self.organization.name} ({self.role})"


class Invitation(models.Model):
    email = models.EmailField()
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE, related_name='invitations')
    role = models.CharField(max_length=10, choices=ORG_ROLE_CHOICES, default='viewer')
    token = models.UUIDField(default=uuid_module.uuid4, unique=True, editable=False)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_invitations')
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'

    @property
    def is_expired(self):
        return (timezone.now() - self.created_at).days > 7

    @property
    def is_acceptable(self):
        return not self.accepted_at and not self.is_expired

    def __str__(self):
        return f"{self.email} → {self.organization.name} ({self.role})"

class PrintedForm(models.Model):
    """A printed paper form of a survey (change printable-form, #489).

    The identity a page carries in its form code (`survey/print/form_code.py`):
    which survey version, language and paper the sheet came from and, per page
    with a map, where the frame sits on the page and which geography it shows —
    what item 4 of epic #350 needs to turn a photographed mark into
    coordinates. One row per distinct (survey, version, language, paper,
    structure_hash): a reprint of an unchanged survey reuses the row and its
    code; a wording edit changes the hash and makes a new one, because it moves
    frames by millimetres and a deterministic re-render is not an identity.
    """
    PAPER_A4 = 'a4'
    PAPER_LETTER = 'letter'
    PAPER_CHOICES = ((PAPER_A4, 'A4'), (PAPER_LETTER, 'US Letter'))

    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='printed_forms',
                               help_text=_('The canonical survey; the version is in version_number.'))
    version_number = models.PositiveIntegerField()
    language = models.CharField(max_length=10)
    paper = models.CharField(max_length=8, choices=PAPER_CHOICES, default=PAPER_A4)
    # sha256 over the rendered items (codes, types, option codes, wording, language).
    structure_hash = models.CharField(max_length=64)
    pages = models.PositiveIntegerField(default=0)
    # {"<page>": {"items": ["section:<code>", "group:<code>", "question:<code>", ...],
    #             "map": {"x_mm", "y_mm", "w_mm", "h_mm", "bbox": [w, s, e, n],
    #                     "zoom", "basemap" | null, "section_code"}}}
    # `items` (change paper-photo-entry, #495) is what starts on that page, in drawing
    # order — a photographed page is then read against exactly those questions. Rows
    # printed before that change have no `items`; readers fall back to the whole form.
    layout = models.JSONField(default=dict, blank=True)
    tracked_link = models.ForeignKey('TrackedLink', null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name='printed_forms')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='printed_forms')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        constraints = [
            models.UniqueConstraint(
                fields=['survey', 'version_number', 'language', 'paper', 'structure_hash'],
                name='printedform_one_per_structure'),
        ]

    @property
    def code(self):
        from survey.print.form_code import encode
        return encode(self.pk)

    def __str__(self):
        return f'form {self.code} of {self.survey_id} v{self.version_number} {self.language} {self.paper}'


class PrintRun(models.Model):
    """One print of numbered copies (change paper-photo-entry, #495): copies
    `first_copy`…`last_copy` of `form`. The numbering belongs to the CANONICAL
    survey and only ever grows — every run continues where the last one stopped,
    whatever form, version, language or paper it prints — so a copy number names
    exactly one paper questionnaire for the life of the survey, and a stack of
    photos in any order sorts itself by it."""
    MAX_COPIES = 200

    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='print_runs',
                               help_text=_('The canonical survey: the copy numbering is per survey.'))
    form = models.ForeignKey(PrintedForm, on_delete=models.CASCADE, related_name='print_runs')
    first_copy = models.PositiveIntegerField()
    last_copy = models.PositiveIntegerField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='print_runs')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        ordering = ['-first_copy']

    def __str__(self):
        return f'copies {self.first_copy}-{self.last_copy} of form {self.form_id}'

    @property
    def count(self):
        return self.last_copy - self.first_copy + 1


class SurveyHeader(models.Model):
    uuid = models.UUIDField(default=uuid_module.uuid4, unique=True, editable=False)
    organization = models.ForeignKey("Organization", on_delete=models.CASCADE)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_surveys')
    name = models.CharField(max_length=45, validators=[validate_url_name])
    redirect_url = models.CharField(max_length=250, default="#", help_text=_('"#" shows the built-in thank-you page; otherwise a full http(s) address respondents are sent to after the last page. Read it through survey.redirects, never raw.'))
    available_languages = models.JSONField(default=list, blank=True, help_text=_('List of ISO 639-1 language codes, e.g. ["en", "ru", "de"]'))
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default="private", help_text=_('Controls whether survey appears on the landing page'))
    is_archived = models.BooleanField(default=False, help_text=_('Marks completed surveys whose results can be shown'))
    thanks_html = models.JSONField(default=dict, blank=True, help_text=_('Custom HTML for thanks page. Dict keyed by language: {"en": "<h1>Thanks!</h1>", "ru": "<h1>Спасибо!</h1>"} or a plain string.'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    password_hash = models.CharField(max_length=128, null=True, blank=True)
    test_token = models.UUIDField(default=uuid_module.uuid4, unique=True)
    cover_image = models.ImageField(upload_to='covers/', null=True, blank=True)
    validation_settings = models.JSONField(default=dict, blank=True, help_text=_('Unused since change responses-required-unanswered; kept so no deploy drops a column.'))
    basemaps = models.JSONField(default=default_basemaps, blank=True, help_text=_('Enabled basemaps for respondent map: preset keys ("streets", "satellite", "topo", "paper", "paper_b") or "style:<uuid>" of a workspace map style.'))
    default_basemap = models.CharField(max_length=50, null=True, blank=True, help_text=_('Default basemap shown to respondents. If null, first from basemaps list.'))
    # {style uuid: version number} for the workspace styles this survey shows, written when it
    # is published so a new version of a style never changes a live survey (ADR 0001); a
    # draft copy carries none and shows the latest version. Resolved by survey/basemaps.py.
    basemap_pins = models.JSONField(default=dict, blank=True)
    start_map_postion = geomodels.PointField(null=True, blank=True, help_text=_('Default map position for the survey. Sections inherit this if not overridden.'))
    start_map_zoom = models.IntegerField(null=True, blank=True, help_text=_('Default map zoom for the survey. Sections inherit this if not overridden.'))
    use_geolocation = models.BooleanField(default=False, help_text=_('Auto-center map on respondent location when entering the survey.'))
    show_branding = models.BooleanField(default=True, help_text=_('Show a "Made with Mapsurvey" link on the public survey and thanks pages (a free-tier acquisition loop). Turn off for a clean, unbranded look.'))
    embed_allowed_hosts = models.JSONField(default=list, blank=True, help_text=_('Hosts allowed to embed this survey in an iframe, e.g. ["city.example.org", "*.consult.example"]. Empty = any site. Read on the canonical survey only.'))
    style_settings = models.JSONField(default=dict, blank=True, help_text=_('Survey-wide style defaults: {rating_display_style}'))
    # Survey period (change survey-schedule, #497). Read on the CANONICAL survey only and
    # only through survey/schedule.py -- never compare these raw.
    opens_at = models.DateTimeField(null=True, blank=True, help_text=_('Before this instant (UTC) respondents see the "opens on" page; the survey still has to be published by hand. Canonical survey only.'))
    closes_at = models.DateTimeField(null=True, blank=True, db_index=True, help_text=_('Respondents see the closed page from this instant (UTC); the periodic task then closes the survey for real. Canonical survey only.'))
    schedule_timezone = models.CharField(max_length=64, blank=True, default='', help_text=_('IANA zone the period was entered in, for display. Empty = UTC.'))
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True, help_text=_('Set when the survey is moved to trash; purged permanently after the retention window.'))

    # Versioning fields
    canonical_survey = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='versions',
        help_text=_('For archived versions, points to the canonical survey')
    )
    version_number = models.PositiveIntegerField(default=1)
    is_canonical = models.BooleanField(default=True, db_index=True)
    published_version = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='draft_copies',
        help_text=_('For draft copies, points to the canonical survey being edited')
    )

    class Meta:
        app_label = 'survey'
        indexes = [
            models.Index(fields=['canonical_survey', '-version_number']),
        ]

    def __str__(self):
        return self.name

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        if not self.password_hash:
            return False
        return django_check_password(raw_password, self.password_hash)

    def has_password(self):
        return bool(self.password_hash)

    def clear_password(self):
        self.password_hash = None

    def regenerate_test_token(self):
        self.test_token = uuid_module.uuid4()

    def get_test_url(self, base):
        """The testing-status link with its token, absolute on `base`."""
        from django.urls import reverse
        return base.rstrip('/') + reverse('survey', args=[str(self.uuid)]) + f'?token={self.test_token}'

    def get_accent_color(self):
        """The survey's custom accent color, or None.

        Validated at render time as well as at save/import: style_settings can
        arrive from a ZIP, and this value is interpolated into a <style> block.
        Anything but a plain #RRGGBB never leaves this method.
        """
        value = (self.style_settings or {}).get('accent_color') or ''
        return value if re_module.fullmatch(r'#[0-9a-fA-F]{6}', value) else None

    def get_default_rating_display_style(self):
        value = (self.style_settings or {}).get('rating_display_style')
        return value if value in ('scale_strip', 'list_pips', 'stars') else 'scale_strip'

    def can_accept_responses(self):
        return self.status in ("testing", "published")

    def can_transition_to(self, new_status):
        valid = VALID_TRANSITIONS.get(self.status, [])
        if new_status not in valid:
            if not valid:
                return False, f"Cannot transition from {self.status}"
            return False, f"Cannot transition from {self.status} to {new_status}"

        if new_status == "testing":
            if not self._has_survey_structure():
                return False, "Survey must have at least one section with questions"
            if not self._has_head_section():
                return False, "Survey must have a head section"

        if new_status == "published" and self.status == "draft":
            if not self._has_survey_structure():
                return False, "Survey must have at least one section with questions"
            if not self._has_head_section():
                return False, "Survey must have a head section"

        if new_status == "draft" and self.status in ("published", "closed"):
            if not self.has_never_collected():
                return False, (
                    "This survey has already collected responses. "
                    "Create a draft copy to edit it instead — that keeps the "
                    "responses collected so far as an archived version."
                )

        return True, ""

    def _has_survey_structure(self):
        sections = SurveySection.objects.filter(survey_header=self)
        if not sections.exists():
            return False
        return Question.objects.filter(survey_section__in=sections).exists()

    def _has_head_section(self):
        return SurveySection.objects.filter(survey_header=self, is_head=True).exists()

    def start_section(self):
        if not hasattr(self, "__sscache"):
            try:
                self.__sscache = SurveySection.objects.get(Q(survey_header=self) & Q(is_head=True))
            except Exception as e:
                self.__sscache = None
        return self.__sscache

    def questions(self):
        if not hasattr(self, "__qcache"):
            self.__qcache = Question.objects.filter(survey_section__in=SurveySection.objects.filter(survey_header=self))
        return self.__qcache

    def geo_questions(self):
        if not hasattr(self, "__gqcache"):
            from survey.question_types import GEO_TYPES
            self.__gqcache = Question.objects.filter(Q(survey_section__in=SurveySection.objects.filter(survey_header=self)) & Q(input_type__in=GEO_TYPES))
        return self.__gqcache

    def sessions(self):
        if not hasattr(self, "__scache"):
            self.__scache = SurveySession.objects.filter(survey=self)
        return self.__scache

    def answers(self):
        if not hasattr(self, "__acache"):
            self.__acache = Answer.objects.filter(Q(question__in=Question.objects.filter(survey_section__in=SurveySection.objects.filter(survey_header=self))))
        return self.__acache

    def is_multilingual(self):
        # Only >1 language warrants asking the respondent to choose one.
        return bool(self.available_languages and len(self.available_languages) > 1)

    # Trash (soft-delete) helpers
    TRASH_RETENTION_DAYS = 30

    @property
    def is_trashed(self):
        return self.deleted_at is not None

    @property
    def purge_after(self):
        if self.deleted_at is None:
            return None
        return self.deleted_at + timedelta(days=self.TRASH_RETENTION_DAYS)

    # Versioning methods
    def has_never_collected(self):
        """True when nothing has ever been recorded against this survey.

        Both halves are needed. Publishing a new version moves the previous
        sessions onto an archived header, so a canonical survey can show zero
        sessions of its own while the survey has collected plenty — checking
        only the session count would read that as untouched.
        """
        if SurveySession.objects.filter(survey=self).exists():
            return False
        return not SurveyHeader.objects.filter(
            canonical_survey=self, is_canonical=False,
        ).exists()

    @property
    def schedule_next_event(self):
        """What the publishing widget shows under the status chip (survey/schedule.py)."""
        from .schedule import next_event
        return next_event(self)

    def has_draft_copy(self):
        return self.draft_copies.exists()

    def get_draft_copy(self):
        return self.draft_copies.first()

    @property
    def report(self):
        """The survey's report (change reports-object): the oldest report whose home survey this
        is — for a survey that had a public results page, that page — or None. Reads the
        `reports` prefetch when a list view made one."""
        cached = getattr(self, '_prefetched_objects_cache', {}).get('reports')
        if cached is not None:
            return min(cached, key=lambda r: r.id) if cached else None
        return self.reports.order_by('id').first()

    @property
    def is_draft_copy(self):
        return self.published_version_id is not None

    def get_version_history(self):
        return SurveyHeader.objects.filter(
            canonical_survey=self, is_canonical=False
        ).order_by('-version_number')


class SurveyCollaborator(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='survey_collaborations')
    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='collaborators')
    role = models.CharField(max_length=10, choices=SURVEY_ROLE_CHOICES, default='viewer')

    class Meta:
        app_label = 'survey'
        unique_together = ('user', 'survey')

    def __str__(self):
        return f"{self.user.username} - {self.survey.name} ({self.role})"


LAYER_SOURCE_CHOICES = [
    ('upload', 'upload'),      # drawn / imported by the creator
    ('question', 'question'),  # materialised from respondents' geo answers
]

LAYER_OBJECT_STATUS_CHOICES = [
    ('visible', 'visible'),
    ('pending', 'pending'),    # approve_first layers: waits for the creator
    ('hidden', 'hidden'),      # hidden from respondents, kept for the creator
]


class SurveyMapLayer(models.Model):
    """A creator's reference overlay (zones, boundaries, a plan, the objects of a
    consultation) rendered read-only under the respondent map.

    Since `overlay-features` a layer is a container of LayerObject rows and
    `geojson` is a CACHE derived from them (`survey.layers.rebuild_layer`), never
    an independently edited source. It still lives in the row, not in media
    storage: the S3 bucket is public-read, and a layer must obey the survey's
    access rules, so it is served only through the gated layer endpoint.

    Layers hang off the CANONICAL survey; draft copies and archived versions
    borrow them through `survey.layers.layers_for()` and never get copies."""
    # A survey's layer, or (change data-upload, #668) a workspace dataset made in Data with no
    # survey: then `organization` alone says whose it is. Every reader of a survey's layers
    # filters by survey, so a workspace layer reaches a survey only through a link (#670).
    survey = models.ForeignKey("SurveyHeader", on_delete=models.CASCADE, related_name='map_layers',
                               null=True, blank=True)
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE, related_name='map_layers',
                                     null=True, blank=True)
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#2c7be5', help_text=_('Fallback style; simplestyle properties inside the file win.'))
    label_field = models.CharField(max_length=100, blank=True, default='', help_text=_('Feature property rendered as a permanent map label. Empty = no labels. Also the default title mapping for imports.'))
    key_field = models.CharField(max_length=100, blank=True, default='', help_text=_('Feature property used as the object key on import. Answers about objects are stored against the key.'))
    show_popups = models.BooleanField(default=False, help_text=_('Tap a feature shows a read-only popup of its title/description (layers not bound to an Objects-on-the-map question).'))
    # Shared map (spec shared-map-layer): a `question` layer's objects are not
    # drawn by the creator but MATERIALISED from respondents' answers to the geo
    # question named by `source_question_code` (a code, not a FK — layers belong
    # to the canonical survey while question rows are copied per version and
    # keep their code). Objects then carry `source_session`/`source_answer`, the
    # object editor is read-only, and the three flags decide what OTHER
    # respondents get to see: counts, comments, and whether a mark waits for
    # the creator's approval first.
    source = models.CharField(max_length=8, choices=LAYER_SOURCE_CHOICES, default='upload')
    source_question_code = models.CharField(max_length=50, blank=True, default='', help_text=_('`question` layers only: code of the point/line/polygon question whose answers become the objects.'))
    show_tallies = models.BooleanField(default=True, help_text=_('`question` layers only: respondents see 👍/👎 counts on other people\'s marks.'))
    show_comments = models.BooleanField(default=False, help_text=_('`question` layers only: respondents see other people\'s comments on a mark.'))
    approve_first = models.BooleanField(default=False, help_text=_('`question` layers only: new marks wait as `pending` until the creator approves them.'))
    # Layer style (spec layer-style): base look beyond `color` plus at most one
    # rule by object attribute. Always read through `layers.normalize_style`
    # — an empty dict is today's look; the raw value is never trusted.
    style = models.JSONField(default=dict, blank=True, help_text=_('Base style (opacity, weight, fill_opacity, radius, icon) and an optional rule `by` one object property; normalised on every write.'))
    # The derived FeatureCollection lives gzip-compressed (change layer-memory-diet,
    # stage 3): 8.6 MB of text is 2.4 MB of bytes, in the row, in the worker and on
    # the wire — the gated endpoint hands the bytes to the browser as they are.
    # `geojson` stays the text API every reader and writer uses.
    geojson_gz = models.BinaryField(null=True, blank=True, editable=False, help_text=_('Derived FeatureCollection, gzip-compressed, rebuilt from the layer objects on every write. Read and write it through `geojson`.'))
    property_names = models.JSONField(default=list, blank=True, help_text=_('Sorted union of the objects\' property names (reserved `_*` names excluded), stored on every rebuild so the editor never parses the GeoJSON to list them.'))
    geojson_legacy = models.TextField(blank=True, default='', help_text=_('The pre-objects FeatureCollection kept for one release after the split migration; empty for layers created since.'))
    feature_count = models.PositiveIntegerField(default=0)
    size_bytes = models.PositiveIntegerField(default=0)
    position = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        ordering = ['position', 'id']

    def __str__(self):
        owner = self.survey.name if self.survey_id else 'Data'
        return f"{owner} / {self.name}"

    def save(self, *args, **kwargs):
        # A survey's layer belongs to the survey's workspace (change data-upload): set here so
        # no creation path (editor, API, MCP, ZIP import, cloning) has to remember it.
        if self.organization_id is None and self.survey_id is not None:
            self.organization_id = (SurveyHeader.objects.filter(pk=self.survey_id)
                                    .values_list('organization_id', flat=True).first())
            update_fields = kwargs.get('update_fields')
            if update_fields is not None:
                kwargs['update_fields'] = list(update_fields) + ['organization']
        super().save(*args, **kwargs)

    @property
    def geojson(self):
        """The derived FeatureCollection as text; '' before the first rebuild."""
        data = self.geojson_gz
        if not data:
            return ''
        return gzip.decompress(data).decode('utf-8')

    @geojson.setter
    def geojson(self, text):
        self.geojson_gz = gzip.compress(text.encode('utf-8'), compresslevel=6) if text else None

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.source == 'question':
            from survey.layers import source_question_for
            if not self.source_question_code or source_question_for(self) is None:
                raise ValidationError({'source_question_code': _(
                    'Pick a point, line or polygon question of this survey.')})


def layer_asset_key(instance, filename):
    """layer_assets/<uuid4>.<ext> on the public tier. Random, non-guessable keys
    are the whole access story for creator artwork (see `media-storage`): a
    draft survey's rendering is reachable by anyone holding the URL, exactly like
    Question.image today. The original filename is kept on the row as `title`."""
    ext = (os.path.splitext(filename)[1] or '')[:8].lower()
    return f'layer_assets/{uuid_module.uuid4().hex}{ext}'


class LayerObject(models.Model):
    """One thing on a reference layer a respondent can find, read about and
    answer about: a construction site, a tram stop, a route variant.

    `key` is the stable identity answers and exports hang on — unique per layer,
    from the imported file's key field when it had one, else generated. `properties`
    keeps whatever the imported feature carried (simplestyle included) so nothing
    from a GIS file is thrown away; the derived layer GeoJSON re-emits them."""
    layer = models.ForeignKey(SurveyMapLayer, on_delete=models.CASCADE, related_name='items')
    key = models.CharField(max_length=100)
    title = models.CharField(max_length=255, blank=True, default='')
    category = models.CharField(max_length=100, blank=True, default='')
    description = models.TextField(blank=True, default='', help_text=_('Creator rich text — passes html_sanitize on every write.'))
    link = models.URLField(max_length=500, blank=True, default='')
    geometry = geomodels.GeometryField(srid=4326)
    position = models.PositiveIntegerField(default=0)
    properties = models.JSONField(default=dict, blank=True)
    # Shared map (spec shared-map-moderation). `status` gates what RESPONDENTS
    # see; the creator's Responses, aggregates and export read every status.
    # `source_session`/`source_answer` are set only on objects materialised
    # from answers (`layer.source == 'question'`). The session FK cascades — a
    # hard-deleted session takes its marks and, through Answer.layer_object,
    # the reactions on them; soft-deleted / on_hold / not_approved sessions are
    # filtered at read time by the clean-session rule instead. The answer FK is
    # SET_NULL because the section POST re-inserts answers on every submit and
    # the object must outlive that (its key is session+index, not answer id).
    status = models.CharField(max_length=8, choices=LAYER_OBJECT_STATUS_CHOICES, default='visible')
    source_session = models.ForeignKey("SurveySession", null=True, blank=True, on_delete=models.CASCADE, related_name='layer_objects')
    source_answer = models.ForeignKey("Answer", null=True, blank=True, on_delete=models.SET_NULL, related_name='+')
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        ordering = ['position', 'id']
        constraints = [
            models.UniqueConstraint(fields=['layer', 'key'], name='layerobject_unique_key_per_layer'),
        ]
        indexes = [
            models.Index(fields=['layer', 'category']),
            models.Index(fields=['layer', 'status']),
        ]

    def __str__(self):
        return f"{self.layer.name} / {self.key}"

    @property
    def cover(self):
        """First image asset by position, or None."""
        for asset in self.assets.all():
            if asset.kind == 'image':
                return asset
        return None


LAYER_ASSET_KINDS = (
    ('image', _('Image')),
    ('audio', _('Audio')),
    ('document', _('Document')),
    ('video', _('Video')),
    ('embed', _('Embedded video')),
)


class LayerObjectAsset(models.Model):
    """A file or embed attached to a LayerObject, shown in the object's card in
    `position` order. The first image is the cover. Files go to the public tier
    (respondents load them unauthenticated in <img>/<audio>); `embed` rows carry
    only a URL from the allow-listed hosts."""
    object = models.ForeignKey(LayerObject, on_delete=models.CASCADE, related_name='assets')
    kind = models.CharField(max_length=10, choices=LAYER_ASSET_KINDS)
    file = models.FileField(upload_to=layer_asset_key, max_length=500, blank=True)
    embed_url = models.URLField(max_length=500, blank=True, default='')
    title = models.CharField(max_length=255, blank=True, default='')
    content_type = models.CharField(max_length=100, blank=True, default='')
    size_bytes = models.PositiveIntegerField(default=0)
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        app_label = 'survey'
        ordering = ['position', 'id']

    def __str__(self):
        return f"{self.object.key} / {self.kind} / {self.title}"

    @property
    def url(self):
        if self.kind == 'embed':
            return self.embed_url
        return self.file.url if self.file else ''


SECTION_LAYOUT_CHOICES = (
    ("map", _("Map")),
    ("image", _("Picture")),
    ("form", _("Form")),
)
# Stages without a map (change section-layout-controls, #473): no map chrome,
# no geolocation prompt, no geo / map-only questions. ONE definition, read by
# the section form, the question form, layers and the ZIP import.
MAPLESS_LAYOUTS = ("form", "image")
PANEL_SIDE_CHOICES = (
    ("left", _("Left")),
    ("right", _("Right")),
)
PANEL_WIDTH_CHOICES = (
    ("default", _("Narrow")),
    ("third", _("A third of the screen")),
    ("half", _("Half the screen")),
)
# Where the panel's content sits inside the panel (change panel-content-align,
# #476): opt-in, desktop only, ignored by form sections.
CONTENT_WIDTH_CHOICES = (
    ("full", _("Full panel width")),
    ("column", _("Centred column")),
)
CONTENT_VALIGN_CHOICES = (
    ("top", _("Top")),
    ("middle", _("Middle")),
)


def legend_only_q():
    """Q matching the legacy legend-only Objects questions (`panel_mode='legend'`, no sub-question):
    since change map-layers-study-area their layer shows through a placement, so the editor and the
    respondent page list them nowhere; release PR 2 deletes the rows. A new Objects question without
    sub-questions yet is NOT one of them — it is a question being written."""
    from django.db.models import Exists, OuterRef
    subs = Question.objects.filter(parent_question_id=OuterRef('pk'))
    return Q(input_type='layer_objects', panel_mode='legend') & ~Exists(subs)


class LayerPlacement(models.Model):
    """A reference layer on the maps of a survey (change map-layers-study-area, spec
    map-layer-placement): the one thing that puts a layer on a section's map.

    Keyed like the translation table — the CANONICAL survey plus section references
    (`<code>` or `<code>#<n>`, see `survey.section_refs`), never section FKs — so draft
    copies, publish and restore read the canonical rows and nothing copies them."""
    SCOPE_ALL = 'all'
    SCOPE_SECTIONS = 'sections'
    SCOPE_CHOICES = [(SCOPE_ALL, _('Every section with a map')), (SCOPE_SECTIONS, _('Picked sections'))]

    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='layer_placements')
    layer = models.ForeignKey('SurveyMapLayer', on_delete=models.CASCADE, related_name='placements')
    scope = models.CharField(max_length=8, choices=SCOPE_CHOICES, default=SCOPE_ALL)
    sections = models.JSONField(default=list, blank=True,
                                help_text=_('`sections` scope only: section references `<code>` or `<code>#<n>`.'))
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        ordering = ['position', 'id']
        constraints = [
            models.UniqueConstraint(fields=['survey', 'layer'], name='layer_placement_one_per_survey'),
        ]

    def __str__(self):
        return f'{self.survey_id} / layer {self.layer_id} ({self.scope})'


STUDY_AREA_SOURCE_CHOICES = [
    ('place', _('Place name')),
    ('upload', _('Uploaded file')),
    ('layer', _('Survey layer')),
    ('draw', _('Drawn')),
]


class StudyArea(models.Model):
    """The area a survey is about (change map-layers-study-area, spec survey-study-area, #303).
    Not a layer: one per CANONICAL survey, read by draft copies and versions through
    `layer_owner`. The respondent map opens on it, `fog` greys the outside, and
    `refuse_outside` makes the browser and the section POST refuse map answers outside it."""
    survey = models.OneToOneField('SurveyHeader', on_delete=models.CASCADE, related_name='study_area')
    geometry = geomodels.MultiPolygonField(srid=4326)
    source = models.CharField(max_length=8, choices=STUDY_AREA_SOURCE_CHOICES, default='draw')
    place_name = models.CharField(max_length=255, blank=True, default='')
    osm_ref = models.CharField(max_length=40, blank=True, default='',
                               help_text=_('OpenStreetMap object the boundary came from, e.g. `R123456`.'))
    fog = models.BooleanField(default=True)
    refuse_outside = models.BooleanField(default=False)
    # Creator text shown when a mark is refused; keyed by language like `thanks_html`,
    # written by the study area service and the Translations tab (`survey:study_area_message`).
    message = models.JSONField(default=dict, blank=True)
    refused_marks = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return f'Study area of {self.survey_id}'


class SectionStudyArea(models.Model):
    """One map section's choice of study area (change section-study-area, #781): the survey's area
    (the default, also meant by no row), its own area, or none. Keyed like `LayerPlacement` — the
    CANONICAL survey plus a section reference (`<code>` / `<code>#<n>`, see `survey.section_refs`) —
    so draft copies, versions and restores resolve it to their own section and nothing copies it.
    A row switched back to `survey` or `none` keeps its outline, so Own area restores it. Written
    only by `survey/services/study_area.py`; the fields mirror `StudyArea` so both answer the same
    reads (guard, message, describe, print)."""
    MODE_SURVEY = 'survey'
    MODE_OWN = 'own'
    MODE_NONE = 'none'
    MODE_CHOICES = [(MODE_SURVEY, _("Survey's area")), (MODE_OWN, _('Own area')), (MODE_NONE, _('No area'))]

    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='section_study_areas')
    section_ref = models.CharField(max_length=20)
    mode = models.CharField(max_length=8, choices=MODE_CHOICES, default=MODE_SURVEY)
    geometry = geomodels.MultiPolygonField(srid=4326, null=True, blank=True)
    source = models.CharField(max_length=8, choices=STUDY_AREA_SOURCE_CHOICES, default='draw')
    place_name = models.CharField(max_length=255, blank=True, default='')
    osm_ref = models.CharField(max_length=40, blank=True, default='')
    fog = models.BooleanField(default=True)
    refuse_outside = models.BooleanField(default=False)
    message = models.JSONField(default=dict, blank=True)
    refused_marks = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        constraints = [
            models.UniqueConstraint(fields=['survey', 'section_ref'], name='section_study_area_one_per_ref'),
        ]

    def __str__(self):
        return f'Study area of {self.survey_id} / {self.section_ref} ({self.mode})'


#survey sections
class SurveySection(models.Model):
    is_head = models.BooleanField(default=False)

    layout = models.CharField(max_length=8, choices=SECTION_LAYOUT_CHOICES, default="map", help_text=_('What fills the screen beside the panel: "map", "image" (the section picture, else the survey cover) or "form" (a classic full-width form with no map)'))
    panel_side = models.CharField(max_length=5, choices=PANEL_SIDE_CHOICES, default="left", help_text=_('Side of the screen the question panel sits on (desktop; map and image sections).'))
    panel_width = models.CharField(max_length=8, choices=PANEL_WIDTH_CHOICES, default="default", help_text=_('Width preset of the question panel (desktop; map and image sections).'))
    content_width = models.CharField(max_length=6, choices=CONTENT_WIDTH_CHOICES, default="full", help_text=_('"column" sets the panel content as a centred column of reading width (desktop; map and image sections).'))
    content_valign = models.CharField(max_length=6, choices=CONTENT_VALIGN_CHOICES, default="top", help_text=_('"middle" centres panel content shorter than the panel vertically (desktop; map and image sections).'))
    keep_panel_open = models.BooleanField(default=False, help_text=_('Keep the question panel open while respondents place points or draw on a computer screen; placement aids centre on the visible map (map sections).'))
    stage_image = models.ImageField(upload_to='sections/', null=True, blank=True, help_text=_('Picture shown beside the panel on an image section; empty = the survey cover.'))
    next_label = models.CharField(max_length=30, null=True, blank=True, help_text=_('Custom label for the forward button, e.g. "Start" on a welcome section. Empty = the default Next/Finish.'))
    survey_header = models.ForeignKey("SurveyHeader", on_delete=models.CASCADE)
    name = models.CharField(max_length=45, default="survey_description", validators=[validate_url_name]) #section_a
    title = models.CharField(max_length=256, null=True, blank=True) #Your Home Area
    # Creator-authored rich text (rendered |safe on the section page), so no cap.
    subheading = models.TextField(null=True, blank=True) #Several question about your home area quality
    code = models.CharField(max_length=8)

    start_map_postion = geomodels.PointField(null=True, blank=True, help_text=_('Override map position for this section. Null = keep current map position.'))
    start_map_zoom = models.IntegerField(null=True, blank=True, help_text=_('Override map zoom for this section. Null = keep current zoom.'))
    use_geolocation = models.BooleanField(default=False, help_text=_('If true, fly to respondent location when entering this section.'))
    override_basemap = models.CharField(max_length=50, null=True, blank=True, help_text=_('Override basemap for this section (a preset key or "style:<uuid>"). Null = keep current basemap.'))
    hidden_layers = models.JSONField(default=list, blank=True, help_text=_('IDs of SurveyMapLayer rows hidden on this section. Empty = all layers visible. Stale IDs are ignored at render time.'))

    next_section = models.ForeignKey("SurveySection", null=True, blank=True, on_delete=models.SET_NULL, related_name='survey_next_section')
    prev_section = models.ForeignKey("SurveySection", null=True, blank=True, on_delete=models.SET_NULL, related_name='survey_prev_section')

    # {"question_code": <str>, "choice_codes": [<int>, ...]} or
    # {"question_code": <str>, "answered": true} or null = always visible.
    # References are by code, not FK: option identity only exists as a JSON code, and
    # question codes survive ZIP import via code_remap. See survey/visibility.py.
    visibility_rule = models.JSONField(null=True, blank=True, help_text=_('Show this section only when the referenced choice question\'s answer includes any of the referenced option codes, or (with "answered": true) any option at all. Null = always shown.'))
    # Who this section is for (spec question-audience): its members inherit the
    # narrowing. Judged by survey/visibility.py per surface, never by a template.
    audience = models.CharField(max_length=12, choices=AUDIENCE_CHOICES, default=AUDIENCE_EVERYONE)

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return self.name

    @property
    def has_map(self):
        return self.layout not in MAPLESS_LAYOUTS

    def effective_panel_side(self):
        """The screen side the panel takes in the active language (#865).

        `panel_side` is the creator's choice for a left-to-right page: the
        panel at the start of the line ('left') or at its end ('right'). A
        right-to-left language starts on the right, so the side mirrors, like
        the map controls (mapCorner in base_survey_template.html)."""
        from .respondent_language import text_direction
        side = self.panel_side if self.panel_side in ('left', 'right') else 'left'
        if text_direction() == 'rtl':
            return 'left' if side == 'right' else 'right'
        return side

    def layout_classes(self):
        """The `<body>` classes that put this section's stage, panel side and
        panel width on the respondent page (the HTMX swap derives the same set
        from `#section-data` in base_survey_template.html). Side and width
        mean nothing on a form section; unknown values render as defaults."""
        if self.layout == 'form':
            return 'survey-form-layout'
        classes = ['survey-image-layout'] if self.layout == 'image' else []
        if self.effective_panel_side() == 'right':
            classes.append('panel-right')
        if self.panel_width in ('third', 'half'):
            classes.append('panel-w-' + self.panel_width)
        if self.content_width == 'column':
            classes.append('content-column')
        if self.content_valign == 'middle':
            classes.append('content-middle')
        if self.keep_panel_open and self.layout not in MAPLESS_LAYOUTS:
            classes.append('panel-keep')
        return ' '.join(classes)

    def stage_image_url(self):
        """Picture of an image stage: the section's own, else the survey cover,
        else '' (the stage stays a tinted area)."""
        for image in (self.stage_image, self.survey_header.cover_image):
            if image:
                try:
                    return image.url
                except ValueError:
                    continue
        return ''

    def questions(self):
        if not hasattr(self, "__qcache"):
            self.__qcache = (Question.objects.filter(survey_section=self).filter(parent_question_id__isnull=True)
                             .exclude(legend_only_q()).order_by('order_number'))
        return self.__qcache

    def answer_count(self):
        """Answers that deleting this section would destroy.

        Sub-questions carry the same `survey_section` as their parent — that is
        why `questions()` above has to filter them out — so this one filter
        already covers them, at any nesting depth.
        """
        return Answer.objects.filter(question__survey_section=self).count()

    def get_translated_title(self, lang):
        if not lang:
            return self.title
        try:
            translation = self.translations.get(language=lang)
            return translation.title if translation.title else self.title
        except SurveySectionTranslation.DoesNotExist:
            return self.title

    def get_translated_subheading(self, lang):
        if not lang:
            return self.subheading
        try:
            translation = self.translations.get(language=lang)
            return translation.subheading if translation.subheading else self.subheading
        except SurveySectionTranslation.DoesNotExist:
            return self.subheading

    def get_translated_next_label(self, lang):
        if not lang:
            return self.next_label
        try:
            translation = self.translations.get(language=lang)
            return translation.next_label if translation.next_label else self.next_label
        except SurveySectionTranslation.DoesNotExist:
            return self.next_label


class SurveySectionTranslation(models.Model):
    section = models.ForeignKey("SurveySection", on_delete=models.CASCADE, related_name='translations')
    language = models.CharField(max_length=10, help_text=_('ISO 639-1 language code'))
    title = models.CharField(max_length=256, null=True, blank=True)
    # Mirrors SurveySection.subheading.
    subheading = models.TextField(null=True, blank=True)
    # Mirrors SurveySection.next_label.
    next_label = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        app_label = 'survey'
        unique_together = ('section', 'language')

    def __str__(self):
        return f"{self.section.name} ({self.language})"


def question_code_generator():
    while True:
        code = "Q_"+str(random.random())[2:12]
        try:
            Question.objects.get(code=code)
        except:
            return code

class Question(models.Model):    
    survey_section = models.ForeignKey("SurveySection", on_delete=models.CASCADE)
    parent_question_id = models.ForeignKey('self', default=None, null=True, blank=True, on_delete=models.CASCADE)
    code = models.CharField(max_length=50, default=question_code_generator)
    order_number = models.IntegerField(default=0) # unique in section or popup
    name = models.CharField(max_length=512, null=True, blank=True)
    # Unbounded: for a Formatted Text block this field is the block's whole body,
    # authored in a rich-text editor, so 512 characters is not a hint but a wall.
    subtext = models.TextField(null=True, blank=True)
    input_type = models.CharField(max_length=80, choices=INPUT_TYPE_CHOICES)
    choices = models.JSONField(null=True, blank=True, validators=[ChoicesValidator()])
    required = models.BooleanField(default=False)
    validation_settings = models.JSONField(default=dict, blank=True, help_text=_('Per-question settings: number {min_value, max_value}, geo {min_features, max_features, price}, spray {max_dots}, files {max_file_bytes, max_files}, budget'))
    color = models.CharField(verbose_name=_(u'Color'), max_length=7, help_text=_(u'HEX color, as #RRGGBB'), default="#000000")
    icon_class = models.CharField(default="", max_length=80, help_text=_(u'Must be Font-Awesome class'), blank=True, null=True)
    # `spraycan` only: brush radius in screen pixels, by size name
    # (question_types.SPRAY_BRUSH_PX). A model field rather than a key of
    # `validation_settings` because that JSON does not ride the survey ZIP.
    spray_brush = models.CharField(max_length=6, choices=SPRAY_BRUSH_CHOICES, default=SPRAY_BRUSH_DEFAULT, help_text=_('`spraycan` only: brush size the respondent paints with.'))
    # `point` only: a click on the map places the mark, without the draw
    # button first. Honoured only while the question is the only top-level
    # geo question in its section (question_types.tap_to_place_active).
    tap_to_place = models.BooleanField(default=False, help_text=_('`point` only: a tap on the map places a mark. Works only while this is the only map question on its page.'))
    image = models.ImageField(upload_to ='images/', null=True, blank=True)
    display_style = models.CharField(max_length=20, choices=DISPLAY_STYLE_CHOICES, default="default", help_text=_('Rendering style: rating styles ("default" inherits the survey-wide style), "dropdown" or "icon_grid" for choice, "icon_grid" for multichoice (question_types.DISPLAY_STYLES_BY_TYPE)'))
    # Same shape and semantics as SurveySection.visibility_rule; a question is visible
    # only when its section is visible AND this rule (if any) is satisfied.
    visibility_rule = models.JSONField(null=True, blank=True, help_text=_('Show this question only when the referenced choice question\'s answer includes any of the referenced option codes, or (with "answered": true) any option at all. Null = always shown.'))
    audience = models.CharField(max_length=12, choices=AUDIENCE_CHOICES, default=AUDIENCE_EVERYONE, help_text=_('Who sees this question: everyone, respondents only, or operators only (the operator entry form).'))
    # `layer_objects` only: the reference layer whose objects this question lists.
    # PROTECT — deleting the layer would orphan every answer hanging on its
    # objects; the settings card refuses and names the question instead.
    layer = models.ForeignKey(SurveyMapLayer, null=True, blank=True, on_delete=models.PROTECT, related_name='questions')
    min_objects = models.PositiveIntegerField(default=0, help_text=_('`layer_objects` only: the respondent must answer about at least this many objects to move on. 0 = optional. Replaces `required` for this type.'))
    objects_search = models.CharField(max_length=4, choices=OBJECTS_SEARCH_CHOICES, default='auto', help_text=_('`layer_objects` only: whether the list shows a search box and category chips.'))
    panel_mode = models.CharField(max_length=6, choices=PANEL_MODE_CHOICES, default='list', help_text=_('`layer_objects` only: list the objects in the panel, or show one legend line.'))
    # Sub-questions of an Objects-on-the-map question only: other respondents
    # see this sub-question's answers on the object — 👍/👎 counts for `thumbs`,
    # comments for text. A property of the sub-question, not of the layer's
    # source, so an uploaded layer shares exactly like respondents' marks do
    # (owner decision 2026-09-07, mockups/journey.md).
    share_with_respondents = models.BooleanField(default=False, help_text=_('Sub-questions of an Objects-on-the-map question: other respondents see the answers on the object (👍/👎 counts, comments).'))
    # The group this question sits in (change question-groups, #340), or None.
    # SET_NULL is what "delete only the group" means: the members stay where they
    # are in the order, ungrouped. The group's order_number shares this question's
    # sequence; members follow it contiguously (survey/groups.py).
    group = models.ForeignKey("QuestionGroup", null=True, blank=True, on_delete=models.SET_NULL, related_name='questions')

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return self.name

    @property
    def can_have_subquestions(self):
        """Questions that put objects on the map own sub-questions: the
        respondent's own geometry (point/line/polygon) and the creator's layer
        objects. One mechanism, two entry points (spec survey-editor)."""
        from survey.question_types import PARENT_TYPES
        return self.input_type in PARENT_TYPES and self.parent_question_id_id is None

    @property
    def collects_objects(self):
        """An Objects-on-the-map question with at least one sub-question asks
        about each object; without any it only SHOWS the layer — no answered
        state, no minimum, nothing to count (spec layer-objects-question,
        owner decision 2026-09-06: "если у слоя не будет подвопросов, то он
        и не будет ничего собирать")."""
        # An unsaved question (the editor's live preview builds one) has no
        # sub-questions; Django 5 refuses an unsaved instance in a related
        # filter instead of matching nothing.
        return (self.input_type == 'layer_objects'
                and self.pk is not None
                and Question.objects.filter(parent_question_id=self).exists())

    def thumbs_choices(self):
        """The fixed 👍/👎 choice list — codes 1 and 0, names `up`/`down`."""
        from survey.question_types import THUMBS_CHOICES
        return [dict(c) for c in THUMBS_CHOICES]

    def budget_settings(self):
        """The normalised budget record of a `budget` question (change
        budget-question), None for any other type."""
        from survey import budget
        return budget.settings_of(self)

    def price(self):
        """A geo question's price under a budget group (change budget-question):
        `{"amount", "per"}` or None."""
        from survey import budget
        return budget.price_of(self)

    def budget_items(self, language=None):
        """The items a `budget` question allocates to — from `choices` or from
        the bound layer's objects, see `budget.items_of`."""
        from survey import budget
        return budget.items_of(self, language)

    def subQuestions(self):
    	if not hasattr(self, "__sqcache"):
    		self.__sqcache = Question.objects.filter(parent_question_id=self).order_by('order_number')
    	return self.__sqcache

    def answers(self):
        if not hasattr(self, "__acache"):
            self.__acache = Answer.objects.filter(question=self)
        return self.__acache

    def descendant_question_ids(self):
        """This question's id plus every sub-question beneath it.

        The editor only offers one level of sub-question today, but the model
        allows deeper nesting, so this walks rather than assuming a depth — an
        undercount here would understate what a delete destroys, which is the
        one number this must not get wrong.
        """
        ids = [self.id]
        frontier = [self.id]
        while frontier:
            children = list(
                Question.objects.filter(parent_question_id__in=frontier)
                .values_list('id', flat=True)
            )
            if not children:
                break
            ids.extend(children)
            frontier = children
        return ids

    def answer_count(self):
        """Answers that deleting this question would destroy, sub-questions included."""
        return Answer.objects.filter(question_id__in=self.descendant_question_ids()).count()

    def get_translated_name(self, lang):
        # Unsaved instances (the editor's live-preview drafts) have no
        # translations relation to query.
        if not lang or self.pk is None:
            return self.name
        try:
            translation = self.translations.get(language=lang)
            return translation.name if translation.name else self.name
        except QuestionTranslation.DoesNotExist:
            return self.name

    def get_translated_subtext(self, lang):
        if not lang or self.pk is None:
            return self.subtext
        try:
            translation = self.translations.get(language=lang)
            return translation.subtext if translation.subtext else self.subtext
        except QuestionTranslation.DoesNotExist:
            return self.subtext

    def ranking_items(self, language=None):
        """Items a ranking question asks the respondent to order."""
        return [
            {"code": c["code"], "name": self.get_choice_name(c["code"], language) or str(c["code"])}
            for c in (self.choices or [])
        ]

    def star_choices(self):
        """Choices a star rating lays out, defaulting to five numbered steps.

        Kept out of the database: a question set to stars without choices gets
        1..5 at render time, so the style works the moment it is picked and no
        existing question is rewritten. Names are the numbers themselves, which
        is what a star answer should read as in an export.
        """
        if self.choices:
            return self.choices
        return [{"code": i, "name": str(i)} for i in range(1, DEFAULT_STAR_COUNT + 1)]

    def star_icon(self):
        """Icon a star rating draws, falling back to a solid star."""
        return (self.icon_class or "").strip() or DEFAULT_STAR_ICON

    def star_color(self):
        """Colour a star rating draws in, falling back to gold.

        `color` defaults to #000000 on every question, so black is read as
        "never set" rather than as a deliberate choice — black stars are not
        what an untouched question should render, and back-filling gold onto
        existing questions would be a migration that changes questions nobody
        asked to change. A creator who really wants black can pick #000001.
        """
        value = (self.color or "").strip()
        return value if value and value.lower() != "#000000" else DEFAULT_STAR_COLOR

    def get_choice_name(self, code, lang=None):
        for choice in self.choices or []:
            if choice["code"] == code:
                names = choice["name"]
                if isinstance(names, dict):
                    if lang and lang in names:
                        return names[lang]
                    if "en" in names:
                        return names["en"]
                    return next(iter(names.values()))
                return names
        return str(code)

    def other_choice_code(self):
        """Code of this question's write-in option, or None (spec other-option-write-in)."""
        from . import other_option
        return other_option.other_code(self)


class QuestionTranslation(models.Model):
    question = models.ForeignKey("Question", on_delete=models.CASCADE, related_name='translations')
    language = models.CharField(max_length=10, help_text=_('ISO 639-1 language code'))
    name = models.CharField(max_length=512, null=True, blank=True)
    # Mirrors Question.subtext — a translated Formatted Text body is just as long.
    subtext = models.TextField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        unique_together = ('question', 'language')

    def __str__(self):
        return f"{self.question.code} ({self.language})"


GROUP_DISPLAY_STYLE_CHOICES = (
    ("plain", _("Plain")),
    ("card", _("Card")),
    ("collapsible", _("Collapsible")),
)


def group_code_generator():
    while True:
        code = "G_" + str(random.random())[2:12]
        if not QuestionGroup.objects.filter(code=code).exists():
            return code


class QuestionGroup(models.Model):
    """A run of questions with one title, description, display style and rule.

    A container, not a question: it collects nothing and has no answers. It sits
    in a section (`parent_question` None) or in the pop-up of a geo /
    Objects-on-the-map question. Its `order_number` is a slot in the same
    sequence as its sibling questions and its members follow it contiguously, so
    every reader that walks `section.questions()` / `subQuestions()` keeps its
    order (change question-groups, D2). Groups never nest.
    """
    survey_section = models.ForeignKey("SurveySection", on_delete=models.CASCADE, related_name='question_groups')
    parent_question = models.ForeignKey("Question", null=True, blank=True, on_delete=models.CASCADE, related_name='sub_question_groups')
    code = models.CharField(max_length=50, default=group_code_generator)
    title = models.CharField(max_length=512, blank=True, default="")
    # Creator rich text, stored through html_sanitize.coerce_creator_html.
    description = models.TextField(blank=True, default="")
    display_style = models.CharField(max_length=12, choices=GROUP_DISPLAY_STYLE_CHOICES, default="card")
    # Same shape as Question.visibility_rule; hides every member when false.
    visibility_rule = models.JSONField(null=True, blank=True)
    audience = models.CharField(max_length=12, choices=AUDIENCE_CHOICES, default=AUDIENCE_EVERYONE)
    order_number = models.IntegerField(default=0)
    # A budget group (change budget-question): `{"total", "unit", "symbol"}`
    # through survey.budget.normalise_budget_settings(…, 'group'). Its member
    # geo questions carry a price (`validation_settings['price']`); the
    # respondent places marks until the budget is spent. Null = an ordinary group.
    budget = models.JSONField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ('order_number', 'id')

    def __str__(self):
        return self.title or self.code

    def budget_settings(self):
        """The normalised budget record, or None for an ordinary group."""
        from survey import budget
        return budget.group_settings(self)

    def members(self):
        return self.questions.order_by('order_number', 'id')

    def get_translated_title(self, lang):
        if not lang or self.pk is None:
            return self.title
        t = self.translations.filter(language=lang).first()
        return t.title if t and t.title else self.title

    def get_translated_description(self, lang):
        if not lang or self.pk is None:
            return self.description
        t = self.translations.filter(language=lang).first()
        return t.description if t and t.description else self.description

    def clean(self):
        from django.core.exceptions import ValidationError
        parent = self.parent_question
        if parent is not None:
            if parent.parent_question_id_id is not None:
                raise ValidationError(_('A group can only sit under a top-level question.'))
            if parent.survey_section_id != self.survey_section_id:
                raise ValidationError(_('A pop-up group belongs to the section of its question.'))


class QuestionGroupTranslation(models.Model):
    group = models.ForeignKey("QuestionGroup", on_delete=models.CASCADE, related_name='translations')
    language = models.CharField(max_length=10, help_text=_('ISO 639-1 language code'))
    title = models.CharField(max_length=512, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        unique_together = ('group', 'language')

    def __str__(self):
        return f"{self.group.code} ({self.language})"


class TranslationSource(models.Model):
    """What the original text looked like when a translation was written
    (change translation-table).

    One row per (canonical survey, occurrence key, language): `source_hash`
    is the hash of the primary-language text at the moment the translation
    of that occurrence was saved. The Translations tab compares it with the
    current text to show a translation as *outdated*. Keys are built from
    entity CODES (`survey/translation_table.py`), so the rows survive the
    draft copy, publishing and restored versions without being copied; a
    missing row means "unknown", which the table reads as translated.
    """
    survey = models.ForeignKey("SurveyHeader", on_delete=models.CASCADE, related_name='translation_sources')
    key = models.CharField(max_length=160)
    language = models.CharField(max_length=10)
    source_hash = models.CharField(max_length=40)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        unique_together = ('survey', 'key', 'language')

    def __str__(self):
        return f"{self.key} ({self.language})"


def upload_key(instance, filename):
    """uploads/<survey_uuid>/<token>/<name> (the private prefix is the storage's
    location). The token directory guarantees uniqueness without renaming, so the
    responses ZIP and signed downloads keep human filenames."""
    return f'{instance.session.survey.uuid}/{instance.token}/{filename}'


def _private_media_storage():
    # Resolved lazily so the test suite and local dev (USE_S3 unset) get the
    # default filesystem storage without importing boto3 machinery.
    from django.conf import settings as s
    if getattr(s, 'USE_S3', False):
        from survey.storage_backends import PrivateMediaStorage
        return PrivateMediaStorage()
    from django.core.files.storage import default_storage
    return default_storage


class Upload(models.Model):
    """A respondent file between the moment it is uploaded and the moment a
    submitted Answer claims it. Files upload asynchronously (a popup answer
    exists before the section is submitted), so something has to own the bytes
    in between — this row does. `attached=False` past the grace period is the
    orphan-reclamation query."""

    token = models.UUIDField(primary_key=True, default=uuid_module.uuid4, editable=False)
    session = models.ForeignKey("SurveySession", on_delete=models.CASCADE, related_name='uploads')
    question = models.ForeignKey("Question", on_delete=models.PROTECT)
    file = models.FileField(upload_to=upload_key, storage=_private_media_storage, max_length=500)
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100)
    size = models.PositiveIntegerField()
    created_at = models.DateTimeField(default=timezone.now)
    attached = models.BooleanField(default=False)

    class Meta:
        app_label = 'survey'
        indexes = [models.Index(fields=['attached', 'created_at'])]

    def __str__(self):
        return f'{self.original_name} ({self.token})'


class Answer(models.Model):
    survey_session = models.ForeignKey("SurveySession", on_delete=models.CASCADE)
    question = models.ForeignKey("Question", on_delete=models.CASCADE)
    parent_answer_id = models.ForeignKey('self', default=None, null=True, blank=True, on_delete=models.CASCADE)
    selected_choices = models.JSONField(null=True, blank=True)
    # `budget` answers (change budget-question): `{"total": <budget>, "items":
    # {"<item code>": <amount>}}` — in Split the amount given, in Projects the
    # cost of each picked item at answer time. One row per respondent; the
    # total rides along so shares survive a later change of the budget.
    allocation = models.JSONField(null=True, blank=True)

    numeric = models.FloatField(null=True,blank=True)
    text = models.TextField(null=True, blank=True)
    yn = models.BooleanField(null=True, blank=True) #yes-no
    point = geomodels.PointField(null=True, blank=True)
    line = geomodels.LineStringField(null=True, blank=True)
    polygon = geomodels.PolygonField(null=True, blank=True)
    # `spraycan` answers: one cloud of sprayed dots per respondent, in spray
    # order (spec spraycan-question). Column name differs from the input type —
    # resolve through `question_types.geo_column()` / `Answer.geometry`.
    multipoint = geomodels.MultiPointField(null=True, blank=True)
    # SET_NULL, not CASCADE: reclaiming an orphaned Upload must never take a
    # submitted answer's row down with it (and an attached upload is never
    # reclaimed — see reclaim_orphan_uploads).
    upload = models.ForeignKey("Upload", null=True, blank=True, on_delete=models.SET_NULL)
    # Answers ABOUT a creator's layer object (sub-questions of an Objects-on-
    # the-map question): one row per (session, sub-question, object). Never
    # `parent_answer_id` — the respondent did not create the object, the
    # creator did (spec object-answers).
    layer_object = models.ForeignKey(LayerObject, null=True, blank=True, on_delete=models.CASCADE, related_name='answers')
    # Shared map moderation: a creator can hide one comment (a text sub-answer
    # about a `question`-layer object) from other respondents. Read only by the
    # object card and `comment_count`; Responses and export ignore it. Has no
    # meaning on any other answer (spec shared-map-moderation).
    hidden = models.BooleanField(default=False)

    class Meta:
        app_label = 'survey'
        constraints = [
            models.UniqueConstraint(
                fields=['survey_session', 'question', 'layer_object'],
                condition=Q(layer_object__isnull=False),
                name='answer_unique_per_session_question_object',
            ),
        ]

    @property
    def geometry(self):
        """The geometry this answer carries, whatever its question's geo type.

        Resolves the column through `question_types.GEO_COLUMNS` (one
        attribute read, no extra query when `question` is cached or deferred —
        `question_id` alone is not enough, so callers on hot paths should
        `select_related('question')`). Falls back to the first non-null geo
        column, which is what the old `point or line or polygon` did.
        """
        from survey.question_types import GEO_COLUMNS, geo_column
        column = geo_column(self.question.input_type)
        if column is not None:
            value = getattr(self, column)
            if value is not None:
                return value
        for column in GEO_COLUMNS.values():
            value = getattr(self, column)
            if value is not None:
                return value
        return None

    def get_selected_choice_names(self, lang=None):
        codes = self.selected_choices or []
        return [self.question.get_choice_name(code, lang) for code in codes]

    def other_text(self):
        """Write-in of a choice answer, or None unless the flagged option is selected."""
        from . import other_option
        return other_option.answer_text(self)

    def choice_display(self, lang=None):
        """Selected labels for the creator's eyes, the write-in option carrying its text."""
        from . import other_option
        return other_option.display(self, lang)

    def subAnswers(self):
    	if not hasattr(self, "__sacache"):
    		subanswers = Answer.objects.filter(parent_answer_id=self)
    		subquestions = self.question.subQuestions()
    		self.__sacache = {}
    		for subquestion in subquestions:
    			self.__sacache[subquestion] = list(filter(lambda a: a.question == subquestion, subanswers))
    	return self.__sacache


STORY_TYPE_CHOICES = (
    ("map", _("Map")),
    ("open-data", _("Open Data")),
    ("results", _("Results")),
    ("article", _("Article")),
    ("case-study", _("Case study")),
)


class Story(models.Model):
    """A customer story shown on the homepage carousel and at /stories/<slug>/.

    Written by us, in the repo (`survey/story_data/<slug>/`), and installed by
    `seed_story` (change customer-stories-showcase); the admin is for toggling
    `is_published` and fixing typos. `body` is HTML rendered `|safe` — staff-only
    input, so `coerce_creator_html` does not apply. Pictures inside the body are
    `StoryImage` rows referenced as `{img:<key>}` and resolved to storage URLs at
    render time, so the same body works wherever the media prefix differs.
    """
    title = models.CharField(max_length=256)
    slug = models.SlugField(max_length=256, unique=True)
    body = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='stories/', null=True, blank=True)
    story_type = models.CharField(max_length=20, choices=STORY_TYPE_CHOICES, default="article")
    survey = models.ForeignKey("SurveyHeader", on_delete=models.SET_NULL, null=True, blank=True)
    is_published = models.BooleanField(default=False)
    published_date = models.DateTimeField(null=True, blank=True)
    # Showcase fields: the eyebrow (place · sector), the lead, the byline and the fact strip.
    place = models.CharField(max_length=128, blank=True)
    sector = models.CharField(max_length=64, blank=True)
    summary = models.TextField(blank=True)
    credit = models.CharField(max_length=256, blank=True)
    credit_note = models.CharField(max_length=256, blank=True)
    credit_logo = models.ImageField(upload_to='stories/', null=True, blank=True)
    # Where the credit and its note link to (Remington: GRIA's site, the studio's site). Only the
    # story page renders them — the card is one <a> already.
    credit_url = models.URLField(max_length=512, blank=True)
    # Showcase order, set in the admin (change story-display-order): 1 comes first; empty =
    # after every numbered story, newest first. seed_story never touches it.
    position = models.PositiveSmallIntegerField(null=True, blank=True)
    credit_note_url = models.URLField(max_length=512, blank=True)
    # The card may open on a different picture than the page (Olney: the resident's
    # squirrel on the card, the volunteers on the page); falls back to `cover_image`.
    card_image = models.ImageField(upload_to='stories/', null=True, blank=True)
    cover_alt = models.CharField(max_length=512, blank=True)
    cover_credit = models.CharField(max_length=256, blank=True)
    facts = models.JSONField(default=list, blank=True)  # [{"value": "1977", "label": "first count"}]
    # Topic slugs from survey/topics.py (change story-topics): the chips on the story page and
    # the "From the field" block on the matching landing page. Validated by seed_story and the admin.
    topics = models.JSONField(default=list, blank=True)
    # {"de": {"title": ..., "summary": ..., "body": ..., "facts": [...]}} -- the fields of
    # `stories.TRANSLATABLE` in another language (change german-landing-and-help). Written by
    # `seed_story` from `story.<code>.json` + `body.<code>.html`; a story without an entry has
    # no page in that language.
    translations = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = 'survey'
        verbose_name_plural = 'stories'

    @classmethod
    def from_db(cls, db, field_names, values):
        # Inside `stories.reading_in(code)` -- the translated marketing routes -- a story is
        # read in that language. Everywhere else (admin, English pages, commands) this is a no-op.
        story = super().from_db(db, field_names, values)
        from .stories import apply_translation, reading_language
        code = reading_language()
        if code and 'translations' in field_names:
            apply_translation(story, code)
        return story

    def save(self, *args, **kwargs):
        if getattr(self, 'translated_into', None):
            raise RuntimeError('A story read in translation is a view of the row; it is never saved.')
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_story_type_display_label(self):
        return dict(STORY_TYPE_CHOICES).get(self.story_type, self.story_type)

    @classmethod
    def in_showcase_order(cls, queryset=None):
        """Stories as the landing and /stories/ list them (change story-display-order): by the
        admin-set `position` (1 first), stories without one after them, newest first."""
        from django.db.models import F
        qs = cls.objects.all() if queryset is None else queryset
        return qs.order_by(F('position').asc(nulls_last=True), '-published_date')

    @property
    def card_picture(self):
        return self.card_image or self.cover_image

    @property
    def has_lessons(self):
        """True when the body carries the "Lessons learned" callout (change story-lessons-learned)."""
        return 'class="sd-lessons"' in (self.body or '')


class StoryImage(models.Model):
    """A picture inside a story body, addressed as `{img:<key>}` (public media tier)."""
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name='images')
    key = models.SlugField(max_length=64)
    image = models.ImageField(upload_to='stories/')

    class Meta:
        app_label = 'survey'
        constraints = [
            models.UniqueConstraint(fields=['story', 'key'], name='story_image_key_unique'),
        ]

    def __str__(self):
        return f"{self.story.slug}:{self.key}"


class AbuseEvent(models.Model):
    """Audit log of triggered abuse defenses on the registration endpoint.

    Each defense (captcha, ratelimit, honeypot) writes one row when it
    blocks a request. The Phase 3 anomaly dashboard queries this table.
    The 'email_domain' choice is reserved for the Phase 2 disposable-domain
    blocklist defense; including it here avoids a future migration.

    Intentionally does NOT persist email or attempted username — those have
    GDPR retention concerns. They MAY appear in the operational log line for
    short-lived diagnostic use but are never stored.
    """

    DEFENSE_CHOICES = (
        ('captcha', 'Turnstile CAPTCHA'),
        ('ratelimit', 'Rate Limit'),
        ('honeypot', 'Honeypot'),
        ('email_domain', 'Disposable Email Domain'),
        ('content_screen', 'Content screening'),
    )

    defense = models.CharField(max_length=20, choices=DEFENSE_CHOICES, db_index=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        app_label = 'survey'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.defense} from {self.ip} at {self.created_at}"


class ContentReview(models.Model):
    """A survey waiting for, or decided by, the owner's phishing review.

    Written by `survey/content_screening.py` when a published survey's text
    scores at or above the hold threshold (`source='screen'`, `status='pending'`)
    or when a respondent reports it (`source='report'`, `status='reported'`).
    A `pending` row is what makes `check_survey_access` serve the neutral
    unavailable page; a `reported` row holds nothing — a report must never let
    anyone take a competitor's survey offline. Decisions are the owner's only:
    `cleared` (release) or `confirmed` (account deactivated, surveys closed).

    Anchored to the CANONICAL survey — `publish_draft()` copies the draft's
    text onto it, so the row survives versioning. `fingerprint` is the SHA-256
    of the screened text: a cleared survey is not held again until its text
    changes. See openspec/changes/phishing-content-review/design.md (D1, D4).
    """

    STATUS_CHOICES = (
        ('pending', 'Held, waiting for review'),
        ('reported', 'Reported by a respondent'),
        ('cleared', 'Released'),
        ('confirmed', 'Confirmed phishing'),
    )
    SOURCE_CHOICES = (
        ('screen', 'Content screening'),
        ('report', 'Respondent report'),
    )
    OPEN_STATUSES = ('pending', 'reported')

    # Exactly one subject (change landing-core): a canonical survey or a site.
    survey = models.ForeignKey('SurveyHeader', null=True, blank=True, on_delete=models.CASCADE,
                               related_name='content_reviews')
    site = models.ForeignKey('Site', null=True, blank=True, on_delete=models.CASCADE,
                                related_name='content_reviews')
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='pending')
    source = models.CharField(max_length=8, choices=SOURCE_CHOICES, default='screen')
    trigger = models.CharField(max_length=16, blank=True, default='')
    score = models.IntegerField(default=0)
    signals = models.JSONField(default=list, blank=True)
    fingerprint = models.CharField(max_length=64, blank=True, default='')
    report_count = models.PositiveIntegerField(default=0)
    note = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='content_reviews_decided',
    )

    class Meta:
        app_label = 'survey'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['survey', 'status'], name='survey_contentreview_open_idx')]
        constraints = [
            models.CheckConstraint(
                name='contentreview_one_subject',
                condition=Q(survey__isnull=False, site__isnull=True) | Q(survey__isnull=True, site__isnull=False),
            ),
        ]

    def __str__(self):
        subject = f'site={self.site_id}' if self.site_id else f'survey={self.survey_id}'
        return f"review #{self.pk} {self.status} {subject} score={self.score}"

    @property
    def is_open(self):
        return self.status in self.OPEN_STATUSES


class AuditLog(models.Model):
    """Append-only audit log of destructive/lifecycle editor operations.

    References the target survey by stored uuid+name (no FK) so records
    survive a permanent purge; the actor FK uses SET_NULL so records survive
    account deletion. Rows are written via survey.audit.audit() which never
    raises, and are read-only in the admin. See
    openspec/changes/survey-deletion-safety/design.md (D4, D5).
    """

    ACTION_CHOICES = (
        ('survey_trash', 'Survey moved to trash'),
        ('survey_restore', 'Survey restored from trash'),
        ('survey_purge', 'Survey permanently deleted'),
        ('survey_auto_purge', 'Survey auto-purged after retention'),
        ('status_transition', 'Lifecycle status transition'),
        ('schedule_cleared', 'Survey period cleared on reopen'),
        ('clear_test_data', 'Test sessions cleared'),
        ('draft_publish', 'Draft published as new version'),
        ('draft_discard', 'Draft discarded'),
        ('password_set', 'Survey password set'),
        ('password_remove', 'Survey password removed'),
        ('token_regenerate', 'Test token regenerated'),
        ('content_screen_close', 'Survey closed after a confirmed phishing review'),
        # Personal API tokens (change auth-core, #379): no target survey;
        # metadata carries the token id, label, scopes, audiences and expiry --
        # never the value.
        ('api_token_create', 'Personal API token created'),
        ('api_token_revoke', 'Personal API token revoked'),
        # OAuth grants (change oauth-server, #313): client id, application id,
        # scopes and audiences -- never a code, a token or the client name.
        ('oauth_consent', 'OAuth app allowed'),
        ('oauth_disconnect', 'OAuth app disconnected'),
        # API & MCP v2 (epic #408): what the editor and the API/MCP now record.
        # Ids and names only -- never respondent text.
        ('response_status', 'Response status changed'),
        ('tracked_link_create', 'Tracked link created'),
        ('tracked_link_delete', 'Tracked link deleted'),
        ('embed_hosts_set', 'Embed hosts set'),
        ('layer_create', 'Map layer created'),
        ('layer_update', 'Map layer updated'),
        ('layer_delete', 'Map layer deleted'),
        ('layer_reorder', 'Map layers reordered'),
        ('layer_object_create', 'Layer object created'),
        ('layer_object_update', 'Layer object updated'),
        ('layer_object_delete', 'Layer object deleted'),
        ('layer_object_status', 'Shared-map mark moderated'),
        ('group_create', 'Question group created'),
        ('group_update', 'Question group updated'),
        ('group_delete', 'Question group deleted'),
        ('question_duplicate', 'Question duplicated'),
        ('section_duplicate', 'Section duplicated'),
        ('question_paste', 'Question pasted'),
        ('section_paste', 'Section pasted'),
        ('question_move', 'Question moved'),
        ('survey_duplicate', 'Survey duplicated'),
        ('version_restore', 'Version restored'),
        # Change operator-edit-from-responses (#527): a section of a finished
        # operator session saved again. Session id and section code only.
        ('response_edit', 'Entered response edited'),
    )

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='audit_entries')
    action = models.CharField(max_length=30, choices=ACTION_CHOICES, db_index=True)
    survey_uuid = models.UUIDField(null=True, blank=True, db_index=True)
    survey_name = models.CharField(max_length=45, blank=True, default='')
    ip = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} on '{self.survey_name}' by {self.actor} at {self.created_at}"


class FunnelReport(SurveyHeader):
    """Display-only proxy hosting the staff creator-funnel admin dashboard.

    Has no table of its own; the admin changelist view is fully overridden to render
    aggregates from CreatorFunnelService. See
    openspec/changes/funnel-monitoring/design.md (D1).
    """

    class Meta:
        proxy = True
        app_label = 'survey'
        verbose_name = 'Funnel dashboard'
        verbose_name_plural = 'Funnel dashboard'


class SignupAttribution(models.Model):
    """Acquisition source of a creator, captured at registration.

    First-touch referrer (classified into a bucket) + any UTM params, persisted
    one-to-one with the User. Absence of a row = unknown source (e.g. users who
    registered before this shipped). See funnel-monitoring change (Phase 1).
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='signup_attribution',
    )
    raw_referrer = models.CharField(max_length=512, blank=True)
    source_bucket = models.CharField(max_length=20, blank=True)  # direct/google/social/other/...
    utm_source = models.CharField(max_length=100, blank=True)
    utm_medium = models.CharField(max_length=100, blank=True)
    utm_campaign = models.CharField(max_length=100, blank=True)
    # Path of the first marketing page seen (from the first-touch cookie); empty
    # for rows captured before the cookie existed.
    landing_path = models.CharField(max_length=200, blank=True)
    # What the creator SAID on the registration form (change signup-heard-from,
    # #810), next to what we observed above. A slug from
    # `events.HEARD_FROM_CHOICES`; empty = not answered (or invited, or before
    # the question existed). The detail is kept only for `other`.
    heard_from = models.CharField(max_length=20, blank=True, default='')
    heard_from_detail = models.CharField(max_length=200, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return f"{self.user_id}: {self.utm_source or self.source_bucket or 'direct'}"


class EmailVerification(models.Model):
    """Whether a creator has confirmed their email address (change login-grace-period, #487).

    Kept apart from `User.is_active`, which means only "not banned"
    (`content_screening.confirm_phishing`). An unconfirmed account may sign in
    for SIGN_IN_GRACE_HOURS after registering; the rule lives in
    `survey/email_verification.py`, never here. No row = confirmed: accounts
    made by `createsuperuser`, the admin or fixtures need no setup, and
    registration always writes one.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='email_verification',
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    # Last activation mail we sent, whatever triggered it.
    last_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return f"{self.user_id}: {'confirmed' if self.verified_at else 'unconfirmed'}"


class UserActivity(models.Model):
    """Last time a user made an authenticated request.

    Unlike `auth_user.last_login` (updated only on explicit authentication) and
    `SurveyHeader.updated_at` (moves only when the parent survey is saved), this
    captures genuine system entry: it is refreshed by `LastActivityMiddleware` on
    any authenticated request, throttled to at most one write per user per
    `LAST_ACTIVITY_THROTTLE_SECONDS`. Absence of a row = no authenticated request
    since this shipped (no backfill). Consumed by the funnel dashboard.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='activity',
    )
    last_activity = models.DateTimeField(db_index=True)

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return f"{self.user_id}: {self.last_activity:%Y-%m-%d %H:%M}"


COHORT_SOURCE_CHOICES = (
    ("auto", _("Automatic rule")),
    ("manual", _("Staff assignment")),
)


class CohortDimension(models.Model):
    """An axis along which users are classified, e.g. "Plan" or "Segment".

    Vocabulary, not code: staff add a dimension or a cohort in the admin without a
    migration. A user holds at most one cohort per dimension, so a dimension's
    cohort counts partition the user base -- see the user-cohorts change (D1).
    Analytical labels only: membership grants nothing.
    """

    slug = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = 'survey'
        ordering = ('order', 'name')

    def __str__(self):
        return self.name


class Cohort(models.Model):
    """One value within a dimension, e.g. "Pro" in Plan or "Universities" in Segment."""

    dimension = models.ForeignKey(
        CohortDimension, on_delete=models.CASCADE, related_name='cohorts',
    )
    slug = models.SlugField(max_length=50)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    color = models.CharField(
        max_length=7, blank=True,
        help_text=_('Hex colour used on the funnel dashboard, e.g. #3b82f6.'),
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = 'survey'
        ordering = ('dimension__order', 'order', 'name')
        constraints = [
            models.UniqueConstraint(
                fields=('dimension', 'slug'), name='unique_cohort_slug_per_dimension',
            ),
        ]

    def __str__(self):
        return f"{self.dimension.name}: {self.name}"


class UserCohort(models.Model):
    """Assignment of one cohort to one user, at most one per dimension.

    `dimension` is denormalised from `cohort.dimension` so the one-per-dimension
    rule is expressible as a database constraint; `save()` keeps the two in sync
    rather than trusting callers. `source` records who decided: automatic
    classification never touches a `manual` row (user-cohorts change, D2).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cohorts',
    )
    dimension = models.ForeignKey(
        CohortDimension, on_delete=models.CASCADE, related_name='assignments',
    )
    cohort = models.ForeignKey(
        Cohort, on_delete=models.CASCADE, related_name='assignments',
    )
    source = models.CharField(max_length=10, choices=COHORT_SOURCE_CHOICES, default='manual')
    note = models.CharField(max_length=255, blank=True)
    assigned_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'dimension'), name='unique_user_cohort_per_dimension',
            ),
        ]

    def save(self, *args, **kwargs):
        self.dimension = self.cohort.dimension
        update_fields = kwargs.get('update_fields')
        if update_fields is not None and 'cohort' in update_fields:
            kwargs['update_fields'] = list(update_fields) + ['dimension']
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user_id}: {self.cohort}"


class DomainSegmentRule(models.Model):
    """Maps one organisation's email domain to a segment cohort.

    Lives in the database rather than in code because this repository is public
    and the list of domains is, in effect, our customer roster. Generic rules
    (freemail, `.edu`, `.gov.uk`) stay in `survey/cohorts.py` -- they name nobody.
    See openspec/changes/domain-rules-to-db/design.md (D1).

    Loaded from a gitignored file via `assign_cohorts --rules-csv`, so the
    production rule set is reproducible without being committed.
    """

    domain = models.CharField(max_length=200, unique=True)
    cohort = models.ForeignKey(
        'Cohort', on_delete=models.CASCADE, related_name='domain_rules',
    )
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        ordering = ('domain',)

    def save(self, *args, **kwargs):
        self.domain = self.domain.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.domain} -> {self.cohort_id}"


NOTE_KIND_CHOICES = (
    ("research", _("Research")),
    ("email", _("Email")),
    ("call", _("Call")),
    ("signal", _("Signal")),
)


class CreatorProfile(models.Model):
    """What we know about a registered creator, beyond what the product records.

    Staff-only. Deliberately shaped like the Contact/Company columns of a CRM so
    the eventual migration is a file handover -- see the creator-dossiers change
    (D1). Every field is optional; an absent profile means "nothing recorded
    yet", never an error.

    These are personal notes about identifiable people: a GDPR subject access
    request obliges us to hand them over verbatim (`export_creators --username`).
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='creator_profile',
    )
    organization = models.CharField(max_length=200, blank=True)
    role = models.CharField(max_length=200, blank=True)
    country = models.CharField(max_length=100, blank=True)
    linkedin_url = models.URLField(max_length=300, blank=True)
    website = models.URLField(max_length=300, blank=True)
    how_found_us = models.CharField(max_length=255, blank=True)
    summary = models.TextField(
        blank=True, help_text=_('Short markdown summary: who this is, in a few lines.'),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'

    def __str__(self):
        return f"{self.user_id}: {self.organization or '—'}"


SURVEY_START_ASK = ''
SURVEY_START_BLANK = 'blank'
SURVEY_START_AI = 'ai'
SURVEY_START_CHOICES = (
    (SURVEY_START_ASK, _('Ask every time')),
    (SURVEY_START_BLANK, _('Start from scratch')),
    (SURVEY_START_AI, _('Draft with AI')),
)


class CreatorPreferences(models.Model):
    """Settings a creator chooses for themselves, starting with UI language.

    Deliberately NOT a field on `CreatorProfile`: that model holds staff-authored
    CRM notes handed over verbatim under a GDPR subject access request, so a
    value the user sets for themselves would read there as something we observed
    about them. Its "absent means nothing recorded yet" semantics do not fit
    either — every creator has a language, even when it is the default.

    `ui_language` is the CREATOR's language and drives editor chrome only.
    Respondent pages activate the SURVEY's language per request (see
    `survey/views.py`), and that must keep winning: a Polish creator opening
    their own German survey has to see German, and so does everyone else.

    Empty string means "not chosen", which is distinct from choosing English —
    it lets `Accept-Language` decide instead.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='preferences',
    )
    ui_language = models.CharField(
        max_length=10, blank=True, default='',
        help_text=_('Creator interface language. Empty = follow the browser.'),
    )
    # In-app changelog (change in-app-changelog). `changelog_seen` is a watermark,
    # the id of the newest entry this creator has seen -- ids are `YYYY-MM-DD-slug`,
    # so "unseen" is a string comparison and one column, not a row per entry.
    # Empty = never looked, which is what a creator who predates the first entry
    # must read as. `changelog_cards` off hides the card only; the page stays.
    changelog_seen = models.CharField(max_length=80, blank=True, default='')
    changelog_cards = models.BooleanField(default=True)
    # How "+ New Survey" starts (change first-survey-onboarding): '' asks on
    # the start page, the other two skip it. A route, not cosmetics, so it is
    # stored here and not in localStorage like the confirmation toggles.
    survey_start_default = models.CharField(
        max_length=10, blank=True, default='', choices=SURVEY_START_CHOICES,
    )
    # "Tell me when it's ready" on /editor/account/mcp/ before the MCP server
    # exists (#306): the launch mailing list, first click only.
    agent_access_requested_at = models.DateTimeField(null=True, blank=True)
    # When the creator pressed "Got it" on the free-plan limit announcement
    # (change free-plan-limit-announcement, #819). Its own column, not the
    # changelog watermark: closing a What's new card is not reading a pricing change.
    limit_announcement_seen_at = models.DateTimeField(null=True, blank=True)
    # The same announcement's strip (every editor page), closed with its ×: it stays
    # closed for this creator on every page and device.
    limit_strip_closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        verbose_name_plural = 'Creator preferences'

    def __str__(self):
        return f"{self.user_id}: {self.ui_language or 'auto'}"


class CreatorNote(models.Model):
    """One dated entry in a creator's timeline: research, an email, a call.

    Append-only by convention: tooling only ever creates notes, so the history of
    a relationship stays a record of what was known when (design D2). Staff may
    still fix a typo by hand. `source_path` records where an imported note came
    from and is what makes re-running the importer safe (D4).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='creator_notes',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='authored_creator_notes',
    )
    kind = models.CharField(max_length=10, choices=NOTE_KIND_CHOICES, default='research')
    happened_on = models.DateField()
    body = models.TextField()
    source_path = models.CharField(
        max_length=500, blank=True, db_index=True,
        help_text=_('Repo-relative path this note was imported from, if any.'),
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        ordering = ('-happened_on', '-id')
        indexes = [
            models.Index(fields=('user', 'happened_on')),
        ]

    def __str__(self):
        return f"{self.user_id} {self.happened_on:%Y-%m-%d} {self.kind}"


class DemoOpen(models.Model):
    """A respondent session started on the demo survey.

    Written only for the survey behind `DEMO_SURVEY_URL`, which is ours -- its
    respondents are prospects evaluating Mapsurvey. The user FK lives here rather
    than on `SurveySession` so that recording it never starts linking our
    customers' respondents to platform accounts (design D4).

    Forward-only from deploy: the full-history *total* of demo opens is derived
    from sessions, only the anonymous/signed-in split comes from these rows.
    """

    session = models.OneToOneField(
        'SurveySession', on_delete=models.CASCADE, related_name='demo_open',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='demo_opens',
        help_text=_('Set when the demo was opened by a signed-in user; NULL = anonymous.'),
    )
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        app_label = 'survey'
        ordering = ('-created_at',)

    def __str__(self):
        who = self.user_id or 'anonymous'
        return f"demo open {self.created_at:%Y-%m-%d} by {who}"


# Public results pages are reports now: `reports.models.Report` / `ReportBlock`
# (change reports-object, #703).


# ─── Comment threads (spec survey-comment-threads) ──────────────────────────

COMMENT_ANCHOR_CHOICES = (
    ('survey', _('Survey')),
    ('question', _('Question')),
    ('section', _('Section')),
    ('session', _('Response')),
    ('block', _('Public results block')),
    ('group', _('Question group')),
)

COMMENT_THREAD_STATUS_CHOICES = (
    ('open', _('Open')),
    ('resolved', _('Resolved')),
)


def comment_attachment_key(instance, filename):
    """comment_attachments/<uuid4>.<ext> on the PRIVATE tier.

    Random and unlistable like `layer_asset_key`, but private where layer
    assets are public: a comment is workspace-internal discussion, never
    something a respondent loads, so the only way to a file is the gated
    download view."""
    ext = (os.path.splitext(filename)[1] or '')[:8].lower()
    return f'comment_attachments/{uuid_module.uuid4().hex}{ext}'


class CommentThread(models.Model):
    """A discussion anchored to exactly one object of a survey.

    `survey` is always the CANONICAL header (`versioning.canonical_of`), whatever
    page the thread was opened from. A question or section is named by its
    `code`, not a FK: `publish_draft()` moves the old rows to an archived header
    and puts freshly cloned rows with the same code on the canonical one, so a
    FK would point at an archived row after the next publish — the same reason
    `SurveyMapLayer.source_question_code` is a code. Codes are regenerated on
    duplicate/paste, so a thread does not follow a duplicated survey; accepted.
    A session or a public-results block keeps one row for life, so those two
    anchors are ordinary FKs. `survey` alone (no other field) is the general
    thread about the survey as a whole.
    """
    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='comment_threads')
    anchor_kind = models.CharField(max_length=10, choices=COMMENT_ANCHOR_CHOICES)
    question_code = models.CharField(max_length=50, blank=True, default='')
    section_code = models.CharField(max_length=8, blank=True, default='')
    # A QuestionGroup by code, for the same reason as question_code (change
    # question-groups). db_default: the previous release, still serving during a
    # deploy, inserts threads without this column.
    group_code = models.CharField(max_length=50, blank=True, default='', db_default='')
    session = models.ForeignKey('SurveySession', null=True, blank=True, on_delete=models.CASCADE, related_name='comment_threads')
    block = models.ForeignKey('reports.ReportBlock', null=True, blank=True, on_delete=models.CASCADE, related_name='comment_threads')
    status = models.CharField(max_length=8, choices=COMMENT_THREAD_STATUS_CHOICES, default='open')
    # Losing an account must not delete the conversation (same rule as
    # CreatorNote.author), hence SET_NULL on every user reference.
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    created_at = models.DateTimeField(default=timezone.now)
    # Bumped by every comment, resolve and reopen: the drawer's sort key.
    last_activity_at = models.DateTimeField(default=timezone.now)
    resolved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ['-last_activity_at', '-id']
        indexes = [
            models.Index(fields=['survey', 'status', 'anchor_kind']),
            models.Index(fields=['survey', 'question_code']),
            models.Index(fields=['survey', 'section_code']),
        ]
        constraints = [
            # Exactly one anchor, and the one `anchor_kind` names. Enforced in
            # the database rather than clean(): every write path (views, a
            # later AI agent, a shell) meets the same wall.
            models.CheckConstraint(
                name='commentthread_one_anchor_only',
                condition=(
                    Q(anchor_kind='survey', question_code='', section_code='', group_code='', session__isnull=True, block__isnull=True)
                    | Q(anchor_kind='question', section_code='', group_code='', session__isnull=True, block__isnull=True) & ~Q(question_code='')
                    | Q(anchor_kind='section', question_code='', group_code='', session__isnull=True, block__isnull=True) & ~Q(section_code='')
                    | Q(anchor_kind='session', question_code='', section_code='', group_code='', session__isnull=False, block__isnull=True)
                    | Q(anchor_kind='block', question_code='', section_code='', group_code='', session__isnull=True, block__isnull=False)
                    | Q(anchor_kind='group', question_code='', section_code='', session__isnull=True, block__isnull=True) & ~Q(group_code='')
                ),
            ),
        ]

    def __str__(self):
        return f'thread #{self.pk} on {self.anchor_kind} ({self.status})'

    @property
    def is_resolved(self):
        return self.status == 'resolved'


class Comment(models.Model):
    """One message in a thread. The opening post is a row like any reply.

    `body` is PLAIN TEXT, escaped on render — the Quill/`html_sanitize`
    pipeline that governs creator rich text does not apply and must not be
    reached for from here. Mentions are stored when the comment is posted so
    rendering reads a relation instead of re-parsing text."""
    thread = models.ForeignKey(CommentThread, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    body = models.TextField(blank=True, default='')
    mentions = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='comment_mentions')
    created_at = models.DateTimeField(default=timezone.now)
    # The author may fix their own text; the mark tells readers it changed. An
    # edit never re-notifies -- the mail already went out with the first wording.
    edited_at = models.DateTimeField(null=True, blank=True)
    # Soft delete keeps the thread readable: the row stays, body and files go.
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ['created_at', 'id']
        indexes = [models.Index(fields=['thread', 'created_at'])]

    def __str__(self):
        return f'comment #{self.pk} in thread #{self.thread_id}'

    @property
    def is_deleted(self):
        return self.deleted_at is not None


COMMENT_ATTACHMENT_KINDS = (
    ('image', _('Image')),
    ('file', _('File')),
)


class CommentAttachment(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='attachments')
    kind = models.CharField(max_length=5, choices=COMMENT_ATTACHMENT_KINDS)
    file = models.FileField(upload_to=comment_attachment_key, storage=_private_media_storage, max_length=500)
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100, blank=True, default='')
    size_bytes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        app_label = 'survey'
        ordering = ['id']

    def __str__(self):
        return self.original_name


class CommentSeen(models.Model):
    """When a member last opened a survey's comments.

    One row per (member, survey), bumped every time the drawer renders. A thread
    whose last activity is newer than this, and was not the member's own, is
    "new" -- the dot in the drawer and on the badges. Conversation across time
    zones is the whole point of the feature, so "what changed since I looked"
    has to be answered without reading everything again."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comment_seen')
    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='comment_seen')
    seen_at = models.DateTimeField(default=timezone.now)

    class Meta:
        app_label = 'survey'
        constraints = [models.UniqueConstraint(fields=['user', 'survey'], name='commentseen_user_survey')]

    def __str__(self):
        return f'{self.user_id} saw comments of {self.survey_id} at {self.seen_at:%Y-%m-%d %H:%M}'


AI_GENERATION_KIND_CHOICES = (
    ('survey_draft', _('Survey draft generation')),
    # Paper forms from photos (change paper-photo-entry, #495): one row per vision
    # call reading a page's answers. The page's code is read locally, never by AI.
    ('paper_page', _('Paper page extraction')),
    # AI analytics (#92) and AI response triage (#95) append values here — no
    # schema change needed when they land.
)

AI_GENERATION_OUTCOME_CHOICES = (
    ('pending', _('Pending')),
    ('success', _('Success')),
    ('not_configured', _('Provider not configured')),
    ('provider_error', _('Provider error')),
    ('invalid_draft', _('Invalid draft')),
    ('error', _('Unexpected error')),
)


class AIGenerationEvent(models.Model):
    """One LLM generation attempt — survey drafts today, analytics/triage later.

    Doubles as the async task-state row (`pending` → terminal outcome): the
    create page polls a status endpoint that reads this row, so generation
    state survives worker restarts and is inspectable in the admin. Also the
    substrate for future per-organization quotas (#87 counts rows) and for
    cost tracking (token usage is stored per attempt).

    The brief is creator-authored project description (never respondent data);
    it is kept because reading real briefs against their outcomes is the only
    way to iterate on prompt quality.
    """

    kind = models.CharField(max_length=30, choices=AI_GENERATION_KIND_CHOICES, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='ai_generation_events',
    )
    organization = models.ForeignKey(
        'Organization', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='ai_generation_events',
    )
    created_survey = models.ForeignKey(
        'SurveyHeader', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='ai_generation_events',
    )
    brief = models.JSONField(default=dict, blank=True)
    languages = models.JSONField(default=list, blank=True)
    provider = models.CharField(max_length=30, blank=True, default='')
    model = models.CharField(max_length=80, blank=True, default='')
    input_tokens = models.IntegerField(null=True, blank=True)
    output_tokens = models.IntegerField(null=True, blank=True)
    latency_ms = models.IntegerField(null=True, blank=True)
    # Latency accounting, deliberately three fields rather than one redefined.
    # `latency_ms` above keeps meaning the TERMINAL provider call, which is what
    # the rows written before this existed were actually measured as -- widening
    # it in place would have made history say something it never measured.
    # `attempts`/`total_latency_ms` cover the whole set, so a generation that
    # retried stops being indistinguishable from a single slow one. For a
    # single-attempt set, total_latency_ms == latency_ms and attempts == 1.
    #
    # `thinking_tokens` is null when the provider did not report reasoning usage
    # (see client._thinking_tokens) -- never 0, which would be a measurement.
    attempts = models.IntegerField(null=True, blank=True)
    total_latency_ms = models.IntegerField(null=True, blank=True)
    thinking_tokens = models.IntegerField(null=True, blank=True)
    # How much of the draft has actually been written, updated as it streams.
    # The worker cannot talk to the polling request, so the row is the channel —
    # the same reasoning that put last_polled_at and redirected_at here, with
    # the same benefit: a worker restart leaves a visible partial state instead
    # of a silently lost one. Null until the first section closes, because a
    # displayed 0 during the model's opening reasoning reads as a stall.
    sections_drafted = models.IntegerField(null=True, blank=True)
    questions_drafted = models.IntegerField(null=True, blank=True)
    outcome = models.CharField(
        max_length=20, choices=AI_GENERATION_OUTCOME_CHOICES, default='pending',
        db_index=True,
    )
    error_detail = models.TextField(blank=True, default='')
    # Hypothesis telemetry, written server-side (no client JS to lose):
    # - generated_blob: the model output as validated, BEFORE the creator edits
    #   anything. Diffing it against the published survey measures how much
    #   manual repair a draft needed — the honest quality metric.
    # - last_polled_at: the create page polls every 2s while pending, so this
    #   is effectively "when the creator stopped waiting" if they left.
    # - redirected_at: set when the status endpoint issues the HX-Redirect,
    #   i.e. the creator was still on the page when the draft finished.
    generated_blob = models.JSONField(null=True, blank=True)
    last_polled_at = models.DateTimeField(null=True, blank=True)
    redirected_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        app_label = 'survey'
        ordering = ('-created_at',)

    def __str__(self):
        return f"{self.kind} {self.outcome} by {self.user_id or 'unknown'} at {self.created_at:%Y-%m-%d %H:%M}"


class ProInterest(models.Model):
    """One answer to the `/pro/` questionnaire: what a visitor would pay for.

    Research data and a contact list at once. The event in PostHog makes the
    answers countable; this row is what we read back when calling someone, and
    what survives an analytics outage.

    `capabilities` holds keys from `survey.pro_interest.CAPABILITY_KEYS`. An
    empty list is a real answer -- "none of this matters to me" is as useful as
    a full sheet -- so it is a valid saved state, not a rejected submission.

    `missing_text` is the field we care about most. Creators route around gaps
    without reporting them, so what they type here is generally not visible
    anywhere else in the database.
    """

    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    email = models.EmailField()
    organisation = models.CharField(max_length=200, blank=True, default='')
    segment = models.CharField(max_length=32, blank=True, default='', db_index=True)
    capabilities = models.JSONField(default=list, blank=True)
    missing_text = models.TextField(blank=True, default='')
    budget_shape = models.CharField(max_length=32, blank=True, default='')
    # Set for a signed-in creator, null for the visitor who never registered --
    # and that visitor is precisely the answer we would otherwise never hear,
    # which is why the page has no login wall.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='pro_interests',
    )
    # When the consent box was actually ticked. Stored as a timestamp rather
    # than a boolean because "they agreed" is worth little without "when".
    consent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ('-created_at',)

    def __str__(self):
        who = self.organisation or self.email
        return f"{who} ({self.segment or 'unknown'}) at {self.created_at:%Y-%m-%d %H:%M}"


class DemoRequest(models.Model):
    """One "Request a demo" lead from `/demo/` (change request-demo-form, issue #288).

    Created by step one, which asks for nothing but an email: the lead exists --
    stored, mailed to us, counted -- the moment that address is submitted, even
    if the visitor never fills step two. Step two fills the remaining fields on
    the same row and stamps `details_at`.

    `key` is the only handle on step two. It is random and unique so a reload or
    a lost session never strands the visitor and nobody can walk the table.
    """

    TIMELINE_CHOICES = (
        ('asap', _("As soon as possible")),
        ('this_quarter', _("In the next three months")),
        ('later', _("Later this year")),
        ('exploring', _("Just exploring")),
    )

    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    key = models.UUIDField(default=uuid_module.uuid4, unique=True, editable=False)
    email = models.EmailField()
    # Which marketing surface sent the visitor (`?src=`), allow-listed in
    # survey.demo_request.SOURCES; anything else is stored as 'direct'.
    source = models.CharField(max_length=32, default='direct', db_index=True)
    name = models.CharField(max_length=200, blank=True, default='')
    organisation = models.CharField(max_length=200, blank=True, default='')
    project = models.TextField(blank=True, default='')
    timeline = models.CharField(max_length=32, choices=TIMELINE_CHOICES, blank=True, default='')
    details_at = models.DateTimeField(null=True, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='demo_requests',
    )

    class Meta:
        app_label = 'survey'
        ordering = ('-created_at',)

    def __str__(self):
        return f"{self.organisation or self.email} ({self.source}) at {self.created_at:%Y-%m-%d %H:%M}"


def import_job_key(instance, filename):
    """import_jobs/<uuid4>.zip on the PRIVATE tier: a random key, never the
    creator's filename, gone as soon as the job finishes."""
    return f'import_jobs/{uuid_module.uuid4().hex}.zip'


IMPORT_JOB_STATUS_CHOICES = (
    ('queued', 'queued'),
    ('running', 'running'),
    ('done', 'done'),
    ('failed', 'failed'),
)


class SurveyImportJob(models.Model):
    """A ZIP import in flight (change layer-memory-diet, stage 3).

    The request stores the archive and returns at once; the Celery worker
    imports it. A layer-heavy archive takes tens of seconds and holds ~100 MB
    while its GeoJSON is parsed — neither belongs in a web worker that serves
    respondents. The dashboard shows the job's state and polls it while it is
    open; the archive is removed when the job finishes, whatever the outcome."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='import_jobs')
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE, related_name='import_jobs')
    file = models.FileField(upload_to=import_job_key, storage=_private_media_storage, max_length=500, blank=True)
    original_name = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=IMPORT_JOB_STATUS_CHOICES, default='queued', db_index=True)
    survey = models.ForeignKey('SurveyHeader', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    warnings = models.JSONField(default=list, blank=True)
    error = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"import {self.original_name} ({self.status})"

    @property
    def is_open(self):
        return self.status in ('queued', 'running')

    def discard_file(self):
        """Remove the archive from storage; the row keeps the outcome."""
        if self.file:
            try:
                self.file.delete(save=False)
            except Exception:  # noqa: BLE001 — a missing object must not mask the outcome
                pass
            self.file = None




# --- Paper forms from photos (change paper-photo-entry, #495; epic #350 item 3) ---
#
# The operator sees two things: RESPONSES (one person's filled form — a
# `PaperSheet` row; the word on screen is "Copy 37" for a numbered copy, else
# "Response 4") and the PAGES photographed into them. Underneath, an UPLOAD is one
# file as received until the worker has split it, and a BATCH is the survey's
# inbox — exactly one open per survey, never shown. Images are deleted when a
# response is stored or deleted; a stored response's rows stay.


def paper_upload_key(instance, filename):
    """paper_uploads/<uuid4> on the PRIVATE tier: a random key, never the file name,
    deleted as soon as the worker has split the file into pages."""
    return f'paper_uploads/{uuid_module.uuid4().hex}'


def paper_page_key(instance, filename):
    """paper_pages/<uuid4>.jpg on the PRIVATE tier: the normalised page image."""
    return f'paper_pages/{uuid_module.uuid4().hex}.jpg'


class PaperBatch(models.Model):
    """The survey's paper inbox: one open row per canonical survey, holding the
    counters every upload, page and response numbers itself from. Not a thing the
    operator manages — `survey.paper.inbox_for(survey)` finds or makes it."""
    STATUS_OPEN = 'open'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = ((STATUS_OPEN, 'open'), (STATUS_CLOSED, 'closed'))

    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='paper_batches',
                               help_text=_('The canonical survey; each response names its version.'))
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE, related_name='paper_batches')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='paper_batches')
    status = models.CharField(max_length=8, choices=STATUS_CHOICES, default=STATUS_OPEN, db_index=True)
    # Counters handed out under select_for_update.
    next_upload_seq = models.PositiveIntegerField(default=1)
    next_page_seq = models.PositiveIntegerField(default=1)
    next_sheet_seq = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        app_label = 'survey'
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'paper inbox {self.pk} of survey {self.survey_id}'

    @property
    def is_open(self):
        return self.status == self.STATUS_OPEN

    def touch(self):
        self.last_activity_at = timezone.now()
        PaperBatch.objects.filter(pk=self.pk).update(last_activity_at=self.last_activity_at)


PAPER_UPLOAD_STATUS_CHOICES = (
    ('queued', 'queued'),
    ('split', 'split'),
    ('failed', 'failed'),
)


class PaperUpload(models.Model):
    batch = models.ForeignKey(PaperBatch, on_delete=models.CASCADE, related_name='uploads')
    seq = models.PositiveIntegerField()
    # Dropped into a response (its card, its review): the pages go there unless
    # their code names another copy. `expected_page` is what a page whose code
    # cannot be read is taken for — the operator said which page it is.
    sheet = models.ForeignKey('PaperSheet', null=True, blank=True, on_delete=models.SET_NULL, related_name='uploads')
    expected_page = models.PositiveIntegerField(null=True, blank=True)
    file = models.FileField(upload_to=paper_upload_key, storage=_private_media_storage, max_length=500, blank=True)
    original_name = models.CharField(max_length=255)
    size = models.PositiveBigIntegerField(default=0)
    is_pdf = models.BooleanField(default=False)
    status = models.CharField(max_length=8, choices=PAPER_UPLOAD_STATUS_CHOICES, default='queued', db_index=True)
    pages_count = models.PositiveIntegerField(default=0)
    error = models.CharField(max_length=200, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ['batch_id', 'seq']
        constraints = [
            models.UniqueConstraint(fields=['batch', 'seq'], name='paper_upload_seq_per_batch'),
        ]

    def __str__(self):
        return f'paper upload {self.seq} of batch {self.batch_id} ({self.status})'

    def discard_file(self):
        """Remove the original from storage; the row keeps the outcome."""
        if self.file:
            try:
                self.file.delete(save=False)
            except Exception:  # noqa: BLE001 — a missing object must not mask the outcome
                pass
            self.file = None


PAPER_PAGE_STATUS_CHOICES = (
    ('queued', 'queued'),              # saved, its code read or not; placement and reading pending
    ('recognised', 'recognised'),      # on a response, answers read
    ('unrecognised', 'unrecognised'),  # no usable code, or nowhere it may go; the operator decides
    ('failed', 'failed'),              # the provider failed for good; Retry in the list
    ('replaced', 'replaced'),          # a later photo of the same page of the same response won
)

PAPER_CODE_SOURCE_CHOICES = (
    ('', ''),
    ('qr', 'qr'),          # decoded locally from the page's QR
    ('manual', 'manual'),  # the operator said which page it is
)


class PaperPage(models.Model):
    batch = models.ForeignKey(PaperBatch, on_delete=models.CASCADE, related_name='pages')
    upload = models.ForeignKey(PaperUpload, on_delete=models.CASCADE, related_name='pages')
    sheet = models.ForeignKey('PaperSheet', null=True, blank=True, on_delete=models.SET_NULL, related_name='pages')
    seq = models.PositiveIntegerField()
    image = models.FileField(upload_to=paper_page_key, storage=_private_media_storage, max_length=500, blank=True)
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    printed_form = models.ForeignKey('PrintedForm', null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name='paper_pages')
    # The numbered copy the page belongs to (None on a form printed without numbers).
    copy = models.PositiveIntegerField(null=True, blank=True)
    page_number = models.PositiveIntegerField(null=True, blank=True)
    pages_total = models.PositiveIntegerField(null=True, blank=True)
    code_source = models.CharField(max_length=8, choices=PAPER_CODE_SOURCE_CHOICES, blank=True, default='')
    status = models.CharField(max_length=14, choices=PAPER_PAGE_STATUS_CHOICES, default='queued', db_index=True)
    # {"<question code>": {"value": ..., "confidence": 0.0-1.0, "unreadable": bool}}
    extraction = models.JSONField(default=dict, blank=True)
    # Why the page is not where the operator put it, or not on a response at all —
    # shown on the card it was dropped into and in the "not recognised" list.
    error = models.CharField(max_length=200, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    recognised_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ['batch_id', 'seq']
        constraints = [
            models.UniqueConstraint(fields=['batch', 'seq'], name='paper_page_seq_per_batch'),
        ]

    def __str__(self):
        return f'paper page {self.seq} of batch {self.batch_id} ({self.status})'

    @property
    def has_code(self):
        return self.printed_form_id is not None and self.page_number is not None

    def discard_image(self):
        if self.image:
            try:
                self.image.delete(save=False)
            except Exception:  # noqa: BLE001 — a missing object must not mask the outcome
                pass
            self.image = None


PAPER_SHEET_STATUS_CHOICES = (
    ('recognising', 'recognising'),  # a page is still being read
    ('review', 'review'),            # pages 1..N present, ready to check
    ('incomplete', 'incomplete'),    # pages missing (or none yet); still checkable
    ('entered', 'entered'),          # stored as a response
)


class PaperSheet(models.Model):
    """One person's filled paper form, on its way to becoming a response."""
    OPEN_STATUSES = ('recognising', 'review', 'incomplete')
    REVIEWABLE_STATUSES = ('review', 'incomplete')

    batch = models.ForeignKey(PaperBatch, on_delete=models.CASCADE, related_name='sheets')
    seq = models.PositiveIntegerField()
    printed_form = models.ForeignKey('PrintedForm', null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name='paper_sheets')
    # The numbered copy this response is (unique per inbox), or None: made by hand
    # ("New response") on a form without numbers, or one PDF of such a form.
    copy = models.PositiveIntegerField(null=True, blank=True)
    # One PDF of an unnumbered form is one response: the upload that made it.
    source_upload = models.ForeignKey(PaperUpload, null=True, blank=True, on_delete=models.SET_NULL,
                                      related_name='+')
    status = models.CharField(max_length=12, choices=PAPER_SHEET_STATUS_CHOICES, default='incomplete',
                              db_index=True)
    # The merge of the pages' extractions by question code, an earlier page winning.
    extraction = models.JSONField(default=dict, blank=True)
    doubtful_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='paper_sheets')
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity_at = models.DateTimeField(auto_now_add=True, db_index=True)
    entered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ['batch_id', 'seq']
        constraints = [
            models.UniqueConstraint(fields=['batch', 'seq'], name='paper_sheet_seq_per_batch'),
            models.UniqueConstraint(fields=['batch', 'copy'], condition=models.Q(copy__isnull=False),
                                    name='paper_sheet_one_per_copy'),
        ]

    def __str__(self):
        return f'paper response {self.seq} of batch {self.batch_id} ({self.status})'

    @property
    def is_open(self):
        return self.status in self.OPEN_STATUSES

    @property
    def is_reviewable(self):
        return self.status in self.REVIEWABLE_STATUSES

    @property
    def label(self):
        """What the operator calls it: the number printed on the paper, else ours."""
        from django.utils.translation import gettext as _t
        if self.copy:
            return _t('Copy %(n)s') % {'n': self.copy}
        return _t('Response %(n)s') % {'n': self.seq}

    def touch(self):
        self.last_activity_at = timezone.now()
        PaperSheet.objects.filter(pk=self.pk).update(last_activity_at=self.last_activity_at)


# ─── Map styles (change map-styles-library, #542; epic #545, ADR 0001) ───────────────────

MAP_STYLE_BASE_STREETS = 'mapbox/streets-v12'
MAPBOX_ATTRIBUTION = ('&copy; <a href="https://www.mapbox.com/about/maps/">Mapbox</a> '
                      '&copy; <a href="http://osm.org/copyright">OpenStreetMap</a>')


class MapStyle(models.Model):
    """A base map a workspace can put under its surveys.

    `organization` NULL = a system preset (Streets, Satellite, Topo, Paper A, Paper B),
    identified by `key`; a workspace style has no key and is referenced from a survey's
    basemap fields as `style:<uuid>`. The look lives in `MapStyleVersion` rows: one per
    Save, never edited once published, so a survey pinned to a version keeps the map its
    respondents saw (ADR 0001). `base` names the Mapbox style the generator builds on;
    empty means the style cannot be duplicated (Satellite is Esri imagery, Topo's layer
    ids are not the ones the generator knows).
    """
    uuid = models.UUIDField(default=uuid_module.uuid4, unique=True, editable=False)
    organization = models.ForeignKey('Organization', null=True, blank=True, on_delete=models.CASCADE,
                                     related_name='map_styles')
    key = models.CharField(max_length=20, blank=True, default='')
    name = models.CharField(max_length=120)
    base = models.CharField(max_length=80, blank=True, default='')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='+')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        constraints = [
            models.UniqueConstraint(fields=['key'], condition=Q(organization__isnull=True) & ~Q(key=''),
                                    name='map_style_preset_key_unique'),
        ]

    def __str__(self):
        return self.name

    @property
    def is_preset(self):
        return self.organization_id is None

    @property
    def basemap_key(self):
        return self.key if self.is_preset else f'{STYLE_KEY_PREFIX}{self.uuid}'

    @property
    def can_duplicate(self):
        return self.base == MAP_STYLE_BASE_STREETS

    def latest(self):
        return self.versions.order_by('-number').first()

    def latest_ready(self):
        return self.versions.filter(status=MapStyleVersion.READY).order_by('-number').first()


class MapStyleVersion(models.Model):
    """One published look of a style. `settings` is the generator's document; the
    hosted Mapbox style (`mapbox_style_id`) is created from it by a Celery task, and
    `status` follows that task. A `ready` row is immutable: a changed look is a new
    row, because a Mapbox style updated in place leaves raster tiles stale for hours
    (ADR 0001, measured 2026-11-06)."""
    MAPBOX, XYZ = 'mapbox', 'xyz'
    PROVIDER_CHOICES = ((MAPBOX, 'Mapbox style'), (XYZ, 'XYZ tiles'))
    PENDING, READY, FAILED = 'pending', 'ready', 'failed'
    STATUS_CHOICES = ((PENDING, 'Pending'), (READY, 'Ready'), (FAILED, 'Failed'))
    FROZEN_FIELDS = ('settings', 'provider', 'mapbox_style_id', 'tile_url', 'static_style')

    style = models.ForeignKey(MapStyle, on_delete=models.CASCADE, related_name='versions')
    number = models.PositiveIntegerField()
    # Declared before `settings`, which shadows django.conf.settings inside this class body.
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='+')
    created_at = models.DateTimeField(auto_now_add=True)
    settings = models.JSONField(default=dict, blank=True)
    provider = models.CharField(max_length=10, choices=PROVIDER_CHOICES, default=MAPBOX)
    # `<account>/<id>` of the hosted style (mapbox), or the tile URL template (xyz).
    mapbox_style_id = models.CharField(max_length=120, blank=True, default='')
    tile_url = models.CharField(max_length=500, blank=True, default='')
    # Style id the Static Images API renders for print; empty = `mapbox_style_id`.
    static_style = models.CharField(max_length=120, blank=True, default='')
    attribution = models.CharField(max_length=300, default=MAPBOX_ATTRIBUTION)
    max_zoom = models.PositiveSmallIntegerField(default=22)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    error = models.TextField(blank=True, default='')

    class Meta:
        app_label = 'survey'
        unique_together = ('style', 'number')
        ordering = ('style', 'number')

    def __str__(self):
        return f'{self.style} v{self.number}'

    @classmethod
    def from_db(cls, db, field_names, values):
        instance = super().from_db(db, field_names, values)
        instance._frozen_snapshot = {f: getattr(instance, f) for f in cls.FROZEN_FIELDS if f in field_names}
        instance._loaded_status = instance.status
        return instance

    def save(self, *args, **kwargs):
        if self.pk and getattr(self, '_loaded_status', None) == self.READY:
            changed = [f for f, old in getattr(self, '_frozen_snapshot', {}).items() if getattr(self, f) != old]
            if changed:
                raise ValidationError({f: _('A published map style version cannot be changed; save a new version.')
                                       for f in changed})
        super().save(*args, **kwargs)
        self._frozen_snapshot = {f: getattr(self, f) for f in self.FROZEN_FIELDS}
        self._loaded_status = self.status

    @property
    def print_style(self):
        return self.static_style or self.mapbox_style_id


# ─── Sites (change landing-core, #576; epic #348) ─────────────────────

def site_asset_key(instance, filename):
    """site_assets/<uuid4>.<ext> on the public tier: creator artwork under a random,
    non-guessable key, like `layer_asset_key` (a draft site's pictures are reachable by
    anyone holding the URL, never listable)."""
    ext = (os.path.splitext(filename)[1] or '')[:8].lower()
    return f'site_assets/{uuid_module.uuid4().hex}{ext}'


SITE_VISIBILITY_CHOICES = (
    ('public', _('Public')),
    ('unlisted', _('Unlisted')),
)


SITE_WIDTH_CHOICES = (
    ('narrow', _('Narrow')),
    ('standard', _('Standard')),
    ('wide', _('Wide')),
)


class Site(models.Model):
    """A workspace's public page for an engagement, served at /p/<slug>/.

    Owned by the workspace, not by a survey: surveys are linked many-to-many through
    `SiteSurvey`, so one survey can appear on any number of sites. The content is an
    ordered list of `SiteBlock`s whose per-kind data is validated by ONE function,
    `survey/sites.py::clean_block`. Pro (`sites`) to create, edit and publish;
    the public page never checks the plan, so a site published under Pro survives a lapse.
    """
    uuid = models.UUIDField(default=uuid_module.uuid4, unique=True, editable=False)
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE, related_name='sites')
    title = models.CharField(max_length=120)
    summary = models.CharField(max_length=300, blank=True, default='')
    cover = models.ImageField(upload_to=site_asset_key, null=True, blank=True)
    cover_alt = models.CharField(max_length=200, blank=True, default='')
    slug = models.SlugField(max_length=64, unique=True)
    language = models.CharField(max_length=10, default='en')
    # The column every block sits in (change site-width): narrow 760 px, standard 960, wide 1200.
    width = models.CharField(max_length=10, choices=SITE_WIDTH_CHOICES, default='narrow', db_default='narrow')
    # Part of the signing salt of the review link (change site-review-link); "New link" replaces it,
    # so every link handed out before stops working.
    review_salt = models.CharField(max_length=32, blank=True, default='', db_default='')
    # Translations (change site-translations, #618): the languages offered besides `language`,
    # {lang: {title, summary, cover_alt}}, and {lang: {occurrence key: source hash}} — the text a
    # translation was written against, so the Translations tab can call it outdated.
    # A template is a site kept to start others from (change site-templates): never published,
    # no survey links, listed under Templates.
    is_template = models.BooleanField(default=False, db_default=False)
    languages = models.JSONField(default=list, blank=True, db_default=[])
    translations = models.JSONField(default=dict, blank=True, db_default={})
    translation_sources = models.JSONField(default=dict, blank=True, db_default={})
    visibility = models.CharField(max_length=10, choices=SITE_VISIBILITY_CHOICES, default='public')
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='sites_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        ordering = ('-updated_at',)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('site_public', args=[self.slug])


class SiteSurvey(models.Model):
    """A survey linked to a site. Always the CANONICAL survey: draft copies and archived
    versions come and go, the canonical row is what respondents' links name."""
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='survey_links')
    survey = models.ForeignKey('SurveyHeader', on_delete=models.CASCADE, related_name='site_links')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = 'survey'
        ordering = ('order', 'id')
        constraints = [models.UniqueConstraint(fields=['site', 'survey'], name='sitesurvey_unique')]

    def __str__(self):
        return f'{self.site} ↔ {self.survey}'


SITE_BLOCK_KIND_CHOICES = (
    ('heading', _('Heading')),
    ('text', _('Text')),
    ('image', _('Image')),
    ('button', _('Button')),
    ('video', _('Video')),
    ('faq', _('FAQ')),
    ('timeline', _('Timeline')),
    ('survey', _('Survey card')),
    ('documents', _('Documents')),
    ('map', _('Map')),
    ('results', _('Results')),
    ('event', _('Event')),
    ('contacts', _('Contacts')),
    ('gallery', _('Gallery')),
    ('compare', _('Before and after')),
)


class SiteBlock(models.Model):
    """One block of a site. `data` holds the kind's fields exactly as
    `sites.clean_block` returned them; templates read nothing else. A survey card points
    at its `SiteSurvey`, so unlinking the survey removes the card (CASCADE)."""
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='blocks')
    order = models.PositiveIntegerField(default=0)
    kind = models.CharField(max_length=16, choices=SITE_BLOCK_KIND_CHOICES)
    title = models.CharField(max_length=120, blank=True, default='')
    # Whether the heading is a link in the menu at the top of the site (change site-heading-block).
    in_menu = models.BooleanField(default=True, db_default=True)
    data = models.JSONField(default=dict, blank=True)
    # {lang: {field: text}} — fields as `site_translations.block_fields` names them
    # (title, body, caption, faq:0:q, phase:1:when, person:0:role, file:<pk>, …).
    translations = models.JSONField(default=dict, blank=True, db_default={})
    image = models.ImageField(upload_to=site_asset_key, null=True, blank=True)
    site_survey = models.ForeignKey(SiteSurvey, null=True, blank=True, on_delete=models.CASCADE,
                                       related_name='cards')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'survey'
        ordering = ('order', 'id')

    def __str__(self):
        return f'{self.site} #{self.order} {self.kind}'

    @property
    def anchor(self):
        return f'b-{self.pk}'


def site_file_key(instance, filename):
    """site_files/<uuid4>.<ext> on the public tier (change landing-documents-map). The
    extension is the checked one (sites.check_document), so the served content type comes
    from it; the original name lives on the row as the title."""
    ext = (os.path.splitext(filename)[1] or '')[:8].lower()
    return f'site_files/{uuid_module.uuid4().hex}{ext}'


class SiteFile(models.Model):
    """A downloadable file of a documents block (change landing-documents-map, #577)."""
    block = models.ForeignKey(SiteBlock, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to=site_file_key, max_length=200)
    title = models.CharField(max_length=200)
    size = models.PositiveIntegerField(default=0)
    content_type = models.CharField(max_length=100, blank=True, default='')
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'survey'
        ordering = ('order', 'id')

    def __str__(self):
        return self.title

    @property
    def extension(self):
        return os.path.splitext(self.file.name)[1].lstrip('.').lower()


class EventRegistration(models.Model):
    """A resident's "I am coming" to an event block of a site (change landing-events, #579).

    The one place Mapsurvey stores a resident's name and email: for the organising workspace
    only, for this event only, deleted 30 days after it ends (`survey.tasks.purge_event_registrations`)
    or with the block. `token` is the cancel link's secret; a cancelled row keeps its seat free.
    """
    block = models.ForeignKey(SiteBlock, on_delete=models.CASCADE, related_name='registrations')
    name = models.CharField(max_length=120)
    email = models.EmailField()
    # The language the registrant read the site in: the confirmation mail uses it.
    language = models.CharField(max_length=10, blank=True, default='', db_default='')
    token = models.UUIDField(default=uuid_module.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'survey'
        ordering = ('created_at', 'id')
        indexes = [models.Index(fields=['block', 'email'], name='eventreg_block_email_idx')]

    def __str__(self):
        return f'{self.name} → {self.block_id}'

    @property
    def is_active(self):
        return self.cancelled_at is None
