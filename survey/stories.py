"""Customer stories (change customer-stories-showcase): body image tokens.

A story body is HTML written in the repo and carries its pictures as `{img:<key>}`
tokens instead of URLs, so the same text works on production (`media/`), on a PR
preview (`previews/mapsurvey-pr-N/media/`) and on a laptop (`/mediafiles/`). The
tokens are resolved here, against the story's `StoryImage` rows, at render time.
"""
import contextlib
import contextvars
import re

IMAGE_TOKEN = re.compile(r'\{img:([A-Za-z0-9_-]+)\}')


def image_urls(story):
    """{key: url} for every picture the story owns."""
    return {img.key: img.image.url for img in story.images.all() if img.image}


def render_body(story):
    """The story body with every `{img:key}` replaced by that picture's URL.

    An unknown key becomes an empty string — a broken picture, never a 500 on a
    public page.
    """
    urls = image_urls(story)
    return IMAGE_TOKEN.sub(lambda m: urls.get(m.group(1), ''), story.body or '')


# --- translations (change german-landing-and-help) -------------------------------------------

#: Story fields a translation may replace. Everything else -- pictures, links, topics, dates,
#: the customer's name -- is the same in every language.
TRANSLATABLE = ('title', 'summary', 'body', 'place', 'sector', 'credit_note',
                'cover_alt', 'cover_credit', 'facts')

_reading = contextvars.ContextVar('story_language', default=None)


@contextlib.contextmanager
def reading_in(code):
    """Stories loaded inside the block carry their `code` translation (`Story.from_db`).

    Set by the translated marketing routes only (`views.translated_page`, the translated
    homepages), around the view AND its render -- story querysets are evaluated by the
    template. It is NOT the active UI language: a creator whose interface is German still
    reads the English `/stories/`, and the admin always edits the English row.
    """
    token = _reading.set(code)
    try:
        yield
    finally:
        _reading.reset(token)


def reading_language():
    return _reading.get()


def apply_translation(story, code):
    """Overlay the `code` translation on a loaded story, in memory. A story without one stays
    English and is marked `lang_fallback`, so its card can say which language it is in."""
    data = (story.translations or {}).get(code)
    if not data:
        story.lang_fallback = True
        return story
    for name in TRANSLATABLE:
        if data.get(name):
            setattr(story, name, data[name])
    story.translated_into = code
    return story


def translation_problems(meta, translation):
    """Why `translation` (a `story.<code>.json` dict) cannot be installed, as strings."""
    bad = [f'unknown field {key!r}' for key in translation if key not in TRANSLATABLE]
    facts = translation.get('facts')
    if facts is not None and len(facts) != len(meta.get('facts') or []):
        bad.append('facts must have as many items as the English story')
    for name in ('title', 'body'):
        if not translation.get(name):
            bad.append(f'{name} is required')
    return bad
