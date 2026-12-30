"""python run.py : all the numbers in the video"""
import json

import numpy as np
import pandas as pd

from pairs import load_pair, positions, profit, pull_back, trades, z_score

prices = load_pair()
gap = prices.wti - prices.brent
z = z_score(gap)
result = {}


def show(name, position, wait=1, cost=0.05):
    daily = profit(gap, position, wait, cost)
    row = {}
    for label, a, b in (("trade 92 and after", "2010-08", "2015"), ("old years", "1988", "2010"), ("2011 to 2015", "2011", "2015"), ("2016 to 2026", "2016", "2026")):
        part, some = daily[a:b], trades(gap, position, wait, cost)
        some = some[(some["from"] >= a) & (some["from"] <= f"{b}-12-31")]
        total = part.cumsum()
        row[label] = {"dollars": round(float(part.sum()), 1), "worst_fall": round(float((total - total.cummax()).min()), 1), "trades": len(some),
                      "won": int((some.dollars > 0).sum()), "worst_trade": round(float(some.dollars.min()), 1) if len(some) else None}
    result[name] = row
    print(name, json.dumps(row))


print(len(prices), "days,", prices.index[0].date(), "to", prices.index[-1].date())
print("one price alone, 1987 to 2010:", round(pull_back(prices.wti[:"2010"]), 2), round(pull_back(prices.brent[:"2010"]), 2))
print("the gap, 1987 to 2010:", round(pull_back(gap[:"2010"]), 2), "| average", round(gap[:"2010"].mean(), 2))
print("the gap, 2011 to 2015:", round(pull_back(gap["2011":"2015"]), 2), "| average", round(gap["2011":"2015"].mean(), 2))
print("days with a gap wider than 5 dollars:", (gap[:"2010"].abs() > 5).sum(), "of", len(gap[:"2010"]), "| then", (gap["2011":"2015"].abs() > 5).sum(), "of", len(gap["2011":"2015"]))

# version 1: learn the normal gap once, from the old years
old = gap[:"2005"]
fixed = (gap - old.mean()) / old.std()
show("fixed", positions(fixed))
show("moving", positions(z))
show("moving, no cost", positions(z), cost=0)
show("moving, one day later", positions(z), wait=2)
# version 2: once a month, test the last 2 years. No pull, no trade.
ok = pd.Series(False, index=gap.index)
month = gap.index.to_period("M")
for m in month.unique():
    before = gap[month < m][-500:]
    if len(before) == 500:
        ok[month == m] = pull_back(before) < -3.4
print("months that pass the test, by year:", ok.groupby(ok.index.year).mean().round(2).to_dict())
tested = z.where(ok, 0)
show("moving, tested", positions(tested))
show("moving, tested, one day later", positions(tested), wait=2)
some = trades(gap, positions(fixed))
print("fixed: worst trades\n", some.sort_values("dollars").head(4), "\nstill open:", positions(fixed).iloc[-1])
print(gap["2020-04-15":"2020-04-24"].round(2).to_dict())
print("biggest gaps", gap.nsmallest(8).round(2).to_dict())
json.dump(result, open("out/results.json", "w"), indent=1)
