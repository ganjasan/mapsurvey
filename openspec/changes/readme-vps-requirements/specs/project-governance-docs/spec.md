# Spec Delta

## ADDED Requirements

### Requirement: README states minimum VPS requirements for self-hosting

`README.md` SHALL contain a section headed "Minimum VPS requirements" next to the Docker production install. The section SHALL state CPU, RAM, disk, and required software for running the Compose stack on one machine, and SHALL say that the figures are recommendations drawn from the repository rather than measured VPS benchmarks. The Docker production install SHALL link to that section.

#### Scenario: Self-hoster finds the requirements beside the Docker install

- **WHEN** `README.md` is read
- **THEN** it SHALL contain the heading "Minimum VPS requirements"
- **AND** the Docker production install SHALL link to that section
- **AND** the section SHALL name CPU, RAM, disk, Docker, and Docker Compose

### Requirement: Functional overview points at the VPS requirements

`docs/OVERVIEW.md` SHALL point its Docker quick start at the README "Minimum VPS requirements" section.

#### Scenario: Overview Docker quick start names the requirements

- **WHEN** `docs/OVERVIEW.md` is read
- **THEN** the "Run it yourself" section SHALL link to the README minimum VPS requirements
