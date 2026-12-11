## MODIFIED Requirements

### Requirement: The branding switch is editable only with the entitlement
The survey settings control for `show_branding` SHALL be enabled for surveys of organisations whose
plan includes `unbranded` (`has("unbranded")`), and on any survey whose badge is already off (so it
can be turned back on); otherwise it SHALL be shown disabled with a one-line hint that removing the
badge is part of Pro, linking to Plan & billing, and a submitted switch-off SHALL be ignored.
Nothing SHALL be counted. A survey whose badge is off while its organisation `covers("unbranded")`
through a live grant SHALL keep rendering without the badge until the grant expires.

#### Scenario: Free creator submits show_branding=false
- **WHEN** a creator in a Free organisation submits the survey settings form with `show_branding` unchecked
- **THEN** the stored value is unchanged and the badge keeps rendering

#### Scenario: Pro creator switches it off
- **WHEN** a creator in a Pro organisation unchecks `show_branding`
- **THEN** the value is stored as false

#### Scenario: Badge switched off under a live grant
- **WHEN** a Free organisation holds a live grant with an `unbranded` row and one of its surveys has `show_branding = false`
- **THEN** the respondent page renders no badge, the switch is enabled so it can be turned back on, and after the grant expires the badge renders

#### Scenario: Turning the badge back on
- **WHEN** a creator of a Free organisation checks the switch on a survey whose badge is off
- **THEN** the value is stored as true and the switch is then disabled
