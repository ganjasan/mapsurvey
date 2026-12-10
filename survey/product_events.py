"""Creator-lifecycle events for PostHog — the stages the admin funnel reconstructs.

Every event here is one the database can also reproduce *historically*, from a
timestamp we already store. That is the design constraint, not a coincidence: an
event we could not backfill would give the funnel a step that is empty before
today, which is exactly the discontinuity this whole change exists to avoid.
See openspec/changes/posthog-funnel-migration/design.md §1.

Two rules worth keeping in mind when adding to this file:

- `distinct_id` is always the user's primary key, matching the browser snippet in
  `survey/templates/partials/_analytics.html`. That is what makes a backfilled
  `survey_created` from March land on the same person as today's `$pageview`.
- These are *creator* events. Nothing here may describe a respondent — the
  boundary drawn in openspec/changes/posthog-internal-analytics. `survey_first_response`
  records that a survey received its first answer, never who answered.
"""

import logging

logger = logging.getLogger(__name__)

# Event names. Kept as constants because the backfill command and the forward
# emission points must agree exactly -- a typo in one produces a funnel with a
# step that silently halves.
CREATOR_REGISTERED = 'creator_registered'
CREATOR_ACTIVATED = 'creator_activated_account'
SURVEY_CREATED = 'survey_created'
SURVEY_QUESTION_ADDED = 'survey_question_added'
SURVEY_PUBLISHED = 'survey_published'
SURVEY_FIRST_RESPONSE = 'survey_first_response'

# Creator distribution / return events. Sharing is the step between "published"
# and "answered" that the funnel could not see; responses/export are the only
# returns to the product that mean anything for a project-shaped tool.
SHARE_LINK_COPIED = 'share_link_copied'
QR_SHOWN = 'qr_shown'
EMBED_COPIED = 'embed_copied'
# A paper form downloaded from the Share page (change printable-form, #489):
# server-side, the download is a navigation a browser capture would race.
FORM_PRINTED = 'form_printed'
# Paper forms from photos (change paper-photo-entry, #495): server-side, ids and
# counts only — never a page's content or a file name. The per-call cost goes
# separately through `emit_llm_generation` ($ai_generation).
PAPER_RESPONSE_CREATED = 'paper_response_created'    # survey_id, surface: new_response | stack
PAPER_PAGE_RECOGNISED = 'paper_page_recognised'      # survey_id, outcome, code_source, doubtful
PAPER_SHEET_ENTERED = 'paper_sheet_entered'          # survey_id, fields_total, fields_doubtful, fields_changed
RESPONSES_VIEWED = 'responses_viewed'
# Reports (change reports-start, #705): ids and names of choices only, never a title or a slug.
REPORT_ENTRY_SEEN = 'report_entry_seen'      # surface: reports | responses | data | survey
REPORT_CREATED = 'report_created'            # surface, start: draft | blank | copy | import, template
REPORT_REUSED = 'report_reused'              # source, report, onto (bool), blocks, unmatched
REPORT_PUBLISHED = 'report_published'        # report_id, visibility, mode
REPORT_PREVIEWED = 'report_previewed'        # browser: device = phone | desktop
REPORT_PAYWALL_SHOWN = 'report_paywall_shown'     # surface: editor | start | import
REPORT_PDF_DOWNLOADED = 'report_pdf_downloaded'   # report_id, surface: editor | page
DATA_EXPORTED = 'data_exported'

# Map layers and the study area (change map-layers-study-area): ids and choices only, never a
# layer name, a place name or a geometry. Never sent from a respondent page.
LAYER_ADDED = 'layer_added'                  # survey_id, source: upload | data | draw, surface
LAYER_PLACED = 'layer_placed'                # survey_id, layer_id, scope: all | sections, automatic
STUDY_AREA_SET = 'study_area_set'            # survey_id, source, fog, refuse_outside, surface
PUBLISH_CHECK_SHOWN = 'publish_check_shown'  # survey_id, layers, unplaced, study_area (bool)

# Team collaboration (spec survey-comment-threads). Creator events: who
# discussed what, never what was said -- no body, mentions or file names.
COMMENT_THREAD_OPENED = 'comment_thread_opened'
COMMENT_REPLY_POSTED = 'comment_reply_posted'
COMMENT_THREAD_RESOLVED = 'comment_thread_resolved'

# In-app changelog (change in-app-changelog): is anyone reading the entries.
# `shown` is sent from the browser on card render; the other two from the
# views that move the seen watermark. Every one carries `entry_id`.
CHANGELOG_CARD_SHOWN = 'changelog_card_shown'           # + tier: card | hero
# The free-plan limit announcement (change free-plan-limit-announcement, #819). `shown`
# when the modal opens on load (+ org_id, surveys_over_limit), `acknowledged` on "Got it",
# `clicked` with target (pro | academic_nonprofit | agency | help | export | details) and
# surface (modal | strip | responses). Ids only.
LIMIT_ANNOUNCEMENT_SHOWN = 'limit_announcement_shown'
LIMIT_ANNOUNCEMENT_ACKNOWLEDGED = 'limit_announcement_acknowledged'
LIMIT_ANNOUNCEMENT_CLICKED = 'limit_announcement_clicked'
CHANGELOG_CARD_DISMISSED = 'changelog_card_dismissed'   # how: got_it | close | cta | muted; + tier
# The hero's buttons (change changelog-hero): `target` is `cta` (the one call to
# action, sent by the view that also dismisses) or `help` ("How it works", browser).
# shown → clicked → dismissed-without-click per entry_id is the interest in a feature.
CHANGELOG_CARD_CLICKED = 'changelog_card_clicked'
CHANGELOG_PAGE_VIEWED = 'changelog_page_viewed'

# Editing a live survey (change edit-live-survey). Whether creators who open a
# published survey now manage to change it: safe edits saved in place, and the
# lifecycle of "unpublished changes" (the draft copy). Ids only.
LIVE_EDIT_SAVED = 'live_edit_saved'                         # kind: question | section | map
UNPUBLISHED_CHANGES_STARTED = 'unpublished_changes_started'  # then: the action that asked for it
UNPUBLISHED_CHANGES_PUBLISHED = 'unpublished_changes_published'
UNPUBLISHED_CHANGES_DISCARDED = 'unpublished_changes_discarded'
STRUCTURE_GATE_SHOWN = 'structure_gate_shown'               # browser: the prompt opened

# Ways to start (change first-survey-onboarding). `survey_created` says WHERE
# the survey was made (`surface`) and where its map came from (`map_source`);
# the agent event WAS the demand signal for the MCP server (#306); the button
# went with change mcp-server, the name stays for the historical rows.
AGENT_ACCESS_REQUESTED = 'agent_access_requested'
# The MCP server (change mcp-server, #306): one event per tools/call with the
# tool name, the outcome (`ok` or the error code), the token id and kind --
# never the arguments and never a survey id.
MCP_TOOL_CALLED = 'mcp_tool_called'
# The agent page (change agent-onboarding): which assistant creators pick, whether
# they get connected and go on to the first prompt. Client slugs and outcomes only
# -- never the goal or the prompt they typed. All but the last are sent from the
# browser (`survey_start_agent.js`); `requested` is the free-text name of an
# assistant that cannot connect yet, truncated to 40 characters.
AGENT_CLIENT_CHOSEN = 'agent_client_chosen'
AGENT_INSTALL_CLICKED = 'agent_install_clicked'
AGENT_CONNECTED = 'agent_connected'
AGENT_PROMPT_OPENED = 'agent_prompt_opened'
AGENT_CLIENT_REQUESTED = 'agent_client_requested'

# Personal API tokens (change auth-core, #379). Properties are scopes, audiences
# and the expiry choice -- never the label (free text) and never the value.
API_TOKEN_CREATED = 'api_token_created'
API_TOKEN_REVOKED = 'api_token_revoked'
API_TOKEN_FIRST_USE = 'api_token_first_use'   # once per token, when last_used_at leaves null
# OAuth grants (change oauth-server, #313): application id, scopes, audiences,
# whether the consent page was skipped by memory -- never the client name.
OAUTH_APP_CONNECTED = 'oauth_app_connected'
OAUTH_APP_DISCONNECTED = 'oauth_app_disconnected'
# Workspace invitations (change invite-landing-journey, #512): organisation id,
# role and the surface the acceptance came through (link | register | sign_in |
# confirm) -- never the address, never the token.
INVITATION_ACCEPTED = 'invitation_accepted'
SURFACE_START_BLANK = 'start_blank'     # one-click form on /editor/surveys/start/
SURFACE_CREATE_PAGE = 'create_page'     # either action of /editor/surveys/new/
MAP_SOURCE_CREATOR = 'creator'          # the creator framed the create-page map
MAP_SOURCE_BRIEF = 'brief'              # the AI task geocoded a place in the brief

CREATOR_FUNNEL_EVENTS = (
    CREATOR_REGISTERED,
    CREATOR_ACTIVATED,
    SURVEY_CREATED,
    SURVEY_QUESTION_ADDED,
    SURVEY_PUBLISHED,
    SURVEY_FIRST_RESPONSE,
)

# The AI-drafting sub-funnel, which sits *inside* the step between activation and
# `survey_created`. Same backfill constraint as above -- each one names the
# `AIGenerationEvent` field a historical reconstruction reads its timestamp from:
#
#   ai_draft_requested -> created_at      (brief accepted, task enqueued)
#   ai_draft_finished  -> the row's terminal state (outcome recorded)
#   ai_draft_opened    -> redirected_at   (creator was still there when it landed)
#
# `ai_draft_opened` is a separate event rather than a `waited` property on
# `ai_draft_finished` because at finish time nobody knows yet: `redirected_at` is
# written later, by the status endpoint. The gap between a successful finish and
# an open is the abandonment measure.
AI_DRAFT_REQUESTED = 'ai_draft_requested'
AI_DRAFT_FINISHED = 'ai_draft_finished'
AI_DRAFT_OPENED = 'ai_draft_opened'

AI_DRAFT_EVENTS = (
    AI_DRAFT_REQUESTED,
    AI_DRAFT_FINISHED,
    AI_DRAFT_OPENED,
)

# How a survey came into being. Historical events are all `manual` by definition,
# which is the baseline the AI generator gets measured against.
CREATION_MANUAL = 'manual'
CREATION_AI = 'ai'

# Whether an event's timestamp is the real moment or a reconstruction.
# `survey_published` has no publish-transition timestamp before this change, so
# backfilled rows use survey creation as a proxy (see funnel.py:_published_first_created).
# Insights that care about timing can exclude the approximate half instead of
# silently averaging two different things.
SOURCE_LIVE = 'live'
SOURCE_BACKFILL = 'backfill'
SOURCE_BACKFILL_PROXY = 'backfill_proxy'


def creation_method_for(survey_id):
    """`ai` if the generator produced this survey, `manual` otherwise.

    A lookup, not a stored column: `SurveyHeader` has no origin field, and adding
    one would mean a migration plus a backfill for a fact `AIGenerationEvent`
    already records. Called on publish and on a survey's first response — both
    rare enough that one indexed existence check does not matter.

    Carrying the method on the later events is what turns "do AI drafts get
    published more often?" into a breakdown instead of a join back to
    `survey_created` through `survey_id`.
    """
    if survey_id is None:
        return CREATION_MANUAL
    from .models import AIGenerationEvent

    is_ai = AIGenerationEvent.objects.filter(created_survey_id=survey_id).exists()
    return CREATION_AI if is_ai else CREATION_MANUAL


def llm_trace_id(event_pk):
    """The trace id shared by a generation's $ai_generation and $ai_feedback.

    Derived from the row pk so both sides — the worker emitting the generation
    and the editor page emitting the creator's verdict — can reconstruct it
    without passing anything extra around. Stays within PostHog's documented
    character set for $ai_trace_id.
    """
    return 'survey-draft-%s' % event_pk


def emit_llm_generation(event, trace_id=None, extra=None):
    """One PostHog LLM-analytics event per finished attempt-set. Never raises.

    `$ai_span_name` is the event's kind (`survey_draft`, `paper_page`);
    `trace_id` defaults to the draft's own, and a paper call
    passes `paper-response-<id>` so a response's pages roll up to one trace on the
    LLM Analytics dashboard. `extra` is a few ids (survey, response, page number)
    — never content, see below.

    This is what puts the generator on PostHog's LLM Analytics dashboards —
    cost, latency, error rate — next to the funnel's own ai_draft_finished,
    which stays untouched as the product-metrics view of the same fact.

    NEVER content. The brief is the creator's project description and the draft
    is their survey; neither is ours to ship to an analytics vendor. That also
    excludes error_detail: provider messages have quoted fragments of model
    output before, and model output can quote the brief.

    $ai_output_tokens folds reasoning in because Gemini bills thinking at the
    output rate — the folded number is what makes PostHog's computed cost equal
    the actual invoice (acceptance check: the 2026-08-17 batch, 12,669 in /
    15,430 out+think, must price out to ≈$0.067). The split is preserved in
    thinking_tokens for anyone asking how much of the spend was reasoning.
    """
    if event.user_id is None:
        return
    try:
        import posthog

        if posthog.disabled:
            return
        properties = {
            '$ai_trace_id': trace_id or llm_trace_id(event.pk),
            '$ai_span_name': event.kind or 'survey_draft',
        }
        properties.update(extra or {})
        if event.provider:
            properties['$ai_provider'] = event.provider
        if event.model:
            properties['$ai_model'] = event.model
        if event.input_tokens is not None:
            properties['$ai_input_tokens'] = event.input_tokens
        if event.output_tokens is not None:
            properties['$ai_output_tokens'] = (
                event.output_tokens + (event.thinking_tokens or 0)
            )
        if event.thinking_tokens is not None:
            properties['thinking_tokens'] = event.thinking_tokens
        if event.latency_ms is not None:
            properties['$ai_latency'] = event.latency_ms / 1000.0
        if event.attempts is not None:
            properties['attempts'] = event.attempts
        if event.outcome != 'success':
            properties['$ai_is_error'] = True
            # The slug only — see the docstring for why never error_detail.
            properties['$ai_error'] = event.outcome
        posthog.capture(
            '$ai_generation',
            distinct_id=str(event.user_id),
            properties=properties,
        )
    except Exception:
        logger.warning('posthog: failed to emit $ai_generation', exc_info=True)


def emit(event, user_id, properties=None, timestamp=None):
    """Send one creator-lifecycle event. Never raises.

    Silent no-op when PostHog is unconfigured (`posthog.disabled`, set in
    `survey.apps.SurveyConfig`), which is the case in tests and local
    development. Analytics that can break a request is worse than no analytics --
    the same rule the Celery error reporter follows.
    """
    if user_id is None:
        return
    try:
        import posthog

        if posthog.disabled:
            return
        props = {'timestamp_source': SOURCE_LIVE}
        props.update(properties or {})
        posthog.capture(
            event,
            distinct_id=str(user_id),
            properties=props,
            timestamp=timestamp,
        )
    except Exception:
        logger.warning('posthog: failed to emit %s', event, exc_info=True)


FIRST_TOUCH_PROPERTIES = (
    'first_source_bucket', 'first_referrer_host', 'first_utm_source',
    'first_utm_medium', 'first_utm_campaign', 'first_landing_path',
)


def first_touch_properties(attribution):
    """PostHog person properties for a SignupAttribution row.

    The raw referrer URL stays home: a host is enough for a breakdown and a URL
    can carry a search query. Empty strings are sent as empty strings on purpose
    -- `$set_once` with a missing key would let a later write fill it.
    """
    from urllib.parse import urlparse

    host = ''
    if attribution.raw_referrer:
        try:
            host = (urlparse(attribution.raw_referrer).hostname or '').lower()
            if host.startswith('www.'):
                host = host[4:]
        except Exception:
            host = ''
    return {
        'first_source_bucket': attribution.source_bucket or 'direct',
        'first_referrer_host': host,
        'first_utm_source': attribution.utm_source or '',
        'first_utm_medium': attribution.utm_medium or '',
        'first_utm_campaign': attribution.utm_campaign or '',
        'first_landing_path': getattr(attribution, 'landing_path', '') or '',
        # Self-reported (change signup-heard-from, #810): the slug only. The
        # `other` detail is free text that can name a person; it stays home.
        'heard_from': getattr(attribution, 'heard_from', '') or '',
    }


def set_person_properties(user_id, properties):
    """Set current-state person properties for a creator. Never raises.

    `posthog.set`, so a later value overwrites -- the right semantics for a
    preference the creator can change, unlike the `$set_once` first touch.
    Silent no-op when PostHog is unconfigured, like `emit`.
    """
    if user_id is None or not properties:
        return
    try:
        import posthog

        if posthog.disabled:
            return
        posthog.set(distinct_id=str(user_id), properties=dict(properties))
    except Exception:
        logger.warning('posthog: failed to set person properties', exc_info=True)
