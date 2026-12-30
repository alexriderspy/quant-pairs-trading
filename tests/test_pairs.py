import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))
from pairs import positions, profit, pull_back, trades

DAYS = pd.date_range("2020-01-01", periods=8)


def test_buys_low_and_sells_when_normal():
    z = pd.Series([0, -2.5, -1, 0.1, 0, 2.5, 1, -0.1], index=DAYS)
    assert positions(z).tolist() == [0, 1, 1, 0, 0, -1, -1, 0]


def test_no_looking_ahead():
    gap = pd.Series([0, -3, 0, 0, 0, 0, 0, 0.0], index=DAYS)
    today = pd.Series([0, 1, 0, 0, 0, 0, 0, 0], index=DAYS)      # we decide on day 2, so day 2's fall isn't ours, but day 3's rise is
    assert profit(gap, today, cost=0).tolist() == [0, 0, 3, 0, 0, 0, 0, 0]


def test_costs():
    gap = pd.Series(1.0, index=DAYS)
    position = pd.Series([0, 1, 1, 0, 0, 0, 0, 0], index=DAYS)
    assert np.isclose(profit(gap, position, cost=0.05).sum(), -0.2)      # 2 barrels in, 2 barrels out


def test_pull_back_knows_a_leash_from_a_random_walk():
    random = np.random.default_rng(0)
    steps = random.normal(size=3000)
    dog = np.zeros(3000)
    for i in range(1, 3000):
        dog[i] = 0.9 * dog[i - 1] + steps[i]
    assert pull_back(dog) < -10 and pull_back(steps.cumsum()) > -3.4


def test_trade_list():
    gap = pd.Series([0, -3, -1, 0, 0, 0, 0, 0.0], index=DAYS)
    some = trades(gap, pd.Series([0, 1, 1, 0, 0, 0, 0, 0], index=DAYS), cost=0)
    assert len(some) == 1 and some.dollars[0] == 3
