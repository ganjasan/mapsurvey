## MODIFIED Requirements

### Requirement: Uploads respect the workspace's limits
Uploads SHALL be refused above 50 MB or 100,000 features on every plan, with a message naming the
limit.

#### Scenario: A large file on Free
- **WHEN** a Free workspace uploads a 12 MB file with 8,000 features
- **THEN** the upload is accepted

#### Scenario: Too large on any plan
- **WHEN** a workspace uploads a 60 MB file
- **THEN** the upload is refused before any job runs and the message names the 50 MB limit
