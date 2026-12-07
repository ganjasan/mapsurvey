"""Install one translation of a story that is already in the database (change german-landing-and-help).

    python manage.py install_story_translation remington-neighborhood-plan de --from DIR

For the stories whose files are not in the repo: DIR holds `story.<code>.json` (the text fields
of `stories.TRANSLATABLE`) and `body.<code>.html`. Unlike `seed_story` it needs no English
files and touches nothing but `Story.translations[<code>]` -- no pictures are re-uploaded, the
English text and the publication state stay as they are. The body may carry the published
page's picture URLs; they are turned back into `{img:key}` tokens against the story's rows.

`--remove` deletes the translation: the story then has no page in that language.
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from survey.models import Story
from survey.stories import tokenise_images, translation_problems


class Command(BaseCommand):
    help = "Install (or --remove) a translation of an existing story."

    def add_arguments(self, parser):
        parser.add_argument('slug')
        parser.add_argument('code', help='Language code, e.g. de')
        parser.add_argument('--from', dest='source', metavar='DIR',
                            help='Directory with story.<code>.json and body.<code>.html')
        parser.add_argument('--remove', action='store_true', help='Delete the translation instead.')

    def handle(self, *args, **opts):
        slug, code = opts['slug'], opts['code']
        story = Story.objects.filter(slug=slug).first()
        if story is None:
            raise CommandError(f'No story {slug!r}.')
        translations = dict(story.translations or {})
        if opts['remove']:
            translations.pop(code, None)
        else:
            if not opts['source']:
                raise CommandError('Give --from DIR (or --remove).')
            base = Path(opts['source'])
            meta_path, body_path = base / f'story.{code}.json', base / f'body.{code}.html'
            if not meta_path.is_file() or not body_path.is_file():
                raise CommandError(f'{base} needs {meta_path.name} and {body_path.name}.')
            data = json.loads(meta_path.read_text(encoding='utf-8'))
            data['body'] = tokenise_images(story, body_path.read_text(encoding='utf-8'))
            problems = translation_problems({'facts': story.facts}, data)
            if problems:
                raise CommandError(f"{slug}: {'; '.join(problems)}")
            translations[code] = data
        story.translations = translations
        story.save(update_fields=['translations'])
        verb = 'removed from' if opts['remove'] else 'installed on'
        self.stdout.write(self.style.SUCCESS(f'{code} translation {verb} /stories/{slug}/.'))
