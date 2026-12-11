## MODIFIED Requirements

### Requirement: Three plan cards from one partial
The site SHALL describe its plans with ONE template, `partials/_plan_cards.html`, rendering three
cards in this order: **Free**, **Pro** and **Done for you**. It SHALL be the only template in
`survey/templates` and `billing/templates` that states the Pro price. The Free card SHALL list,
after its hand-written bullets, the labels of the registry features on the free plan; the Pro card
SHALL list "Everything in Free", every response of every survey, and the labels of the registry
features only the Pro plan has. No card SHALL mention a trial.

#### Scenario: Cards and figures
- **WHEN** the partial is rendered
- **THEN** the Free card SHALL show `$0`
- **AND** the Pro card SHALL show `$49` a month and `$490` a year, per workspace
- **AND** the Done-for-you card SHALL show no figure and say it is quoted after a call

#### Scenario: Bullets follow the registry
- **WHEN** the partial is rendered
- **THEN** the Free card lists "REST API, MCP server and personal access tokens" and "Reports: tell what a survey found, as a page, a PDF or an embed"
- **AND** the Pro card lists the `unbranded` and `pro_help` labels and not the `api` label

#### Scenario: The figure lives in one template
- **WHEN** the templates are read from disk
- **THEN** `$49` SHALL appear in `partials/_plan_cards.html` and in no other template under
  `survey/templates` or `billing/templates`

#### Scenario: Monthly or yearly
- **WHEN** the visitor switches the period from monthly to yearly
- **THEN** the Pro card SHALL show the yearly figure instead of the monthly one, without JavaScript

#### Scenario: Done for you leads to a call
- **WHEN** the Done-for-you card is rendered
- **THEN** its button SHALL link to `/demo/` with `src=pricing` on public pages and `src=billing`
  on Plan & billing
- **AND** it SHALL link to `/services/`

#### Scenario: Readable on a phone
- **WHEN** the viewport is 360px wide
- **THEN** the cards SHALL stack in one column without horizontal scrolling
