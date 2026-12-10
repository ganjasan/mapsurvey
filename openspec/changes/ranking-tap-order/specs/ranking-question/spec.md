## MODIFIED Requirements

### Requirement: A ranking question asks for a strict total order

A `ranking` question SHALL let the respondent build an order in which every item is used exactly once. The ranking SHALL start empty, with the items in a pool shuffled for each respondent. Selecting a pool item SHALL put it in the next free place; selecting a ranked item SHALL return it to the pool. When one item is left in the pool after a selection, it SHALL take the last place by itself. Selection SHALL work by touch, pointer and keyboard. The question SHALL submit values only for a complete ranking: an untouched or partial ranking SHALL submit nothing, so a required ranking blocks the respondent like any unanswered required question.

#### Scenario: The ranking starts empty

- **WHEN** a respondent opens a ranking question they have not answered
- **THEN** no item has a rank and the question submits no value

#### Scenario: Selecting items assigns places

- **WHEN** the respondent selects item C and then item A of three items
- **THEN** C is ranked 1, A is ranked 2 and the remaining item is ranked 3

#### Scenario: A ranked item can be returned

- **WHEN** the respondent selects a ranked item
- **THEN** it returns to the pool, the items below it move up one place and the question submits no value until the ranking is complete again

#### Scenario: An untouched required ranking blocks the section

- **WHEN** a required ranking question is left untouched and the respondent presses Next
- **THEN** the section is not submitted and the question shows the required note

#### Scenario: An untouched optional ranking stores nothing

- **WHEN** an optional ranking question is left untouched and the section is submitted
- **THEN** no answer is stored for that question

## ADDED Requirements

### Requirement: A ranking answered in a pop-up is restored

A ranking sub-question of a map question or of "Objects on the map" SHALL show the respondent's stored ranking when its pop-up opens again, and SHALL forget the stored ranking when the respondent empties or breaks it before the pop-up closes.

#### Scenario: Pop-up ranking round-trips

- **WHEN** a respondent ranks a sub-question in a feature's pop-up, closes it and opens it again
- **THEN** the items show in the order they were ranked

#### Scenario: Emptied pop-up ranking is forgotten

- **WHEN** a respondent opens a pop-up with a stored ranking, presses Start over and closes the pop-up
- **THEN** the feature carries no value for that sub-question
