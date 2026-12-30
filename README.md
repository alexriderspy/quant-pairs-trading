# Pairs trading: American oil against European oil

Two prices on a leash. When the gap between them gets strange, the rule buys the cheap one and sells the expensive one, and waits.

- `get_data.py` downloads daily prices from the US Energy Information Administration (public domain)
- `pairs.py` the z-score, the rule, the profit with costs, and a Dickey-Fuller test written from scratch
- `run.py` every version, every period
- `tests/` unit tests

## Run it

    pip install -r requirements.txt
    python get_data.py
    python run.py
    python -m pytest tests

## Results (dollars for one barrel, 5 cents of cost for each barrel traded)

| | 1987 to 2010 | biggest fall, Aug 2010 to 2015 | 2016 to 2026 |
|---|---|---|---|
| fixed average (1987 to 2005) | 309.8, won 91 of 91 | -30.9 | 21.2 |
| average of the last 250 days | 217.1, won 79 of 79 | -25.0 | 170.3 |
| the same, with a monthly leash test | 210.6, won 72 of 72 | -14.9 | 140.8 |
| the same, but one day late | 84.1, won 49 of 72 | -16.2 | 44.6 |

The fixed rule never lost a trade because it only closes when it wins. Trade 92 stayed open from August 2010 to January 2015 and was 29 dollars down on the way.

These are spot prices, you can't trade them directly. This is a learning project and not investment advice.
