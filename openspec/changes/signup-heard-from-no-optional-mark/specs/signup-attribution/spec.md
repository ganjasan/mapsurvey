## ADDED Requirements

### Requirement: The heard-from question does not announce that it is optional
The "How did you hear about Mapsurvey?" question SHALL stay optional, but neither its label nor
its empty choice SHALL say so in any offered language; the empty choice reads "Choose an option".
The question SHALL NOT carry a required marker either.

#### Scenario: No optional mark on the form
- **WHEN** a visitor opens the registration form
- **THEN** the question's label and empty choice contain no word "optional" (in any offered
  language), and the empty choice reads "Choose an option"

#### Scenario: Still optional
- **WHEN** a visitor registers without answering the question
- **THEN** the account is created and its `SignupAttribution` row has an empty `heard_from`
