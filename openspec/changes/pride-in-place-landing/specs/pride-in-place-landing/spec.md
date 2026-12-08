## ADDED Requirements

### Requirement: Pride in Place page renders the programme contract
The page `/pride-in-place/` SHALL be a landing in the `seo_landings` registry and SHALL contain, in this order: a hero whose H1 names Pride in Place, a plan-form section (`id="plan-form"`) with a table mapping the engagement questions of the Pride in Place plan to Mapsurvey features and links to the MHCLG guidance on gov.uk, a reach section (`id="broad"`), a priorities section (`id="priorities"`), an evidence section (`id="evidence"`), an engagement-partners section (`id="partners"`), a timeline (`id="timeline"`), the shared pricing section, a data-and-access section (`id="data"`), the "From the field" block and the FAQ.

#### Scenario: Page renders
- **WHEN** `/pride-in-place/` is rendered
- **THEN** it returns 200 with an H1 containing "Pride in Place", the section ids in the order above, a table naming "Number of people consulted", "paper survey" and "participatory budgeting", at least one link to `www.gov.uk`, and the pricing section

#### Scenario: Registry drives sitemap and robots
- **WHEN** `/sitemap.xml` and `/robots.txt` are fetched
- **THEN** the sitemap lists `/pride-in-place/` and robots carries `Allow: /pride-in-place/`

### Requirement: Pro features are marked
Every feature on the page that the plan cards list under Pro (paper forms, entering responses for others, budgets on the map, reports) SHALL carry a visible "Pro" mark or be described as part of Pro.

#### Scenario: Pro marks present
- **WHEN** the page is rendered
- **THEN** the paper-form card and the report card each carry a Pro mark, and the budget section says budgets on the map are part of Pro

### Requirement: Data and hosting claims stay true
The page SHALL state that the hosted service runs in the United States, SHALL offer self-hosting for UK data residency, and SHALL state that Mapsurvey is not certified against WCAG, ISO 27001 or Cyber Essentials. It SHALL NOT claim UK or EU hosting or GDPR compliance, SHALL NOT name a competitor, and SHALL carry no currency figure other than Mapsurvey's own.

#### Scenario: Honest data section
- **WHEN** the page is rendered
- **THEN** it contains "United States" and "not certified", and contains none of "UK hosted", "UK-hosted", "EU hosted", "EU-hosted", "GDPR compliant", "Go Vocal", "Citizen Space", "Commonplace"

### Requirement: FAQ answers the Board's questions
The registry FAQ of `pride_in_place` SHALL contain questions on whether a Neighbourhood Board can use Mapsurvey, whether it covers the engagement evidence MHCLG asks for, whether it can be paid for from Pride in Place funding, how to reach residents who will not answer online, results by village or age group, voting on how the money is spent, and respondent accounts.

#### Scenario: FAQ questions
- **WHEN** the registry FAQ is read
- **THEN** it contains questions mentioning "Neighbourhood Board", "evidence", "funding", "online survey", "village", "money" and "account"

### Requirement: Calls and stories are attributed to the page
The page's call-to-action links SHALL carry `utm_source=pride_in_place`, its call request link SHALL open `/demo/?src=pride_in_place`, and `/demo/` SHALL keep that source. The story topic `pride-in-place` SHALL resolve to the page.

#### Scenario: Demo source kept
- **WHEN** `/demo/?src=pride_in_place` is opened
- **THEN** the form carries the source `pride_in_place`, not the default

#### Scenario: Tagged story appears on the page
- **WHEN** a published story has topics `["pride-in-place"]` and `/pride-in-place/` is rendered
- **THEN** the story's title appears inside the `id="from-the-field"` block
