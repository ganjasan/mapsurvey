"""The plan prices, defined once (change ai-readability, #837).

The plan cards (`partials/_plan_cards.html`, through `{% plan_price %}`), the `SoftwareApplication`
JSON-LD (`survey/brand.py`), `/llms.txt` and `/pricing.md` (`survey/llms.py`) all read these
numbers, so changing a price is one edit here. Pro's figures are the ones on file with PayPro
Global (`PPG_PRODUCTS`); change both together. The free plan's response limit is
`settings.FREE_RESPONSE_LIMIT`.
"""

CURRENCY = "USD"

FREE = 0
PRO_MONTHLY = 49
PRO_YEARLY = 490
PROJECT_FROM = 1500

FIGURES = {
    "free": FREE,
    "pro_monthly": PRO_MONTHLY,
    "pro_yearly": PRO_YEARLY,
    "project_from": PROJECT_FROM,
}


def usd(amount):
    """`1500` -> `"$1,500"`: the way every Mapsurvey surface writes a price."""
    return f"${amount:,}"
