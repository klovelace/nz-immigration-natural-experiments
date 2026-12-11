"""Test E: do Pacific ballot migrants clear the fiscal break-even? (H5)

The Pacific Access Category (PAC: Tonga, Fiji, Kiribati, Tuvalu) and Samoan Quota (SQ) choose
residents by random ballot among applicants aged 18-45 who then find a job offer near the minimum wage.
Gibson, McKenzie, Rohorua & Stillman (2015; IZA DP 9492; J. Dev. Econ. 2019) surveyed Tongan PAC ballot
winners and losers about nine years after migration. Their winners' NZ earnings are the earnings of the
people this policy actually admits, with no selection on who chose to apply among winners.

Test C priced individual migrants with Treasury age profiles and multipliers. A low-earning family with
children draws Working for Families (WFF) and housing support that an average-profile model misses, so
this test builds the household explicitly:
  adults: income tax (2018/19 schedule), IETC, WFF (FTC, IWTC, MFTC, Best Start), housing support,
          main benefits (Treasury age profile x multiplier), GST etc., health, education, NZ Super,
          per-person share of other revenue and spending;
  children who arrive with them: Test C's lifetime engine (NZ-raised outcomes).
Everything is in 2018/19 NZD, discounted at 3% real with 1% real growth, as in Test C.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
spec = importlib.util.spec_from_file_location("lm", HERE.parent / "test_c" / "lifetime_model.py")
LM = importlib.util.module_from_spec(spec)
spec.loader.exec_module(LM)
bins, prof = LM.load_profiles()
A = LM.Arr(prof)
cal = LM.calibrate(bins)

# Treasury average main-benefit (working-age support) spending by age
_t = pd.read_csv(ROOT / "raw/treasury_an24_09/data.csv")
_t = _t[_t["Group or category"].str.match(r"^Age ") & (_t.Statistic == "Average Working-age support")
        & (_t["Sharing assumption"] == "No sharing")].copy()
_t["lo"] = _t["Group or category"].str.extract(r"Age (\d+)").astype(int)
prof["working_age_support"] = _t.set_index("lo").Estimate.fillna(0).sort_index().reindex(np.minimum(LM.AGES // 5 * 5, 80)).values

# ---------------------------------------------------------------- 1. calibration from the lottery
WAGE_2014_TO_1819 = 1.1275   # QES avg ordinary-time hourly earnings, all industries: mean 2018Q3-2019Q2 / 2013Q4-2014Q4
LOT = dict(  # Gibson, McKenzie, Rohorua & Stillman, IZA DP 9492, Tables 2-4 (survey late 2013 - 2015, NZ$)
    principal_weekly=125.6 + 340.0,      # control mean in Tonga + LATE gain, weekly pre-tax earnings incl. zeros
    household_earned=6829 + 29220,       # control mean + LATE, annual household labour earnings
    employed=0.659 + 0.299,              # Table 3
    remit=118 + 1651,                    # remittances sent to Tonga, annual
    hh_size=4.1, with_spouse=0.84, with_child=0.80, age_at_move=32,
)
E_P = LOT["principal_weekly"] * 52 * WAGE_2014_TO_1819
E_HH = LOT["household_earned"] * WAGE_2014_TO_1819
E_S = E_HH - E_P
REMIT = LOT["remit"] * WAGE_2014_TO_1819
MINWAGE_FT_1819 = 16.50 * 40 * 52    # adult minimum wage from 1 April 2018, full time

# ---------------------------------------------------------------- 2. tax and transfer rules, 2018/19
def income_tax(x):
    b = [(14000, .105), (48000, .175), (70000, .30), (np.inf, .33)]
    t, lo = 0.0, 0.0
    for hi, r in b:
        t += max(min(x, hi) - lo, 0) * r
        lo = hi
    return t


def ietc(x):  # Independent Earner Tax Credit: $520, income 24,000-48,000, abates 13c above 44,000; not with WFF
    if x < 24000 or x > 48000:
        return 0.0
    return max(520 - 0.13 * max(x - 44000, 0), 0)


FTC_ELDEST, FTC_OTHER = 113.04 * 52, 91.25 * 52   # Families Package, from 1 July 2018 (MSD)
IWTC, IWTC_EXTRA = 72.50 * 52, 15.0 * 52          # 1-3 children; each child beyond 3
WFF_THRESH, WFF_RATE = 42700, 0.25
MFTC = 26156                                      # guaranteed after-tax family income, from 1 April 2018
BEST_START, BS_THRESH, BS_RATE = 60 * 52, 79000, 0.21
INDIRECT_RATE = 17.28 / 174.24                    # AN 24/09: indirect taxes / disposable income, all people


def wff(fam_income, kid_ages, working, ysa):
    kids = sorted([a for a in kid_ages if a < 18])
    if not kids or ysa < 1:          # WFF needs 12 months' residence
        return 0.0, 0.0
    ftc = FTC_ELDEST + FTC_OTHER * (len(kids) - 1)
    iw = (IWTC + IWTC_EXTRA * max(len(kids) - 3, 0)) if working else 0.0
    ab = max(fam_income - WFF_THRESH, 0) * WFF_RATE
    ftc_n = max(ftc - ab, 0)
    iw_n = max(iw - max(ab - ftc, 0), 0)
    bs = 0.0
    for a in kids:
        if a < 1:
            bs += BEST_START
        elif a < 3:
            bs += max(BEST_START - BS_RATE * max(fam_income - BS_THRESH, 0), 0)
    return ftc_n + iw_n + bs, ftc_n + iw_n


# ---------------------------------------------------------------- 3. household lifetime
BASE = dict(r=0.03, g=0.01, resid_rev="per_capita", cost="average", housing=5200.0, ism=1.2, health=1.0,
            child_mult=1.0, emigration=True, kids=(2, 6), age_p=33, age_s=31, spouse=True,
            e_p=E_P, e_s=E_S, remit=REMIT, nz_born_kids=(), standdown=2, nzs_rule="new", arrival_year=2025)


def earn_path(level, age):
    """Flat real earnings (the lottery gain is a level effect, unchanged over a decade), tapering after 55
    along the NZ age profile of market income."""
    if age < 55:
        return level
    return level * A.market_income[age] / A.market_income[50]


def per_person_spend(age, child, p, ysa):
    pr = LM._Row(A, age)
    health = pr.health * cal["scale"]["health"] * (1.0 if child else p["health"])
    educ = pr.education * cal["scale"]["education"]
    pub = cal["resid_exp_pc"] if p["cost"] == "average" else cal["congestible_pc"] if p["cost"] == "marginal" else 0.0
    return health + educ + pub


def rrev(dtax, p):
    if p["resid_rev"] == "per_capita":
        return cal["resid_rev_pc"]
    if p["resid_rev"] == "with_tax":
        return cal["resid_rev"] / cal["totals"]["direct_tax"] * dtax
    return 0.0


def household(**kw):
    """Lifetime NPV for the two adults (with all family transfers) and, separately, the children who arrive
    with them. Returns dict of NPVs and an annual account table."""
    p = {**BASE, **kw}
    adults = [("principal", p["age_p"], p["e_p"])] + ([("spouse", p["age_s"], p["e_s"])] if p["spouse"] else [])
    nzs_age = {n: LM.nzs_eligible_age(a, p["arrival_year"] - a, p["nzs_rule"]) for n, a, _ in adults}
    alive = {n: 1.0 for n, _, _ in adults}
    stay = 1.0
    npv_adults, rows = 0.0, []
    for ysa in range(0, LM.MAXAGE - min(a for _, a, _ in adults) + 1):
        kid_ages = [k + ysa for k in p["kids"]] + [ysa - b for b in p["nz_born_kids"] if ysa >= b]
        dep = [k for k in kid_ages if k < 18]
        acc = dict(ysa=ysa, income_tax=0.0, nzs_tax=0.0, other_rev=0.0, indirect=0.0, wff=0.0, housing=0.0,
                   benefits=0.0, nzs=0.0, health_educ_public=0.0, earnings=0.0)
        fam_inc, disp = 0.0, 0.0
        for n, a0, lvl in adults:
            age = a0 + ysa
            if age > LM.MAXAGE:
                continue
            pr = LM._Row(A, age)
            w = alive[n] * stay
            e = earn_path(lvl, age) if age < 65 else lvl * A.market_income[age] / A.market_income[50]
            nzs = pr.nzs if age >= nzs_age[n] else 0.0
            wa = prof.loc[age, "working_age_support"]  # Treasury average main-benefit spending at this age
            ben = wa * p["ism"] if (ysa >= p["standdown"] and age < 65) else 0.0
            it = income_tax(e) - (ietc(e) if not dep else 0.0)
            nt = LM.NZS_TAX * nzs
            fam_inc += e
            disp += (e - it + nzs - nt + ben) * w
            acc["earnings"] += e * w
            acc["income_tax"] += it * w
            acc["nzs_tax"] += nt * w
            acc["other_rev"] += rrev(it + nt, p) * w
            acc["benefits"] += ben * w
            acc["nzs"] += nzs * w
            acc["health_educ_public"] += per_person_spend(age, False, p, ysa) * w
        wprin = alive["principal"] * stay
        working = fam_inc > 0 and (fam_inc / (16.50 * 52) >= 30 if len(adults) == 2 else fam_inc / (16.50 * 52) >= 20)
        w_all, w_inwork = wff(fam_inc, dep, working, ysa)
        # Minimum Family Tax Credit: top up after-tax income of working families to MFTC
        after_tax = fam_inc - sum(income_tax(earn_path(l, a + ysa)) for _, a, l in adults if a + ysa < 65)
        mftc = max(MFTC - after_tax, 0) if (working and dep and ysa >= 1) else 0.0
        hs = p["housing"] if (dep and ysa >= 2) else 0.0
        acc["wff"] = (w_all + mftc) * wprin
        acc["housing"] = hs * wprin
        disp += (w_all + mftc + hs) * wprin - p["remit"] * wprin
        share = 1.5 / (1.5 + 0.3 * len(dep)) if p["spouse"] else 1.0 / (1.0 + 0.3 * len(dep))
        acc["indirect"] = INDIRECT_RATE * max(disp, 0) * share
        net = (acc["income_tax"] + acc["nzs_tax"] + acc["other_rev"] + acc["indirect"]
               - acc["wff"] - acc["housing"] - acc["benefits"] - acc["nzs"] - acc["health_educ_public"])
        grow, disc = (1 + p["g"]) ** ysa, (1 + p["r"]) ** -ysa
        npv_adults += net * grow * disc
        acc["net"] = net
        acc["in_nz"] = stay
        rows.append(acc)
        for n, a0, _ in adults:
            if a0 + ysa <= LM.MAXAGE:
                alive[n] *= 1 - LM.Q[a0 + ysa]
        if p["emigration"]:
            stay *= 1 - LM.emigration_hazard(ysa, True)
        if max(alive.values()) * stay < 1e-5:
            break
    ckw = dict(r=p["r"], g=p["g"], resid_rev=p["resid_rev"], cost=p["cost"], child_mult=p["child_mult"],
               emigration=p["emigration"], nzs_rule=p["nzs_rule"], arrival_year=p["arrival_year"])
    kids_v = [LM.lifetime(k, "Pacific quota", A, cal, **ckw)[0] for k in p["kids"]]
    nzb_v = [LM.lifetime(0, "Pacific quota", A, cal, **ckw)[0] * (1 + p["r"]) ** -b for b in p["nz_born_kids"]]
    n_people = len(adults) + len(p["kids"])
    return dict(adults=npv_adults, kids=sum(kids_v), nz_born=sum(nzb_v), household=npv_adults + sum(kids_v),
                per_person=(npv_adults + sum(kids_v)) / n_people, n=n_people, table=pd.DataFrame(rows))


def breakeven(target="household", **kw):
    """Principal earnings (spouse earnings in the lottery ratio) at which the chosen NPV is zero."""
    ratio = kw.pop("spouse_ratio", E_S / E_P)
    f = lambda ep: household(**{**kw, "e_p": ep, "e_s": ep * ratio})[target]
    lo, hi = 0.0, 300000.0
    if f(lo) > 0:
        return 0.0
    if f(hi) < 0:
        return np.nan
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def main():
    log = open(OUT / "run_log.txt", "w", encoding="utf-8")

    def say(*a):
        m = " ".join(str(x) for x in a)
        print(m)
        log.write(m + "\n")

    nz_avg = {a: A.market_income[a] for a in (30, 35, 40)}
    say("== 1. Lottery calibration (2018/19 NZD)")
    say(f"Principal earnings: ${LOT['principal_weekly']:.0f}/wk in 2013-15 -> ${E_P:,.0f}/yr "
        f"({E_P / MINWAGE_FT_1819:.2f} x full-time minimum wage; {E_P / nz_avg[35]:.2f} x NZ average market income at 35-39)")
    say(f"Spouse and others: ${E_S:,.0f}/yr; household earned income ${E_HH:,.0f}/yr "
        f"({E_HH / (nz_avg[35] + nz_avg[30]):.2f} x two NZ-average adults aged 30-39)")
    tc = LM.TYPES["Pacific quota"]
    say(f"Test C's Pacific-quota adult: employment {tc['emp']} x earnings {tc['earn']} x NZ average "
        f"= about ${tc['emp'] * tc['earn'] * nz_avg[35]:,.0f}/yr at 35-39")

    base = household()
    say("\n== 2. Annual account of the central household (principal 33, spouse 31, children 2 and 6 on arrival)")
    tb = base["table"]
    show = tb[tb.ysa.isin([0, 1, 2, 5, 9, 15, 25, 35, 45])].copy()
    num = [c for c in show.columns if c not in ("ysa", "in_nz")]
    show[num] = show[num].div(show.in_nz, axis=0)  # per household still in NZ (adult survival still applies)
    say("(per household still in New Zealand; ysa = years since arrival)")
    say(show.drop(columns=["in_nz"]).round(0).to_string(index=False))
    tb.to_csv(OUT / "household_annual_central.csv", index=False)

    say("\n== 3. Lifetime NPV, central")
    say(f"Adults (incl. all family transfers): {base['adults']:,.0f}; children who arrive with them: {base['kids']:,.0f}; "
        f"household {base['household']:,.0f}; per person {base['per_person']:,.0f}")

    # NZ-average comparison couple with the same children
    nz = household(e_p=A.market_income[35], e_s=A.market_income[30], ism=1.0, housing=0.0, remit=0.0)
    say(f"Same family with NZ-average earnings for their ages (${A.market_income[35]:,.0f} + ${A.market_income[30]:,.0f}), "
        f"no housing support: adults {nz['adults']:,.0f}, household {nz['household']:,.0f}")

    say("\n== 4. Break-even principal earnings (spouse at lottery ratio "
        f"{E_S / E_P:.2f}); lottery-observed ${E_P:,.0f}")
    be_rows = []
    for tgt in ("adults", "household"):
        be = breakeven(tgt)
        be_rows.append(dict(target=tgt, scenario="central", breakeven_principal=be, observed=E_P,
                            ratio_obs_to_be=E_P / be if be else np.nan))
        say(f"  {tgt}: ${be:,.0f}/yr (${be / 52:,.0f}/wk; {be / MINWAGE_FT_1819:.2f} x FT minimum wage); "
            f"observed / break-even = {E_P / be:.2f}")

    say("\n== 5. Scenarios")
    SC = {
        "central": {},
        "no housing support": dict(housing=0.0),
        "housing support $200/wk": dict(housing=10400.0),
        "benefit use as Pacific Access (0.8x)": dict(ism=0.8),
        "benefit use as Samoan Quota (1.8x)": dict(ism=1.8),
        "other revenue follows income tax": dict(resid_rev="with_tax"),
        "marginal cost of public goods": dict(cost="marginal"),
        "no other revenue, no shared spending": dict(resid_rev="none", cost="none"),
        "no children": dict(kids=()),
        "one child (age 4)": dict(kids=(4,)),
        "three children (2, 6, 10)": dict(kids=(2, 6, 10)),
        "two more children born in NZ (years 2 and 5)": dict(nz_born_kids=(2, 5)),
        "single principal, no spouse": dict(spouse=False, kids=()),
        "children earn 80% of NZ average as adults": dict(child_mult=0.8),
        "health use 1.2x": dict(health=1.2),
        "no onward emigration": dict(emigration=False),
        "real discount 2%": dict(r=0.02),
        "real discount 5%": dict(r=0.05),
        "both adults full-time minimum wage": dict(e_p=MINWAGE_FT_1819, e_s=MINWAGE_FT_1819),
        "Test C assumption (0.75 x NZ average each)": dict(e_p=0.75 * A.market_income[35], e_s=0.75 * A.market_income[30]),
    }
    out = []
    for name, kw in SC.items():
        h = household(**kw)
        be = breakeven("household", **kw) if name not in ("both adults full-time minimum wage", "Test C assumption (0.75 x NZ average each)") else np.nan
        out.append(dict(scenario=name, adults=h["adults"], children=h["kids"], nz_born_children=h["nz_born"],
                        household=h["household"], people=h["n"], per_person=h["per_person"],
                        breakeven_principal=be, observed_over_breakeven=E_P / be if be and not np.isnan(be) else np.nan))
    sc = pd.DataFrame(out)
    sc.to_csv(OUT / "scenarios.csv", index=False)
    say((sc.set_index("scenario")[["adults", "children", "household", "per_person", "breakeven_principal",
                                   "observed_over_breakeven"]] / [1000, 1000, 1000, 1000, 1000, 1]).round(2).to_string())

    # earnings grid for the chart
    grid = []
    for ep in np.arange(0, 90001, 2500):
        h = household(e_p=ep, e_s=ep * E_S / E_P)
        grid.append(dict(principal_earnings=ep, household_earnings=ep * (1 + E_S / E_P), adults=h["adults"],
                         household=h["household"], per_person=h["per_person"]))
    pd.DataFrame(grid).to_csv(OUT / "npv_by_earnings.csv", index=False)

    # validation: WFF for an NZ-average couple-with-children family vs Treasury average
    t = pd.read_csv(ROOT / "raw/treasury_an24_09/data.csv")
    wtot = t[(t.Statistic == "Average Working for Families") & (t["Sharing assumption"] == "No sharing") & t["Group or category"].str.match(r"^Age ")]
    say(f"\nCheck: Treasury total WFF 2018/19 ${(wtot.Estimate.fillna(0) * wtot['Population base']).sum() / 1e9:.2f}bn.")
    for inc in (30000, 40000, 50000, 60000, 80000, 100000):
        say(f"  WFF for a working couple with 2 children, family income ${inc:,}: ${wff(inc, [4, 8], True, 3)[0]:,.0f}")

    # NZ-born family, same earnings and children: no stand-down, no onward emigration
    nzb = household(emigration=False, standdown=0)
    say(f"\nNZ-born family with the same earnings and children (no stand-down, no emigration): "
        f"adults {nzb['adults']:,.0f}, household {nzb['household']:,.0f}")

    # ---- revisit Test C's cohort with the ballot result
    rd = LM.load_approvals()
    grid = pd.read_csv(ROOT / "analysis/test_c/results/npv_grid_all_scenarios.csv")
    grid = grid[grid.scenario.str.startswith("central")]
    coh, mean_old, drain_old = LM.cohort(grid[["type", "age_at_arrival", "npv"]], rd)
    coh2 = coh.copy()
    coh2.loc[coh2.type == "Pacific quota", "mean_npv"] = base["per_person"]
    tot = coh2.people.sum()
    mean_new = float((coh2.people * coh2.mean_npv).sum() / tot)
    drain_new = float(coh2[coh2.mean_npv < 0].people.sum() / tot)
    pq = coh[coh.type == "Pacific quota"].people.sum()
    yrs = rd.year_month.nunique() / 12
    say(f"\n== 6. Test C cohort with ballot households priced by this test")
    say(f"Pacific-quota approvals since Jul 2016: {pq:,.0f} of {tot:,.0f} ({100 * pq / tot:.1f}%)")
    say(f"Average residence approval: Test C ${mean_old:,.0f} -> ${mean_new:,.0f}; "
        f"share of approved people in negative cells {100 * drain_old:.1f}% -> {100 * drain_new:.1f}%")
    say(f"Months of approvals: {rd.year_month.min()} to {rd.year_month.max()} ({yrs:.1f} years)")
    say(f"PV of a year's ballot intake (~{pq / yrs:,.0f} people): ${pq / yrs * base['per_person'] / 1e6:,.0f}m; "
        f"PV of all residence approvals in an average year: ${tot / yrs * mean_new / 1e9:,.2f}bn")
    pd.DataFrame([dict(pq_people=pq, all_people=tot, mean_old=mean_old, mean_new=mean_new, drain_old=drain_old,
                       drain_new=drain_new, ballot_per_person=base["per_person"])]).to_csv(OUT / "test_c_cohort_update.csv", index=False)
    log.close()


if __name__ == "__main__":
    main()
