"""Test O: are migrants' children strong contributors? School-leaver attainment by ethnicity, priced.

No public data identify the second generation (NZ-born children of migrants) with their outcomes. The closest
public measure: the share of domestic school leavers gaining University Entrance (UE), by ethnic group,
2015-2025 (Education Counts). Asian and MELAA school leavers are overwhelmingly children of migrants
(born overseas and arrived young, or NZ-born to migrant parents); Pacific leavers are mostly NZ-born
children and grandchildren of Pacific migrants; European/Pakeha and Maori leavers are mostly children of
NZ-born parents.

Pricing: the Test C lifetime model (NZ-born profile, r 3%, g 1%, average-cost public spending) for a child
valued at birth, with lifetime earnings scaled by a multiplier m. m is mapped from UE rates assuming people
who leave school with UE earn (1 + P) times those who don't, over their working lives:
    m_group = (1 + P * UE_group) / (1 + P * UE_all),   central P = 0.5, range 0.3-0.7.
This is a transparent assumption, not an estimate; it prices what the attainment gap would be worth if it
carried through to earnings like everyone else's. Benefits and family support are held at the average,
which understates the gain for high earners and the cost for low earners.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "analysis" / "test_c"))
import lifetime_model as LM  # noqa: E402

OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


def ue():
    d = pd.read_excel(ROOT / "raw/educationcounts_schools/Time-series-School-leavers-UE-2025.xlsx",
                      sheet_name="1. Ethnicity", header=None)
    years = d.iloc[3, 2::2].astype(int).tolist()
    rows = []
    for i in range(5, 12):
        g = d.iloc[i, 1]
        for k, y in enumerate(years):
            rows.append(dict(group=g, year=y, number=d.iloc[i, 2 + 2 * k], pct=d.iloc[i, 3 + 2 * k]))
    return pd.DataFrame(rows)


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    u = ue()
    w = u.pivot(index="group", columns="year", values="pct")
    w["mean_2015_25"] = w.mean(1)
    w.to_csv(OUT / "ue_by_ethnicity.csv")
    pr("== % of school leavers with University Entrance")
    pr(w.round(1).to_string())

    bins, prof = LM.load_profiles()
    A = LM.Arr(prof)
    cal = LM.calibrate(bins)

    def npv(m):
        # typ only matters through child rules: a child valued from birth gets NZ-raised outcomes x m
        v, _, _ = LM.lifetime(0, "Skilled secondary", A, cal, child_mult=m, emigration=False)
        return v

    base_comp, _, _ = LM.lifetime(0, "NZ-born comparator", A, cal, emigration=False)
    base = npv(1.0)
    pr(f"\nLifetime value at birth, no emigration: NZ-born comparator {base_comp:,.0f}; child at m=1 {base:,.0f}")
    curve = pd.DataFrame({"m": np.round(np.arange(0.8, 1.41, 0.05), 2)})
    curve["npv"] = curve.m.map(npv)
    curve.to_csv(OUT / "npv_by_earnings_multiplier.csv", index=False)
    slope = np.polyfit(curve.m, curve.npv, 1)[0]
    pr(f"Each +10% lifetime earnings adds {slope * 0.1:,.0f} to the value at birth")

    all_ue = w.loc["All Leavers", "mean_2015_25"] / 100
    rows = []
    for P in [0.3, 0.5, 0.7]:
        for g in ["Asian", "MELAA", "European/Pākehā", "Other", "Pacific", "Māori", "All Leavers"]:
            m = (1 + P * w.loc[g, "mean_2015_25"] / 100) / (1 + P * all_ue)
            v = npv(m)
            rows.append(dict(premium=P, group=g, ue_pct=w.loc[g, "mean_2015_25"], earnings_mult=m, npv_birth=v,
                             vs_average=v - base))
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "priced_by_group.csv", index=False)
    pr("\n== Lifetime fiscal value at birth implied by UE rates (2018/19 $, r=3%, no emigration)")
    pr(R.round(3).to_string(index=False))
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
