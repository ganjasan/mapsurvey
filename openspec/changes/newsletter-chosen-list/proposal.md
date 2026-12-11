## Why

The free-plan limit announcement (#819) must reach the active creators of free workspaces (about 316 accounts), not every account, and must name each recipient's survey that is already above 50 responses. Recipients are asked to reply (academic / non-profit, agencies), so replies have to reach the founder, not `noreply@`. Today a campaign goes to every confirmed, subscribed account with name placeholders only, and replies go to the From address. Issue #821.

## What Changes

- `Campaign.recipients_data` (JSON): empty means every confirmed, subscribed account, as before. Otherwise `{"<user id>": {"<key>": "<text>"}}` limits the send to those users (the confirmed / active / subscribed rules still apply) and replaces `{key}` in the body with the recipient's text, HTML-escaped. A key a recipient has no value for becomes empty, and a paragraph left empty is dropped.
- `Campaign.reply_to`: sets the Reply-To header when filled.
- The admin preview and test send use the first recipient with every placeholder filled, so the fullest variant is the one checked.
- Both fields are editable in the admin; migration `newsletter 0002`.

## Capabilities

### New Capabilities
- `newsletter-campaigns`: who a campaign reaches, how it is personalised, where replies go.

## Impact

- `newsletter/models.py`, `newsletter/email_renderer.py`, `newsletter/admin.py`, migration `0002`, `newsletter/tests.py`.
- No change for existing campaigns (both fields empty).
