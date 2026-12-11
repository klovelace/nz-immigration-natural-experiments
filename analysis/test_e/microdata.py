"""Test E with the World Bank microdata: price every surveyed ballot household.

Data: Long-Term Impacts of Migration Survey 2013-14 (World Bank Microdata Library, WLD_2013_LTIMS_v01_M,
public-use CSV). The long-form migrant survey (MIG1) interviewed 133 Tongan PAC ballot winners living in
New Zealand between July 2013 and December 2014, with a full household roster: age, relationship to the
principal applicant and weekly earnings for every member.

Each household is rebuilt at arrival and run through the Test E household model (ballot_fiscal.py):
  - principal and spouse: observed earnings (last week x 52; past-12-month average as a check), held flat
    in real terms, as the lottery study found no growth over the decade;
  - children of the principal: those old enough to have arrived come with the family (Test C child engine);
    those younger than the years since arrival were born in NZ (their Working for Families counts in the
    household; their own lifetimes are reported separately);
  - children who arrived aged 18+ (dependants can be up to 24) are priced as single adults on their own
    earnings;
  - other relatives and grandchildren are left out (they belong to other families or came another way).
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bf", HERE / "ballot_fiscal.py")
BF = importlib.util.module_from_spec(spec)
spec.loader.exec_module(BF)
D = BF.ROOT / "raw" / "world bank" / "WLD_2013_LTIMS_v01_M_CSV" / "WLD_2013_LTIMS_v01_M_CSV"
OUT = HERE / "results"
ARRIVAL = 2004.5   # 2002-05 ballots; residence 3-9 months after a job offer, then up to 12 months to move
SCALE = BF.WAGE_2014_TO_1819


def load():
    ro = pd.read_csv(D / "Raw_Survey_Data/MIG1/s1_household_roster.csv")
    fc = pd.read_csv(D / "Raw_Survey_Data/MIG1/s0_front_cover.csv")[["household_id", "fc_intyear", "fc_intmonth"]]
    hh = pd.read_csv(D / "Additional_Constructed_Datasets_WBER/davidshhdata1.csv")
    hh = hh[(hh.ballotwin == 1) & (hh.country == 1) & (hh.longsurvey == 1)]
    ro = ro[ro.household_id.isin(hh.household_id)].merge(fc, on="household_id")
    ro["ysa_obs"] = ro.fc_intyear + (ro.fc_intmonth - 0.5) / 12 - ARRIVAL
    ro["earn_wk"] = ro.s1q12.fillna(0.0)          # total earnings last week
    ro["earn_wk12"] = ro.s1q9.fillna(0.0)         # weekly income, past 12 months
    return ro, hh.set_index("household_id")


def build(ro, hh, earn_col="earn_wk", ysa_override=None):
    rows = []
    for hid, g in ro.groupby("household_id"):
        ysa = int(round(ysa_override if ysa_override is not None else g.ysa_obs.iloc[0]))
        pa = g[g.s1q4 == 1].iloc[0]
        sp = g[g.s1q4 == 2]
        kids = g[g.s1q4 == 3]
        arrived = [int(a - ysa) for a in kids.s1q1 if 0 <= a - ysa < 18]
        nzborn = [int(ysa - a) for a in kids.s1q1 if a - ysa < 0]
        adult_arrivals = kids[kids.s1q1 - ysa >= 18]
        rows.append(dict(
            household_id=hid, ysa=ysa, age_p=int(pa.s1q1 - ysa), male_p=int(pa.s1q3 == 1),
            e_p=pa[earn_col] * 52 * SCALE, spouse=len(sp) > 0,
            age_s=int(sp.s1q1.iloc[0] - ysa) if len(sp) else 0,
            e_s=sp[earn_col].iloc[0] * 52 * SCALE if len(sp) else 0.0,
            kids=tuple(sorted(arrived)), nz_born_kids=tuple(sorted(nzborn)),
            adult_kids=[(int(r.s1q1 - ysa), r[earn_col] * 52 * SCALE) for _, r in adult_arrivals.iterrows()],
            n_other=int((~g.s1q4.isin([1, 2, 3])).sum()),
            remit=float(hh.loc[hid, "send_total"]) * SCALE if hid in hh.index else BF.REMIT,
            hh_earn_obs=g[earn_col].sum() * 52 * SCALE, hh_size_obs=len(g)))
    return pd.DataFrame(rows)


def price(H, **kw):
    out = []
    for r in H.itertuples():
        h = BF.household(e_p=r.e_p, e_s=r.e_s, age_p=max(r.age_p, 18), age_s=max(r.age_s, 18) if r.spouse else 31,
                         spouse=r.spouse, kids=r.kids, nz_born_kids=r.nz_born_kids, remit=r.remit, **kw)
        ak = sum(BF.household(e_p=e, e_s=0.0, age_p=a, spouse=False, kids=(), remit=0.0, **kw)["adults"]
                 for a, e in r.adult_kids)
        n = (2 if r.spouse else 1) + len(r.kids) + len(r.adult_kids)
        core = h["adults"] + h["kids"] + ak
        out.append(dict(household_id=r.household_id, adults=h["adults"], arrived_children=h["kids"],
                        adult_dependants=ak, nz_born_children=h["nz_born"], household=core,
                        household_incl_nz_born=core + h["nz_born"], people=n, per_person=core / n))
    return H.merge(pd.DataFrame(out), on="household_id")


def wq(x, q):
    return float(np.quantile(x, q))


def main():
    ro, hh = load()
    log = open(OUT / "run_log_microdata.txt", "w", encoding="utf-8")

    def say(*a):
        m = " ".join(str(x) for x in a)
        print(m)
        log.write(m + "\n")

    H = build(ro, hh)
    say("== Sample: Tongan PAC ballot winners in NZ, long survey (World Bank LTIMS 2013-14)")
    say(f"Households {len(H)}; interviewed {ro.fc_intyear.min()}-{ro.fc_intyear.max()}; years since arrival "
        f"(assumed arrival mid-2004) {H.ysa.min()}-{H.ysa.max()}")
    say(f"With spouse {100 * H.spouse.mean():.0f}%; arrived children per household {H.kids.map(len).mean():.2f}; "
        f"NZ-born children {H.nz_born_kids.map(len).mean():.2f}; adult dependants who arrived 18+ "
        f"{H.adult_kids.map(len).mean():.2f}; other relatives left out {H.n_other.sum()} people")
    say(f"Principal earnings (2018/19 $, last week x 52): mean ${H.e_p.mean():,.0f}, median ${H.e_p.median():,.0f}, "
        f"zero for {100 * (H.e_p == 0).mean():.0f}%")
    say(f"Spouse earnings: mean ${H[H.spouse].e_s.mean():,.0f}; spouses with earnings {100 * (H[H.spouse].e_s > 0).mean():.0f}%")
    say(f"Household earnings incl. all members: mean ${H.hh_earn_obs.mean():,.0f}, median ${H.hh_earn_obs.median():,.0f}; "
        f"max ${H.hh_earn_obs.max():,.0f}")

    P = price(H)
    P.drop(columns=["adult_kids"]).to_csv(OUT / "microdata_households_central.csv", index=False)
    say("\n== Lifetime fiscal balance by household, central assumptions (2018/19 $, PV 3%)")
    for c in ("household", "household_incl_nz_born", "per_person", "adults"):
        x = P[c]
        say(f"{c:>24}: mean {x.mean():>10,.0f}  p10 {wq(x, .1):>10,.0f}  p25 {wq(x, .25):>10,.0f}  "
            f"median {x.median():>10,.0f}  p75 {wq(x, .75):>10,.0f}  p90 {wq(x, .9):>10,.0f}  share >0 {100 * (x > 0).mean():4.1f}%")
    say(f"Sum over the 133 households: ${P.household.sum() / 1e6:,.1f}m (excl. NZ-born children), "
        f"${P.household_incl_nz_born.sum() / 1e6:,.1f}m (incl.)")

    pos = P[P.household > 0]
    say(f"\nHouseholds with a positive balance: {len(pos)}")
    if len(pos):
        say(pos[["household_id", "e_p", "e_s", "spouse", "kids", "nz_born_kids", "household"]].round(0).to_string(index=False))

    # what drives it: by number of dependent children (arrived + NZ-born) and by household earnings
    P["children_total"] = P.kids.map(len) + P.nz_born_kids.map(len)
    P["earn_band"] = pd.cut(P.e_p + P.e_s, [-1, 30000, 40000, 50000, 60000, 1e9],
                            labels=["<30k", "30-40k", "40-50k", "50-60k", "60k+"])
    say("\nBy principal + spouse earnings (2018/19 $):")
    say(P.groupby("earn_band", observed=True).agg(n=("household", "size"), mean=("household", "mean"),
                                                  share_pos=("household", lambda x: (x > 0).mean())).round(2).to_string())
    say("\nBy number of children (arrived + born in NZ):")
    say(P.groupby(P.children_total.clip(upper=4)).agg(n=("household", "size"), mean=("household", "mean"),
                                                      share_pos=("household", lambda x: (x > 0).mean())).round(2).to_string())

    # sensitivity
    say("\n== Sensitivity: mean household balance and share positive")
    SC = {"central": (dict(), {}),
          "earnings = past-12-month average": (dict(earn_col="earn_wk12"), {}),
          "arrived 2 years later (ysa 7)": (dict(ysa_override=7), {}),
          "arrived 2 years earlier (ysa 11)": (dict(ysa_override=11), {}),
          "no housing support": (dict(), dict(housing=0.0)),
          "benefit use 0.8x": (dict(), dict(ism=0.8)),
          "marginal cost of public goods": (dict(), dict(cost="marginal")),
          "other revenue follows income tax": (dict(), dict(resid_rev="with_tax")),
          "children earn 80% of NZ average": (dict(), dict(child_mult=0.8)),
          "no onward emigration": (dict(), dict(emigration=False))}
    srows = []
    for name, (bkw, pkw) in SC.items():
        Q = price(build(ro, hh, **bkw), **pkw)
        srows.append(dict(scenario=name, mean=Q.household.mean(), median=Q.household.median(),
                          share_pos=(Q.household > 0).mean(), mean_incl_nz_born=Q.household_incl_nz_born.mean(),
                          share_pos_incl=(Q.household_incl_nz_born > 0).mean(), per_person=Q.per_person.mean()))
    S = pd.DataFrame(srows)
    S.to_csv(OUT / "microdata_scenarios.csv", index=False)
    say((S.set_index("scenario") / [1000, 1000, 0.01, 1000, 0.01, 1000]).round(1).rename(
        columns={"mean": "mean $k", "median": "median $k", "share_pos": "% >0", "mean_incl_nz_born": "mean incl NZ-born $k",
                 "share_pos_incl": "% >0 incl", "per_person": "per person $k"}).to_string())

    # comparison with the averages-based Test E central household
    say(f"\nAverages-based Test E household (lottery means): {BF.household()['household']:,.0f}")
    log.close()


if __name__ == "__main__":
    main()
