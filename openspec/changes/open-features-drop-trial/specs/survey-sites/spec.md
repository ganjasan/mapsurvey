## MODIFIED Requirements

### Requirement: Sites are a Pro feature that survives a lapse
Creating, editing and publishing a site SHALL need the `sites` feature, which every plan includes;
nothing SHALL be counted. A request from a workspace whose plan lacks it SHALL get the
feature-required page with status 403. Unpublishing SHALL always be allowed. A published site SHALL
stay online whatever the plan.

#### Scenario: Free workspace creates a site
- **WHEN** an editor of a Free workspace posts to create a site
- **THEN** the site exists and no grant or counter is written

#### Scenario: A published page never checks the plan
- **WHEN** a published site's workspace is on any plan
- **THEN** `/p/<slug>/` renders it
