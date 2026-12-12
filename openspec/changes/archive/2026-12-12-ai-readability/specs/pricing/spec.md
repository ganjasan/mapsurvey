## MODIFIED Requirements

### Requirement: Three plan cards from one partial
The site SHALL describe its plans with ONE template, `partials/_plan_cards.html`, rendering three
cards in this order: **Free**, **Pro** and **Project**. The price figures SHALL be defined once, in
`survey/plans.py`, and rendered into the partial by a template tag; no template in
`survey/templates` or `billing/templates` SHALL state a price figure itself. The Free card SHALL NOT
list features: it SHALL say in a short text who it is for and what it achieves (win the project:
show the client a live engagement before the contract is signed), state its terms in one line
(every feature, no limit on surveys or members, the first 50 responses of each survey to see and
export, no date), and offer to send a tender or RFP for a free demo, linking to
`/demo/?src=tender`. The Pro card SHALL list "Everything in Free", every response of every survey, and the labels
of the registry features only the Pro plan has. The Project card SHALL say what the project
includes (the proposal built from the tender, the engagement run together, the final report, the
workspace and its data handed to the client) and SHALL offer no checkout. No card SHALL mention a
trial or a date. On public pages the Project card SHALL be the featured one; on Plan & billing the
Pro card SHALL be.

#### Scenario: Cards and figures
- **WHEN** the partial is rendered
- **THEN** the Free card SHALL show `$0`
- **AND** the Pro card SHALL show `$49` a month and `$490` a year, per workspace
- **AND** the Project card SHALL show "from" `$1,500` per project

#### Scenario: Free is a pitch, not a feature list
- **WHEN** the partial is rendered
- **THEN** the Free card carries no feature list and no registry label, says "Win the project." and states the 50-response limit
- **AND** it offers "Send your tender" linking to `/demo/?src=tender`

#### Scenario: Pro bullets follow the registry
- **WHEN** the partial is rendered
- **THEN** the Pro card lists the `unbranded` label and not the `api` label

#### Scenario: No date on the cards
- **WHEN** the partial is rendered
- **THEN** no card contains "January" or "2027"

#### Scenario: The figures live in one module
- **WHEN** the templates under `survey/templates` and `billing/templates` are read from disk
- **THEN** none of them contains `$49` or `$1,500`
- **AND** `survey/plans.py` defines the Pro monthly, Pro yearly and Project figures

#### Scenario: Monthly or yearly
- **WHEN** the visitor switches the period from monthly to yearly
- **THEN** the Pro card SHALL show the yearly figure instead of the monthly one, without JavaScript

#### Scenario: Project leads to a conversation
- **WHEN** the Project card is rendered
- **THEN** its button SHALL say "Talk to us" and link to `/demo/` with `src=pricing` on public
  pages and `src=billing` on Plan & billing
- **AND** it SHALL link to `/services/`
- **AND** it SHALL contain no checkout form

#### Scenario: Featured card
- **WHEN** the partial is rendered on a public page
- **THEN** the Project card carries the featured class and the Pro card does not
- **AND** on Plan & billing the Pro card carries it and the Project card does not

#### Scenario: Readable on a phone
- **WHEN** the viewport is 360px wide
- **THEN** the cards SHALL stack in one column without horizontal scrolling
