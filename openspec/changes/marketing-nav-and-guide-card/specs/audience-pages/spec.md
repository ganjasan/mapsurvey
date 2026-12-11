## ADDED Requirements

### Requirement: Solutions is collapsed on a phone
In the burger menu of `base_landing.html` (viewport below 1100px), the Solutions entry SHALL be
centred like the other entries and collapsed: its sub-list SHALL be hidden until the Solutions
button is tapped, and a second tap SHALL hide it again. Hover and focus SHALL NOT open it in the
burger menu. The button SHALL carry `aria-expanded`, `false` until opened. On wider screens the
dropdown SHALL keep opening on hover, focus or click.

#### Scenario: Menu opened on a phone
- **WHEN** a visitor at 390px width opens the burger menu
- **THEN** "Solutions" is shown centred with its chevron, and none of the "For …" links is visible

#### Scenario: Tap opens, second tap closes
- **WHEN** the visitor taps "Solutions", then taps it again
- **THEN** the "For …" links appear and `aria-expanded` is `true`, then they disappear and `aria-expanded` is `false`
