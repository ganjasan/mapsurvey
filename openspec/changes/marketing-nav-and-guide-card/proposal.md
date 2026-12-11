## Why

The owner looked at the live site on a phone right after #828 (2026-12-11):

- **Solutions is stuck open.** In the burger menu, Solutions is always expanded, its six links push the rest of the menu down, and tapping it does nothing (#830). Since the dropdown was added in July, the mobile media query has flattened it into an always-open sub-list. "Solutions" is also off-centre, because the button sits left inside a centred list item.
- **The pricing hero repeats the cards.** The owner asked to drop the paragraph under the `/pricing/` heading.
- **The market guide earns a homepage spot.** `/participatory-mapping-tools/` works well, and the owner wants it on the homepage as its own card.

## What Changes

- **Solutions in the burger menu** (below 1100px):
  - It is centred like the other entries and collapsed by default.
  - A tap opens it, a second tap closes it, and the chevron shows the state.
  - Hover and focus no longer open it on touch screens.
  - The button carries `aria-expanded`.
  - Desktop behaviour is unchanged.
- **`/pricing/`**: the hero is the heading alone.
- **Homepage**: a full-width card under the four audience cards in "Who it's for" links to `/participatory-mapping-tools/`. The card reads "Choosing a tool? Participatory mapping tools, compared", with a line counting the tools from the vendor registry and "Open the comparison". German and Russian strings are included.

## Capabilities

### Modified Capabilities

- `audience-pages`: the Solutions entry on a phone.
- `market-guide-hub`: the homepage links the guide.

## Impact

No models, no migrations. `landing.css`, `base_landing.html`, `landing.html`, `pricing.html` and
`views._render_home` (`guide_vendor_count`).
