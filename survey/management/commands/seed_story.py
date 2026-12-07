"""Install or refresh one customer story from the repo (change customer-stories-showcase).

    python manage.py seed_story olney-white-squirrel-count
    python manage.py seed_story olney-white-squirrel-count [--publish | --draft]

Translations sit next to it: `story.de.json` (the text fields of `stories.TRANSLATABLE`)
and `body.de.html`; the row keeps them in `Story.translations` and the story then has a page
at /de/stories/<slug>/.

The story lives in survey/story_data/<slug>/: `story.json` (every scalar field, the
cover/card/logo file names and `images: {key: file}`), `body.html` (the body, with
pictures as `{img:key}` tokens) and `images/`. The repo is the source of truth; a
re-run overwrites what an admin edited, keeps the row's id and its first
`published_date`, and re-uploads the pictures (the public storage never overwrites
a key, so each run gets fresh names and the row is pointed at them).

Why a command and not a data migration: the story is refreshed after the October
count and whenever the City asks for a change; a migration is one-shot and would
carry the images every time.
"""
import json
from datetime import datetime
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from survey.models import Story, StoryImage

DATA_ROOT = Path(__file__).resolve().parents[2] / 'story_data'
SCALAR_FIELDS = (
    'title', 'story_type', 'place', 'sector', 'summary', 'credit', 'credit_note',
    'credit_url', 'credit_note_url',
    'cover_alt', 'cover_credit', 'facts', 'topics',
)
FILE_FIELDS = {'cover': 'cover_image', 'card_image': 'card_image', 'credit_logo': 'credit_logo'}


def story_dir(slug, source=None):
    """survey/story_data/<slug>/, or `source` when given (change story-draft-publishing: a story
    whose customer has not approved it yet is copied to the server, never pushed to the public repo)."""
    return Path(source) if source else DATA_ROOT / slug


def load_story_data(slug, source=None):
    """(meta dict, body html) for a slug, or CommandError when the directory is missing."""
    base = story_dir(slug, source)
    if not (base / 'story.json').is_file():
        raise CommandError(f"No story data at {base}.")
    meta = json.loads((base / 'story.json').read_text(encoding='utf-8'))
    body = (base / 'body.html').read_text(encoding='utf-8') if (base / 'body.html').is_file() else ''
    return meta, body


def load_translations(slug, source=None):
    """{code: fields} from `story.<code>.json` + `body.<code>.html` next to the story (change
    german-landing-and-help). A translation is installed whole or refused: a half-German page
    is worse than an English one."""
    from survey.stories import translation_problems
    base = story_dir(slug, source)
    meta = json.loads((base / 'story.json').read_text(encoding='utf-8'))
    found = {}
    for path in sorted(base.glob('story.*.json')):
        code = path.name.split('.')[1]
        data = json.loads(path.read_text(encoding='utf-8'))
        body = base / f'body.{code}.html'
        if body.is_file():
            data['body'] = body.read_text(encoding='utf-8')
        problems = translation_problems(meta, data)
        if problems:
            raise CommandError(f"{slug}: {path.name}: {'; '.join(problems)}")
        found[code] = data
    return found


def _attach(field_file, base, filename, slug):
    """Store `images/<filename>` under stories/<slug>/ and point the field at it."""
    path = base / 'images' / filename
    if not path.is_file():
        raise CommandError(f'Missing image {path.name} for {slug}.')
    with path.open('rb') as fh:
        field_file.save(f'{slug}/{path.name}', File(fh), save=False)


class Command(BaseCommand):
    help = 'Install or refresh a customer story from survey/story_data/<slug>/.'

    def add_arguments(self, parser):
        parser.add_argument('slug')
        parser.add_argument('--from', dest='source', metavar='DIR',
                            help='Read the story from DIR instead of survey/story_data/<slug>/ '
                                 '(drafts not yet approved stay out of the public repo).')
        state = parser.add_mutually_exclusive_group()
        state.add_argument('--publish', action='store_true',
                           help='Publish the story. Without it a new story is installed as a draft and a '
                                're-run keeps the current state; publish from the admin after the customer OK.')
        state.add_argument('--draft', action='store_true',
                           help='Unpublish the story (is_published=False).')

    def handle(self, *args, **opts):
        slug = opts['slug']
        meta, body = load_story_data(slug, opts.get('source'))
        base = story_dir(slug, opts.get('source'))
        translations = load_translations(slug, opts.get('source'))

        if 'topics' in meta:
            # Change story-topics: a tag only earns a link when it names a registry topic.
            from survey.topics import validate_slugs
            try:
                validate_slugs(meta['topics'])
            except ValueError as exc:
                raise CommandError(f"{slug}: {exc}")

        with transaction.atomic():
            story, created = Story.objects.get_or_create(slug=slug, defaults={'title': meta['title']})
            for name in SCALAR_FIELDS:
                if name in meta:
                    setattr(story, name, meta[name])
            story.body = body
            # Files next to the story win; a translation installed on the row alone
            # (install_story_translation) survives a refresh of the English text.
            story.translations = {**(story.translations or {}), **translations}
            if opts['publish']:
                story.is_published = True
            elif opts['draft'] or created:
                story.is_published = False
            if not story.published_date:
                stamp = meta.get('published_date')
                story.published_date = (
                    timezone.make_aware(datetime.fromisoformat(stamp)) if stamp else timezone.now())
            for key, field in FILE_FIELDS.items():
                if meta.get(key):
                    _attach(getattr(story, field), base, meta[key], slug)
            story.save()

            wanted = meta.get('images') or {}
            story.images.exclude(key__in=wanted).delete()
            for key, filename in wanted.items():
                image = StoryImage.objects.filter(story=story, key=key).first() or StoryImage(story=story, key=key)
                _attach(image.image, base, filename, slug)
                image.save()

        verb = 'installed' if created else 'refreshed'
        state = 'published' if story.is_published else 'draft'
        self.stdout.write(self.style.SUCCESS(
            f'Story {verb} ({state}): /stories/{story.slug}/ with {len(wanted)} body image(s).'))
