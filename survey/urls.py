from django.urls import path, re_path
from django.views.generic import RedirectView

from data import views as data_views
from reports import views as report_views

from . import views
from . import editor_views
from . import agent_views
from . import editor_group_views
from . import layer_object_views
from . import map_style_views
from . import study_area_views
from . import map_style_editor_views
from . import map_style_io_views
from . import comment_views
from . import analytics_views
from . import operator_entry_views
from . import paper_views
from . import share_views
from survey.print import views as print_views
from . import translation_views
from . import org_views
from reports import editor_views as public_results_editor
from . import abuse_review_views
from . import site_views
from . import site_translation_views
from . import demo_request_views
from . import blog_views

urlpatterns = [
    path('', views.index, name='index'),
    # Translated homepages (survey.marketing_locales.py; changes ru-landing-hreflang,
    # german-landing-and-help). One route each, not i18n_patterns: the editor's
    # language must never come from the URL.
    path('ru/', views.index_ru, name='index_ru'),
    path('de/', views.index_de, name='index_de'),
    # Every other German marketing page: /de/<english path> (survey/marketing_locales.py).
    path('de/<path:rest>', views.translated_page, {'code': 'de'}, name='translated_page_de'),
    path('editor/', views.editor, name='editor'),
    path('editor/export/<uuid:survey_uuid>/', views.export_survey, name='export_survey'),
    path('editor/import/', views.import_survey, name='import_survey'),
    path('editor/import/jobs/', views.editor_import_jobs, name='editor_import_jobs'),
    path('editor/import/jobs/<int:job_id>/dismiss/', views.editor_import_job_dismiss, name='editor_import_job_dismiss'),
    path('editor/delete/<uuid:survey_uuid>/', views.delete_survey, name='delete_survey'),
    path('editor/restore/<uuid:survey_uuid>/', views.restore_survey_view, name='restore_survey'),
    path('editor/purge/<uuid:survey_uuid>/', views.purge_survey_view, name='purge_survey'),
    path('internal/purge-trash/', views.internal_purge_trash, name='internal_purge_trash'),

    # Organization management
    path('org/new/', org_views.org_create, name='org_create'),
    path('org/switch/', org_views.switch_org, name='org_switch'),
    re_path(r'^org/(?P<slug>[-.\w]+)/settings/$', org_views.org_settings, name='org_settings'),
    re_path(r'^org/(?P<slug>[-.\w]+)/members/$', org_views.org_members, name='org_members'),
    # The map style library (change map-styles-library, #542).
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/$', map_style_views.org_map_styles, name='org_map_styles'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/duplicate/$',
            map_style_views.org_map_style_duplicate, name='org_map_style_duplicate'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/rename/$',
            map_style_views.org_map_style_rename, name='org_map_style_rename'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/delete/$',
            map_style_views.org_map_style_delete, name='org_map_style_delete'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/retry/$',
            map_style_views.org_map_style_retry, name='org_map_style_retry'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/new/$', map_style_views.org_map_style_new, name='org_map_style_new'),
    # Export and import (change map-styles-import-export, #544).
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/import/$',
            map_style_io_views.org_map_style_import, name='org_map_style_import'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/export\.json$',
            map_style_io_views.org_map_style_export, name='org_map_style_export'),
    # The style editor (change map-styles-editor, #543).
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/edit/$',
            map_style_editor_views.org_map_style_edit, name='org_map_style_edit'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/preview\.json$',
            map_style_editor_views.org_map_style_preview, name='org_map_style_preview'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/save/$',
            map_style_editor_views.org_map_style_save, name='org_map_style_save'),
    re_path(r'^org/(?P<slug>[-.\w]+)/map-styles/(?P<uuid>[0-9a-f-]{36})/status\.json$',
            map_style_editor_views.org_map_style_status, name='org_map_style_status'),
    re_path(r'^org/(?P<slug>[-.\w]+)/members/(?P<user_id>\d+)/role/$', org_views.org_change_role, name='org_change_role'),
    re_path(r'^org/(?P<slug>[-.\w]+)/members/(?P<user_id>\d+)/remove/$', org_views.org_remove_member, name='org_remove_member'),
    re_path(r'^org/(?P<slug>[-.\w]+)/invite/$', org_views.org_send_invitation, name='org_send_invitation'),
    path('invitations/<uuid:token>/accept/', org_views.accept_invitation, name='accept_invitation'),

    # Creator UI language. Deliberately NOT inside any i18n_patterns block: the
    # creator's language comes from their stored preference, never from the URL,
    # and editor URLs must stay stable.
    path('editor/language/', editor_views.set_creator_language, name='set_creator_language'),

    # In-app changelog (change in-app-changelog): the page marks everything seen on GET.
    path('editor/whats-new/', editor_views.whats_new_page, name='whats_new'),
    path('editor/whats-new/seen/', editor_views.whats_new_seen, name='whats_new_seen'),
    path('editor/whats-new/cards/', editor_views.whats_new_cards, name='whats_new_cards'),

    # Ways to start (change first-survey-onboarding): the start page, the
    # one-click blank survey, and the old agent URL (now API & connections).
    path('editor/surveys/start/', editor_views.editor_survey_start, name='editor_survey_start'),
    # Use your AI assistant (change agent-onboarding, #312): the page, the poll
    # that notices a new MCP connection, and "Tell us which".
    path('editor/surveys/start/agent/', agent_views.editor_survey_start_agent, name='editor_survey_start_agent'),
    path('editor/surveys/start/agent/status/', agent_views.editor_survey_start_agent_status,
         name='editor_survey_start_agent_status'),
    path('editor/surveys/start/agent/request/', agent_views.editor_survey_start_agent_request,
         name='editor_survey_start_agent_request'),
    path('editor/surveys/new/blank/', editor_views.editor_survey_create_blank, name='editor_survey_create_blank'),
    path('editor/account/', editor_views.editor_account_preferences, name='editor_account_preferences'),
    path('editor/account/mcp/', editor_views.editor_account_mcp, name='editor_account_mcp'),

    # WYSIWYG survey editor
    path('editor/surveys/new/', editor_views.editor_survey_create, name='editor_survey_create'),
    path('editor/surveys/new/place-boundary/', study_area_views.editor_place_boundary,
         name='editor_place_boundary'),
    path('editor/generation/<int:event_id>/', editor_views.editor_generation_status, name='editor_generation_status'),
    path('editor/abuse-review/<str:token>/', abuse_review_views.abuse_review, name='abuse_review'),
    path('editor/surveys/<uuid:survey_uuid>/', editor_views.editor_survey_detail, name='editor_survey_detail'),
    path('editor/surveys/<uuid:survey_uuid>/settings/', editor_views.editor_survey_settings, name='editor_survey_settings'),
    path('editor/surveys/<uuid:survey_uuid>/settings-panel/', editor_views.editor_survey_settings_panel, name='editor_survey_settings_panel'),
    path('editor/surveys/<uuid:survey_uuid>/rename/', editor_views.editor_survey_rename, name='editor_survey_rename'),
    path('editor/surveys/<uuid:survey_uuid>/thanks-panel/', editor_views.editor_survey_thanks_panel, name='editor_survey_thanks_panel'),
    path('editor/surveys/<uuid:survey_uuid>/thanks-preview/', editor_views.editor_survey_thanks_preview, name='editor_survey_thanks_preview'),
    path('editor/surveys/<uuid:survey_uuid>/thanks-image/', editor_views.editor_survey_thanks_image, name='editor_survey_thanks_image'),
    path('editor/surveys/<uuid:survey_uuid>/settings/map-position/', editor_views.editor_survey_map_position, name='editor_survey_map_position'),
    path('editor/surveys/<uuid:survey_uuid>/layers/', editor_views.editor_survey_layer_create, name='editor_survey_layer_create'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/', editor_views.editor_survey_layer_update, name='editor_survey_layer_update'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/delete/', editor_views.editor_survey_layer_delete, name='editor_survey_layer_delete'),
    path('editor/surveys/<uuid:survey_uuid>/tags/', editor_views.editor_survey_tags, name='editor_survey_tags'),
    path('editor/surveys/<uuid:survey_uuid>/layers/link/', editor_views.editor_survey_layer_link, name='editor_survey_layer_link'),
    path('editor/surveys/<uuid:survey_uuid>/layers/link/<int:link_id>/unlink/', editor_views.editor_survey_layer_unlink, name='editor_survey_layer_unlink'),
    path('editor/surveys/<uuid:survey_uuid>/layers/link/<int:link_id>/fields/', editor_views.editor_survey_layer_link_fields, name='editor_survey_layer_link_fields'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/style-summary/', editor_views.editor_survey_layer_style_summary, name='editor_survey_layer_style_summary'),
    # Where layers show (change map-layers-study-area): placements, written by the Map card and Settings.
    path('editor/surveys/<uuid:survey_uuid>/layers/place/reorder/', editor_views.editor_layer_place_reorder, name='editor_layer_place_reorder'),
    path('editor/surveys/<uuid:survey_uuid>/publish/map-check/', editor_views.editor_publish_map_check, name='editor_publish_map_check'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/place/', editor_views.editor_layer_place, name='editor_layer_place'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/place/section/', editor_views.editor_layer_place_section, name='editor_layer_place_section'),
    # The study area (change map-layers-study-area, spec survey-study-area).
    path('editor/surveys/<uuid:survey_uuid>/study-area/', study_area_views.editor_study_area, name='editor_study_area'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/lookup/', study_area_views.editor_study_area_lookup, name='editor_study_area_lookup'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/candidate/', study_area_views.editor_study_area_candidate, name='editor_study_area_candidate'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/save/', study_area_views.editor_study_area_save, name='editor_study_area_save'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/settings/', study_area_views.editor_study_area_settings, name='editor_study_area_settings'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/clear/', study_area_views.editor_study_area_clear, name='editor_study_area_clear'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/section-mode/', study_area_views.editor_study_area_section_mode, name='editor_study_area_section_mode'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/upload/', study_area_views.editor_study_area_upload, name='editor_study_area_upload'),
    path('editor/surveys/<uuid:survey_uuid>/study-area/from-layer/', study_area_views.editor_study_area_from_layer, name='editor_study_area_from_layer'),
    # Object editor (overlay-features): one page per layer + its JSON endpoints.
    path('editor/surveys/<uuid:survey_uuid>/layers/new/', layer_object_views.layer_create_empty, name='editor_layer_create_empty'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/edit/', layer_object_views.layer_editor, name='editor_layer_objects'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/', layer_object_views.objects_collection, name='editor_layer_objects_collection'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/bulk/', layer_object_views.objects_bulk, name='editor_layer_objects_bulk'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/<str:key>/', layer_object_views.object_detail, name='editor_layer_object'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/<str:key>/geometry/', layer_object_views.object_geometry, name='editor_layer_object_geometry'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/<str:key>/answers/', layer_object_views.object_answer_count, name='editor_layer_object_answers'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/<str:key>/assets/', layer_object_views.asset_create, name='editor_layer_asset_create'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/<str:key>/assets/reorder/', layer_object_views.assets_reorder, name='editor_layer_assets_reorder'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/objects/<str:key>/assets/<int:asset_id>/', layer_object_views.asset_detail, name='editor_layer_asset'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/import/geojson/', layer_object_views.import_geojson, name='editor_layer_import_geojson'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/import/csv/', layer_object_views.import_csv, name='editor_layer_import_csv'),
    path('editor/surveys/<uuid:survey_uuid>/layers/<int:layer_id>/import/photos/', layer_object_views.import_photos, name='editor_layer_import_photos'),
    path('editor/surveys/<uuid:survey_uuid>/sections/new/', editor_views.editor_section_create, name='editor_section_create'),
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/', editor_views.editor_section_detail, name='editor_section_detail'),
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/delete/', editor_views.editor_section_delete, name='editor_section_delete'),
    path('editor/surveys/<uuid:survey_uuid>/sections/reorder/', editor_views.editor_sections_reorder, name='editor_sections_reorder'),
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/questions/new/', editor_views.editor_question_create, name='editor_question_create'),
    path('editor/surveys/<uuid:survey_uuid>/questions/<int:question_id>/edit/', editor_views.editor_question_edit, name='editor_question_edit'),
    path('editor/surveys/<uuid:survey_uuid>/questions/<int:question_id>/preview/', editor_views.editor_question_preview, name='editor_question_preview'),
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/question-preview/', editor_views.editor_question_preview_live, name='editor_question_preview_live'),
    path('editor/surveys/<uuid:survey_uuid>/questions/<int:question_id>/delete/', editor_views.editor_question_delete, name='editor_question_delete'),
    path('editor/surveys/<uuid:survey_uuid>/questions/<int:question_id>/share/', editor_views.editor_question_share, name='editor_question_share'),
    path('editor/surveys/<uuid:survey_uuid>/questions/reorder/', editor_views.editor_questions_reorder, name='editor_questions_reorder'),
    path('editor/surveys/<uuid:survey_uuid>/questions/<int:parent_id>/subquestions/new/', editor_views.editor_subquestion_create, name='editor_subquestion_create'),
    # Question groups (change question-groups, #340)
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/groups/new/', editor_group_views.editor_group_create, name='editor_group_create'),
    path('editor/surveys/<uuid:survey_uuid>/groups/<int:group_id>/edit/', editor_group_views.editor_group_edit, name='editor_group_edit'),
    path('editor/surveys/<uuid:survey_uuid>/groups/<int:group_id>/delete/', editor_group_views.editor_group_delete, name='editor_group_delete'),
    path('editor/surveys/<uuid:survey_uuid>/groups/<int:group_id>/preview/', editor_group_views.editor_group_preview_live, name='editor_group_preview_live'),
    path('editor/surveys/<uuid:survey_uuid>/items/reorder/', editor_group_views.editor_items_reorder, name='editor_items_reorder'),
    path('editor/surveys/<uuid:survey_uuid>/questions/<int:question_id>/move/', editor_group_views.editor_question_move, name='editor_question_move'),
    # Duplicate / paste (issue #16)
    path('editor/surveys/<uuid:survey_uuid>/questions/<int:question_id>/duplicate/', editor_views.editor_question_duplicate, name='editor_question_duplicate'),
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/duplicate/', editor_views.editor_section_duplicate, name='editor_section_duplicate'),
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/paste-question/', editor_views.editor_question_paste, name='editor_question_paste'),
    path('editor/surveys/<uuid:survey_uuid>/paste-section/', editor_views.editor_section_paste, name='editor_section_paste'),
    path('editor/surveys/<uuid:survey_uuid>/sections/<int:section_id>/map/', editor_views.editor_section_map_picker, name='editor_section_map_picker'),
    path('editor/surveys/<uuid:survey_uuid>/preview/<str:section_name>/', editor_views.editor_section_preview, name='editor_section_preview'),
    path('editor/surveys/<uuid:survey_uuid>/transition/', editor_views.editor_survey_transition, name='editor_survey_transition'),
    path('editor/surveys/<uuid:survey_uuid>/visibility/', editor_views.editor_survey_visibility, name='editor_survey_visibility'),
    path('editor/surveys/<uuid:survey_uuid>/password/', editor_views.editor_survey_password, name='editor_survey_password'),
    path('editor/surveys/<uuid:survey_uuid>/create-draft/', editor_views.editor_create_draft, name='editor_create_draft'),
    path('editor/surveys/<uuid:survey_uuid>/restore-version/', editor_views.editor_restore_version, name='editor_restore_version'),
    path('editor/surveys/<uuid:survey_uuid>/duplicate/', editor_views.editor_survey_duplicate, name='editor_survey_duplicate'),
    path('editor/surveys/<uuid:survey_uuid>/publish-draft/', editor_views.editor_publish_draft, name='editor_publish_draft'),
    path('editor/surveys/<uuid:survey_uuid>/discard-draft/', editor_views.editor_discard_draft, name='editor_discard_draft'),
    path('editor/surveys/<uuid:survey_uuid>/check-compatibility/', editor_views.editor_check_compatibility, name='editor_check_compatibility'),
    # Translations tab (change translation-table)
    path('editor/surveys/<uuid:survey_uuid>/translations/', translation_views.translations_page, name='editor_survey_translations'),
    path('editor/surveys/<uuid:survey_uuid>/translations/save/', translation_views.translation_save, name='editor_survey_translation_save'),
    path('editor/surveys/<uuid:survey_uuid>/translations/export/', translation_views.translations_export, name='editor_survey_translations_export'),
    path('editor/surveys/<uuid:survey_uuid>/translations/import/', translation_views.translations_import, name='editor_survey_translations_import'),
    path('editor/surveys/<uuid:survey_uuid>/translations/add-language/', translation_views.translation_add_language, name='editor_survey_translation_add_language'),
    # Analytics
    path('editor/surveys/<uuid:survey_uuid>/analytics/', analytics_views.analytics_dashboard, name='editor_survey_analytics'),
    # Operator entry form (change operator-entry, #355): Pro, editor role and up.
    path('editor/surveys/<uuid:survey_uuid>/responses/enter/', operator_entry_views.entry_header, name='operator_entry_header'),
    path('editor/surveys/<uuid:survey_uuid>/responses/enter/<int:session_id>/saved/', operator_entry_views.entry_saved, name='operator_entry_saved'),
    path('editor/surveys/<uuid:survey_uuid>/responses/enter/<int:session_id>/<str:section_name>/', operator_entry_views.entry_section, name='operator_entry_section'),
    # Paper forms from photos (change paper-photo-entry, #495): batches, uploads, sheets.
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/', paper_views.paper_home, name='paper_home'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/list/', paper_views.paper_home_list, name='paper_home_list'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/new/', paper_views.paper_new, name='paper_new'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/next/', paper_views.paper_check_next, name='paper_check_next'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/upload/', paper_views.paper_upload, name='paper_upload'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/r/<int:sheet_id>/', paper_views.paper_response, name='paper_response'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/r/<int:sheet_id>/slots/', paper_views.paper_response_slots, name='paper_response_slots'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/r/<int:sheet_id>/check/', paper_views.paper_response_check, name='paper_response_check'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/r/<int:sheet_id>/delete/', paper_views.paper_response_delete, name='paper_response_delete'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/r/<int:sheet_id>/notes/dismiss/', paper_views.paper_response_dismiss_notes, name='paper_response_dismiss_notes'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/r/<int:sheet_id>/pages/<int:number>/', paper_views.paper_response_page, name='paper_response_page'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/r/<int:sheet_id>/pages/<int:number>/status/', paper_views.paper_response_page_status, name='paper_response_page_status'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/pages/<int:page_id>/image/', paper_views.paper_page_image, name='paper_page_image'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/pages/<int:page_id>/remove/', paper_views.paper_page_remove, name='paper_page_remove'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/pages/<int:page_id>/restore/', paper_views.paper_page_restore, name='paper_page_restore'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/pages/<int:page_id>/dismiss/', paper_views.paper_page_dismiss, name='paper_page_dismiss'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/pages/<int:page_id>/assign/', paper_views.paper_page_assign, name='paper_page_assign'),
    path('editor/surveys/<uuid:survey_uuid>/responses/paper/pages/<int:page_id>/retry/', paper_views.paper_page_retry, name='paper_page_retry'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/questions/<int:question_id>/text/', analytics_views.analytics_text_answers, name='analytics_text_answers'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/sessions/<int:session_id>/', analytics_views.analytics_session_detail, name='analytics_session_detail'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/table/', analytics_views.analytics_table, name='analytics_table'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/views/', analytics_views.analytics_view_save, name='analytics_view_save'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/views/<int:view_id>/delete/', analytics_views.analytics_view_delete, name='analytics_view_delete'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/sessions/<int:session_id>/tags/', analytics_views.analytics_session_update_tags, name='analytics_session_update_tags'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/sessions/<int:session_id>/answers/<int:question_id>/edit/', analytics_views.analytics_answer_edit, name='analytics_answer_edit'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/sessions/<int:session_id>/status/', analytics_views.analytics_session_set_status, name='analytics_set_status'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/sessions/<int:session_id>/trash/', analytics_views.analytics_session_trash, name='analytics_session_trash'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/sessions/<int:session_id>/restore/', analytics_views.analytics_session_restore, name='analytics_session_restore'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/sessions/<int:session_id>/delete/', analytics_views.analytics_session_hard_delete, name='analytics_session_hard_delete'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/bulk/status/', analytics_views.analytics_bulk_set_status, name='analytics_bulk_set_status'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/bulk/trash/', analytics_views.analytics_bulk_trash, name='analytics_bulk_trash'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/bulk/restore/', analytics_views.analytics_bulk_restore, name='analytics_bulk_restore'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/bulk/delete/', analytics_views.analytics_bulk_hard_delete, name='analytics_bulk_hard_delete'),
    # Shared map moderation (spec shared-map-moderation)
    path('editor/surveys/<uuid:survey_uuid>/analytics/layers/<int:layer_id>/objects/<str:key>/status/', analytics_views.analytics_object_status, name='analytics_object_status'),
    path('editor/surveys/<uuid:survey_uuid>/analytics/comments/<int:answer_id>/hidden/', analytics_views.analytics_comment_hidden, name='analytics_comment_hidden'),

    # Comment threads (spec survey-comment-threads): one drawer, four anchors.
    path('editor/surveys/<uuid:survey_uuid>/comments/', comment_views.threads_panel, name='editor_comment_threads'),
    path('editor/surveys/<uuid:survey_uuid>/comments/counts/', comment_views.thread_counts, name='editor_comment_counts'),
    path('editor/surveys/<uuid:survey_uuid>/comments/new/', comment_views.thread_create, name='editor_comment_thread_create'),
    path('editor/surveys/<uuid:survey_uuid>/comments/<int:thread_id>/reply/', comment_views.comment_reply, name='editor_comment_reply'),
    path('editor/surveys/<uuid:survey_uuid>/comments/<int:thread_id>/resolve/', comment_views.thread_resolve, name='editor_comment_resolve'),
    path('editor/surveys/<uuid:survey_uuid>/comments/<int:thread_id>/reopen/', comment_views.thread_reopen, name='editor_comment_reopen'),
    path('editor/surveys/<uuid:survey_uuid>/comments/<int:thread_id>/comments/<int:comment_id>/delete/', comment_views.comment_delete, name='editor_comment_delete'),
    path('editor/surveys/<uuid:survey_uuid>/comments/<int:thread_id>/comments/<int:comment_id>/edit/', comment_views.comment_edit, name='editor_comment_edit'),
    path('editor/surveys/<uuid:survey_uuid>/comments/<int:thread_id>/comments/<int:comment_id>/attachments/<int:attachment_id>/', comment_views.attachment_download, name='editor_comment_attachment'),

    # Public results page configuration
    path('editor/surveys/<uuid:survey_uuid>/public-results/', public_results_editor.public_results_config, name='editor_survey_public_results'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/preview/', public_results_editor.public_results_preview, name='editor_public_results_preview'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/settings/', public_results_editor.public_results_save_settings, name='editor_public_results_save'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/blocks/add/', public_results_editor.public_results_block_add, name='editor_public_results_block_add'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/blocks/library/', public_results_editor.public_results_library, name='editor_public_results_library'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/blocks/<int:block_id>/edit/', public_results_editor.public_results_block_edit, name='editor_public_results_block_edit'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/blocks/<int:block_id>/delete/', public_results_editor.public_results_block_delete, name='editor_public_results_block_delete'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/blocks/<int:block_id>/quotes/', public_results_editor.public_results_block_quotes, name='editor_public_results_block_quotes'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/blocks/reorder/', public_results_editor.public_results_blocks_reorder, name='editor_public_results_blocks_reorder'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/set-published/', public_results_editor.public_results_set_published, name='editor_public_results_set_published'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/freeze/', public_results_editor.public_results_freeze, name='editor_public_results_freeze'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/checks/', public_results_editor.public_results_checks, name='editor_public_results_checks'),
    path('editor/surveys/<uuid:survey_uuid>/public-results/unfreeze/', public_results_editor.public_results_unfreeze, name='editor_public_results_unfreeze'),

    # Share & tracking links
    path('editor/surveys/<uuid:survey_uuid>/share/', share_views.share_page, name='editor_survey_share'),
    path('editor/surveys/<uuid:survey_uuid>/share/<int:link_id>/delete/', share_views.share_link_delete, name='editor_survey_share_delete'),
    path('editor/surveys/<uuid:survey_uuid>/share/embed/', share_views.embed_settings, name='editor_survey_embed_settings'),
    # Printable paper form (change printable-form, #489).
    path('editor/surveys/<uuid:survey_uuid>/print/form/', print_views.print_form, name='editor_survey_print_form'),

    path('editor/surveys/<uuid:survey_uuid>/collaborators/', editor_views.editor_survey_collaborators, name='editor_survey_collaborators'),
    path('editor/surveys/<uuid:survey_uuid>/collaborators/add/', editor_views.editor_collaborator_add, name='editor_collaborator_add'),
    path('editor/surveys/<uuid:survey_uuid>/collaborators/<int:collaborator_id>/role/', editor_views.editor_collaborator_change_role, name='editor_collaborator_change_role'),
    path('editor/surveys/<uuid:survey_uuid>/collaborators/<int:collaborator_id>/remove/', editor_views.editor_collaborator_remove, name='editor_collaborator_remove'),

    path('trust/', views.trust_page, name='trust_page'),
    path('terms/', views.terms_page, name='terms_page'),
    # One source of truth for privacy: the Trust page. 301 so links and search
    # engines settle on /trust/ (not listed in sitemap.xml).
    path('privacy/', RedirectView.as_view(pattern_name='trust_page', permanent=True), name='privacy_redirect'),
    path('surveys/track/event/', analytics_views.analytics_track_event, name='track_event'),
    # The listing that used to live here rendered every SurveyHeader in the
    # database -- every organization's surveys, drafts and private ones included --
    # to anyone, unauthenticated. The landing page at `/` lists the public set
    # correctly, so this redirects there rather than 404ing: the URL was in
    # sitemap.xml and allowed in robots.txt, so it may be indexed.
    path('surveys/', RedirectView.as_view(url='/', permanent=True), name='survey_list'),
    path('surveys/<str:survey_slug>/', views.survey_header, name='survey'),
    path('surveys/<str:survey_slug>/language/', views.survey_language_select, name='survey_language_select'),
    path('surveys/<str:survey_slug>/password/', views.survey_password_gate, name='survey_password_gate'),
    path('surveys/<str:survey_slug>/thanks/', views.survey_thanks, name='survey_thanks'),
    path('surveys/<str:survey_slug>/report/', abuse_review_views.survey_report, name='survey_report'),
    # Before the <section_name> catch-all, or 'upload' would resolve as a section.
    path('surveys/<str:survey_slug>/upload/', views.survey_upload, name='survey_upload'),
    path('surveys/<str:survey_slug>/layers/<int:layer_id>.geojson', views.survey_layer_geojson, name='survey_layer_geojson'),
    path('surveys/<str:survey_slug>/study-area.geojson', study_area_views.survey_study_area_geojson, name='survey_study_area_geojson'),
    path('surveys/<str:survey_slug>/layers/<int:layer_id>/objects/<str:key>/', views.survey_layer_object, name='survey_layer_object'),
    path('surveys/<str:survey_slug>/<str:section_name>/', views.survey_section, name='section'),
    path('surveys/<str:survey_slug>/download', views.download_data, name='download_data'),
    path('stories/', views.stories_index, name='stories_index'),
    path('stories/<slug:slug>/', views.story_detail, name='story_detail'),
    # Blog and public changelog (change public-blog-and-changelog, #647). feed.xml before <slug>.
    path('blog/', blog_views.blog_index, name='blog_index'),
    path('blog/feed.xml', blog_views.blog_feed, name='blog_feed'),
    path('blog/<slug:slug>/', blog_views.blog_post, name='blog_post'),
    path('changelog/', blog_views.changelog_public, name='changelog_public'),
    path('changelog/feed.xml', blog_views.changelog_feed, name='changelog_feed'),
    path('for-educators/', views.for_educators, name='for_educators'),
    path('for-planners/', views.for_planners, name='for_planners'),
    path('for-researchers/', views.for_researchers, name='for_researchers'),
    path('for-government/', views.for_government, name='for_government'),
    path('services/', views.services, name='services'),
    path('pricing/', views.pricing, name='pricing'),
    path('pro/', views.pro_early_access, name='pro_early_access'),
    # "Request a demo" (change request-demo-form): step one is an email only, step two the details.
    path('demo/', demo_request_views.demo_request, name='demo_request'),
    path('demo/done/', demo_request_views.demo_request_done, name='demo_request_done'),
    path('demo/<uuid:key>/', demo_request_views.demo_request_details, name='demo_request_details'),
    path('community-engagement-platform/', views.community_engagement_platform, name='community_engagement_platform'),
    path('public-consultation-software/', views.public_consultation_software, name='public_consultation_software'),
    path('civic-engagement/', views.civic_engagement, name='civic_engagement'),
    path('citizen-engagement-platform/', views.citizen_engagement_platform, name='citizen_engagement_platform'),
    path('participatory-budgeting/', views.participatory_budgeting, name='participatory_budgeting'),
    path('for-consultants/', views.for_consultants, name='for_consultants'),
    path('participatory-mapping-tools/', views.participatory_mapping_tools, name='participatory_mapping_tools'),
    path('alternatives/', views.alternatives_index, name='alternatives_index'),
    path('alternatives/maptionnaire/', views.maptionnaire_alternative, name='maptionnaire_alternative'),
    path('alternatives/social-pinpoint/', views.social_pinpoint_alternative, name='social_pinpoint_alternative'),
    path('alternatives/metroquest/', views.metroquest_alternative, name='metroquest_alternative'),
    path('alternatives/senf/', views.senf_alternative, name='senf_alternative'),
    path('alternatives/engagementhq/', views.engagementhq_alternative, name='engagementhq_alternative'),
    path('alternatives/commonplace/', views.commonplace_alternative, name='commonplace_alternative'),
    path('alternatives/citizen-space/', views.citizen_space_alternative, name='citizen_space_alternative'),
    path('r/<slug:slug>/', views.public_results, name='public_results'),
    path('r/<slug:slug>/pdf/', report_views.report_page_pdf, name='report_page_pdf'),
    path('r/<slug:slug>/block/<int:block_id>/', report_views.report_block, name='report_block'),
    path('r/<slug:slug>/block/<int:block_id>/data.csv', report_views.report_block_csv, name='report_block_csv'),
    # Sites (change landing-core, #576): the public page and its report form.
    path('p/<slug:slug>/', site_views.site_public, name='site_public'),
    path('p/<slug:slug>/report/', abuse_review_views.site_report, name='site_report'),
    path('p/<slug:slug>/blocks/<int:block_id>/dataset.geojson', site_views.site_block_dataset,
         name='site_block_dataset'),
    path('p/<slug:slug>/events/<int:block_id>/register/', site_views.site_event_register,
         name='site_event_register'),
    path('p/events/cancel/<uuid:token>/', site_views.site_event_cancel, name='site_event_cancel'),
    path('editor/sites/<uuid:uuid>/events/<int:block_id>/', site_views.editor_site_attendees,
         name='editor_site_attendees'),
    path('editor/sites/<uuid:uuid>/events/<int:block_id>/remove/', site_views.editor_site_attendees_remove,
         name='editor_site_attendees_remove'),
    # The builder (`editor_site*` names light the sidebar row).
    path('editor/sites/', site_views.editor_sites, name='editor_sites'),
    # The Data catalogue (change data-catalogue, epic #676; `editor_data*` names light the sidebar row).
    path('editor/data/', data_views.catalogue, name='editor_data'),
    # Reports (change reports-object, epic #712; `editor_reports*` names light the sidebar row).
    path('editor/reports/', report_views.report_list, name='editor_reports'),
    # The report's own editor (change reports-story, #704): the same views a survey's Public
    # results tab reaches, addressed by the report.
    path('editor/reports/new/', public_results_editor.report_create, name='editor_report_create'),
    path('editor/reports/start/', report_views.report_start, name='editor_report_start'),
    path('editor/reports/import/', report_views.report_import, name='editor_report_import'),
    path('editor/reports/<uuid:report_uuid>/', public_results_editor.report_config, name='editor_report'),
    path('editor/reports/<uuid:report_uuid>/preview/', public_results_editor.report_preview, name='editor_report_preview'),
    path('editor/reports/<uuid:report_uuid>/settings/', public_results_editor.report_save_settings, name='editor_report_save'),
    path('editor/reports/<uuid:report_uuid>/blocks/add/', public_results_editor.report_block_add, name='editor_report_block_add'),
    path('editor/reports/<uuid:report_uuid>/blocks/library/', public_results_editor.report_library, name='editor_report_library'),
    path('editor/reports/<uuid:report_uuid>/home-survey/', public_results_editor.report_home, name='editor_report_home'),
    path('editor/reports/<uuid:report_uuid>/blocks/<int:block_id>/edit/', public_results_editor.report_block_edit, name='editor_report_block_edit'),
    path('editor/reports/<uuid:report_uuid>/blocks/<int:block_id>/delete/', public_results_editor.report_block_delete, name='editor_report_block_delete'),
    path('editor/reports/<uuid:report_uuid>/blocks/<int:block_id>/quotes/', public_results_editor.report_block_quotes, name='editor_report_block_quotes'),
    path('editor/reports/<uuid:report_uuid>/blocks/reorder/', public_results_editor.report_blocks_reorder, name='editor_report_blocks_reorder'),
    path('editor/reports/<uuid:report_uuid>/set-published/', public_results_editor.report_set_published, name='editor_report_set_published'),
    path('editor/reports/<uuid:report_uuid>/freeze/', public_results_editor.report_freeze, name='editor_report_freeze'),
    path('editor/reports/<uuid:report_uuid>/checks/', public_results_editor.report_checks, name='editor_report_checks'),
    path('editor/reports/<uuid:report_uuid>/unfreeze/', public_results_editor.report_unfreeze, name='editor_report_unfreeze'),
    path('editor/reports/<uuid:report_uuid>/export/', report_views.report_export, name='editor_report_export'),
    path('editor/reports/<uuid:report_uuid>/pdf/', report_views.report_pdf, name='editor_report_pdf'),
    path('editor/reports/<uuid:report_uuid>/blocks/<int:block_id>/file.<str:kind>', report_views.report_block_file, name='editor_report_block_file'),
    path('editor/reports/<uuid:report_uuid>/delete/', report_views.report_delete, name='editor_report_delete'),
    path('editor/data/upload/', data_views.upload, name='editor_data_upload'),
    path('editor/data/jobs/', data_views.jobs, name='editor_data_jobs'),
    path('editor/data/jobs/<int:job_id>/dismiss/', data_views.dismiss, name='editor_data_job_dismiss'),
    path('editor/data/<int:dataset_id>/', data_views.dataset, name='editor_data_dataset'),
    path('editor/data/<int:dataset_id>/download/', data_views.download, name='editor_data_download'),
    path('editor/data/<int:dataset_id>/views/<int:view_id>/', data_views.view_preview, name='editor_data_view'),
    path('editor/data/<int:dataset_id>/delete/', data_views.delete, name='editor_data_delete'),
    path('editor/sites/new/', site_views.editor_site_create, name='editor_site_create'),
    path('editor/sites/<uuid:uuid>/', site_views.editor_site, name='editor_site'),
    path('editor/sites/<uuid:uuid>/duplicate/', site_views.editor_site_duplicate, name='editor_site_duplicate'),
    path('editor/sites/<uuid:uuid>/save-template/', site_views.editor_site_save_template, name='editor_site_save_template'),
    path('editor/sites/<uuid:uuid>/review-link/', site_views.editor_site_review_link, name='editor_site_review_link'),
    path('editor/sites/<uuid:uuid>/translations/', site_translation_views.editor_site_translations,
         name='editor_site_translations'),
    path('editor/sites/<uuid:uuid>/translations/save/', site_translation_views.editor_site_translation_save,
         name='editor_site_translation_save'),
    path('editor/sites/<uuid:uuid>/translations/export/', site_translation_views.editor_site_translations_export,
         name='editor_site_translations_export'),
    path('editor/sites/<uuid:uuid>/translations/import/', site_translation_views.editor_site_translations_import,
         name='editor_site_translations_import'),
    path('editor/sites/<uuid:uuid>/translations/language/', site_translation_views.editor_site_translation_add_language,
         name='editor_site_translation_add_language'),
    path('editor/sites/<uuid:uuid>/translations/language/remove/',
         site_translation_views.editor_site_translation_remove_language, name='editor_site_translation_remove_language'),
    path('editor/sites/<uuid:uuid>/settings/', site_views.editor_site_settings,
         name='editor_site_settings'),
    path('editor/sites/<uuid:uuid>/surveys/link/', site_views.editor_site_survey_link,
         name='editor_site_survey_link'),
    path('editor/sites/<uuid:uuid>/surveys/<int:link_id>/unlink/', site_views.editor_site_survey_unlink,
         name='editor_site_survey_unlink'),
    path('editor/sites/<uuid:uuid>/blocks/add/', site_views.editor_site_block_add,
         name='editor_site_block_add'),
    path('editor/sites/<uuid:uuid>/blocks/order/', site_views.editor_site_blocks_reorder,
         name='editor_site_blocks_reorder'),
    path('editor/sites/<uuid:uuid>/blocks/<int:block_id>/', site_views.editor_site_block_edit,
         name='editor_site_block_edit'),
    path('editor/sites/<uuid:uuid>/blocks/<int:block_id>/delete/', site_views.editor_site_block_delete,
         name='editor_site_block_delete'),
    path('editor/sites/<uuid:uuid>/blocks/<int:block_id>/duplicate/', site_views.editor_site_block_duplicate,
         name='editor_site_block_duplicate'),
    path('editor/sites/<uuid:uuid>/publish/', site_views.editor_site_publish, name='editor_site_publish'),
    path('editor/sites/<uuid:uuid>/delete/', site_views.editor_site_delete, name='editor_site_delete'),
    path('editor/sites/<uuid:uuid>/qr/', site_views.editor_site_qr, name='editor_site_qr'),
    # Embedding (change embed-surveys): oEmbed provider and the unhashed helper script.
    path('oembed/', views.oembed, name='oembed'),
    path('embed.js', views.embed_js, name='embed_js'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap_xml'),
]
