## ADDED Requirements

### Requirement: The software node lists the plans as offers
The `SoftwareApplication` node SHALL carry `offers` as a list of three `Offer` nodes built from
`survey/plans.py`, all in `USD`: **Free** with `price` `0`; **Pro** with a `priceSpecification` of
two `UnitPriceSpecification`s, `49` per month (`unitCode` `MON`) and `490` per year (`unitCode`
`ANN`); **Project** with a `priceSpecification` whose `minPrice` is `1500`. `isAccessibleForFree`
SHALL stay `true`.

#### Scenario: Three offers on a marketing page
- **WHEN** the `SoftwareApplication` node is read from `/pricing/`
- **THEN** its `offers` holds three offers named Free, Pro and Project
- **AND** the Pro offer states 49 a month and 490 a year, and the Project offer a minimum of 1500

#### Scenario: The figures follow the plans module
- **WHEN** the Pro monthly figure in `survey/plans.py` changes
- **THEN** the Pro offer in the JSON-LD changes with it, with no template edit
