"""Two prices that belong together. Is the gap between them stable, and can a simple rule trade it?"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data"


def load(name):
    table = pd.read_excel(DATA / f"{name}.xls", sheet_name="Data 1", skiprows=2, engine="calamine")
    return pd.Series(table.iloc[:, 1].values, index=pd.to_datetime(table.iloc[:, 0]), name=name).dropna()


def load_pair(a="wti", b="brent"):
    return pd.concat([load(a), load(b)], axis=1).dropna()        # only the days when both have a price


def pull_back(gap):
    """The Dickey-Fuller test. When the gap is too wide today, does it shrink tomorrow? Below about -3 means yes."""
    gap = np.asarray(gap, dtype=float)
    change = gap[1:] - gap[:-1]
    x = np.column_stack([gap[:-1], np.ones(len(change))])
    slope, middle = np.linalg.lstsq(x, change, rcond=None)[0]
    left = change - x @ [slope, middle]
    wobble = np.sqrt(left @ left / (len(change) - 2) * np.linalg.inv(x.T @ x)[0, 0])
    return slope / wobble


def z_score(gap, days=250):
    """How strange is today's gap, compared with the last year?"""
    return (gap - gap.rolling(days).mean()) / gap.rolling(days).std()


def positions(z, strange=2.0):
    """1 = the gap is too low, so buy it. -1 = too high, so sell it. 0 = wait."""
    now, out = 0, []
    for score in z:
        if now == 0 and abs(score) > strange:
            now = -int(np.sign(score))          # go against it
        elif now != 0 and now * score >= 0:
            now = 0                             # back to normal
        out.append(now)
    return pd.Series(out, index=z.index)


def profit(gap, position, wait=1, cost=0.05):
    """Dollars per barrel, every day. We decide after today's price, so we earn from tomorrow on."""
    own = position.shift(wait).fillna(0)
    return own * gap.diff().fillna(0) - own.diff().abs().fillna(0) * cost * 2      # two barrels change hands


def trades(gap, position, wait=1, cost=0.05):
    """One row for every trade: when, how long, how much."""
    own, daily, rows, start = position.shift(wait).fillna(0), profit(gap, position, wait, cost), [], None
    for day, now in own.items():
        if start is None and now != 0:
            start = day
        elif start is not None and now == 0:
            rows.append((start, day, daily[start:day].sum()))
            start = None
    return pd.DataFrame(rows, columns=["from", "to", "dollars"])
