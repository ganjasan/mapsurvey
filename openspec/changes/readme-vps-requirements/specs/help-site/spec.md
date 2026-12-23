# Spec Delta

## ADDED Requirements

### Requirement: Self-host FAQ points at README VPS requirements

The FAQ answer to "Can we self-host Mapsurvey?" SHALL keep pointing at the README installation steps and SHALL also mention the README minimum VPS requirements. The German FAQ SHALL carry the same pointer.

#### Scenario: English self-host FAQ names the requirements

- **WHEN** `help/src/content/docs/faq.md` is read
- **THEN** the self-host answer SHALL mention the README minimum VPS requirements

#### Scenario: German self-host FAQ names the requirements

- **WHEN** `help/src/content/docs/de/faq.md` is read
- **THEN** the self-host answer SHALL mention the README minimum VPS requirements
