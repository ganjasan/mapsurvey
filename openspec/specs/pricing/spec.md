# pricing Specification

## Purpose
What the site says the plans are and cost: the Free / Pro / Done-for-you cards from one partial,
the public `/pricing/` page, the marketing nav entry, and the same cards with the checkout on
Plan & billing (change `pricing-page`, #433).
## Requirements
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

### Requirement: Public pricing page
The site SHALL serve `/pricing/` (URL name `pricing`) to everyone, built on `base_landing.html`,
listed in `sitemap.xml`, with the plan cards, a payment FAQ and links to `/pro/` and `/services/`.
The FAQ SHALL answer how a Project is priced, what academic and non-profit work gets (Pro free
under the academic programme; Pro for non-profits at a price by agreement, from zero) and whether the free plan
is a trial. No text on the page SHALL carry the date the response limit starts.

#### Scenario: Anonymous visitor
- **WHEN** an anonymous visitor opens `/pricing/`
- **THEN** the response SHALL be 200 with the three cards
- **AND** the Free and Pro buttons SHALL lead to registration

#### Scenario: Signed-in owner or admin
- **WHEN** a signed-in owner or admin of the active organisation opens `/pricing/`
- **THEN** the Pro button SHALL link to that organisation's Plan & billing page

#### Scenario: Payment questions answered
- **WHEN** `/pricing/` is rendered
- **THEN** it SHALL say that PayPro Global is the merchant of record, that the yearly plan can be
  paid by invoice or purchase order, and that cancelling keeps every survey and response

#### Scenario: Segments answered
- **WHEN** `/pricing/` is rendered
- **THEN** it SHALL answer how a Project is priced and what academic and non-profit work gets
- **AND** it SHALL contain no "12 January"

#### Scenario: In the sitemap
- **WHEN** `sitemap.xml` is requested
- **THEN** it SHALL list `/pricing/`

### Requirement: Pricing in the marketing nav
The navbar of `base_landing.html` SHALL carry a **Pricing** item linking `/pricing/` and SHALL
NOT carry a **Pro** item.

#### Scenario: Nav item
- **WHEN** any page built on `base_landing.html` is rendered
- **THEN** the navbar SHALL link "Pricing" to `/pricing/`
- **AND** the navbar SHALL NOT link to `/pro/`

### Requirement: Plan cards on Plan & billing
The Plan & billing page SHALL render the plan cards with the organisation's current plan marked.
On Free (or a lapsed Pro) with products configured, the owner SHALL see one **Upgrade to Pro**
button posting the period selected on the card and a **Get a quote** button for the yearly plan;
other members SHALL see that only the owner can upgrade. The "Prices" link SHALL lead to
`/pricing/`. The current-plan state, the manage block and the cancellation note are unchanged.

#### Scenario: Free organisation, owner
- **WHEN** the owner of a Free organisation opens Plan & billing
- **THEN** the Free card SHALL be marked as the current plan
- **AND** the Pro card SHALL show its price and an **Upgrade to Pro** button posting `period` to
  `org_checkout`, plus **Get a quote** posting `period=yearly` and `quote=1`

#### Scenario: Yearly selected
- **WHEN** the owner selects yearly on the Pro card and presses **Upgrade to Pro**
- **THEN** the checkout SHALL start for the yearly product

#### Scenario: Pro organisation
- **WHEN** a Pro organisation's owner opens Plan & billing
- **THEN** the Pro card SHALL be marked as the current plan and SHALL carry no upgrade button

#### Scenario: Admin who is not the owner
- **WHEN** an admin of a Free organisation opens Plan & billing
- **THEN** the Pro card SHALL say that only the organisation owner can upgrade and carry no
  checkout form

