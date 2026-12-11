import re
from html import unescape

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import escape, strip_tags


def render_campaign_email(campaign, user, preference, site_url=None, values=None):
    """Build an EmailMultiAlternatives for one recipient. `values` overrides the
    recipient's placeholder values (the admin test send uses the sample)."""
    if site_url is None:
        site_url = settings.NEWSLETTER_SITE_URL

    unsubscribe_url = f'{site_url}/nl/unsubscribe/{preference.unsubscribe_token}/'
    one_click_url = f'{site_url}/nl/unsubscribe/{preference.unsubscribe_token}/one-click/'
    pixel_url = f'{site_url}/nl/track/{campaign.pk}/{user.pk}/open.gif'

    body_html = _personalize(campaign.body_html, user, values if values is not None else campaign.recipient_values(user))

    context = {
        'body_html': body_html,
        'preheader': campaign.preheader,
        'unsubscribe_url': unsubscribe_url,
        'pixel_url': pixel_url,
        'physical_address': settings.NEWSLETTER_PHYSICAL_ADDRESS,
        'campaign': campaign,
        'user': user,
    }

    html_body = render_to_string('newsletter/email_campaign.html', context)
    text_body = _html_to_text(html_body)

    msg = EmailMultiAlternatives(
        subject=campaign.subject,
        body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
        reply_to=[campaign.reply_to] if campaign.reply_to else None,
        headers={
            'List-Unsubscribe': f'<{one_click_url}>, <{unsubscribe_url}>',
            'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click',
        },
    )
    msg.attach_alternative(html_body, 'text/html')
    return msg


def _personalize(text, user, values=None):
    """Replace {name}, {email}, {username} placeholders with user data, then the
    recipient's own {key} values (escaped: they may quote creator content). A
    paragraph left empty by a blank value is dropped."""
    name = user.first_name or user.username
    replacements = {
        '{name}': name,
        '{first_name}': user.first_name or '',
        '{last_name}': user.last_name or '',
        '{username}': user.username,
        '{email}': user.email,
    }
    for placeholder, value in replacements.items():
        text = text.replace(placeholder, value)
    for key, value in (values or {}).items():
        text = text.replace('{%s}' % key, escape(value))
    return re.sub(r'<p(?: [^>]*)?>\s*</p>', '', text)


def _html_to_text(html):
    """Strip HTML to plain text for the text/plain alternative: line breaks and
    paragraph ends become newlines, entities become characters."""
    text = re.sub(r'<br\s*/?>', '\n', html, flags=re.I)
    text = re.sub(r'</p>', '</p>\n\n', text, flags=re.I)
    text = unescape(strip_tags(text))
    text = re.sub(r'[ \t]+\n', '\n', text)
    text = re.sub(r'\n[ \t]+', '\n', text)
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()
