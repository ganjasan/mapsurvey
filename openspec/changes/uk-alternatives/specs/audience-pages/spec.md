## ADDED Requirements

### Requirement: Parish and town council block
`/for-government/` SHALL carry a block addressed to parish and town councils (`id="parish-councils"`): a single map survey on the free plan or one flat Pro price, without procurement or a licence per project, and a link to a published story of a UK community or parish council when one is published.

#### Scenario: Block renders
- **WHEN** `/for-government/` is rendered
- **THEN** it contains `id="parish-councils"`, the words "parish" and "town council", and a link to `/pro/` or the pricing section
