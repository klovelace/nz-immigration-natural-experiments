"""Test H: is trans-Tasman emigration a fiscal transfer from New Zealand to Australia?

Uses the Test C generational-accounting model (NZ-born comparator profile, 2018/19 dollars).
For an NZ-born person who moves to Australia at age a, compare NZ's expected net fiscal balance from age a on:
  stay  : they remain in NZ for life (mortality only)
  leave : while in Australia NZ collects nothing and spends nothing on them, except a pro-rata NZ Super it pays
          abroad under the 2017 Social Security Agreement (months in NZ aged 20-65 / 540 x 85% of the rate,
          only if they qualify for an Australian Age Pension). Each year abroad they may return
          (hazard calibrated to the 1979-2017 ratio of NZ-citizen arrivals from Australia to departures to it);
          after returning they are an ordinary NZ resident again, except that Australia pays part of their pension
          (pro-rata Age Pension for Australian residence 20-67, deducted from NZ Super).
Loss(a) = stay - leave, in dollars at age a. Positive = NZ is worse off.

Outputs results/*.csv and run_log.txt.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "test_c"))
import lifetime_model as LM  # noqa: E402

ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
AGES = LM.AGES

# ------------------------------------------------------------------ central assumptions
CENTRAL = dict(
    r=0.03, g=0.01, cost="average",
    return_share=1 / 3,      # share of leavers (aged 25) who eventually come back, ignoring death
    early_mult=3.0,          # return hazard in years 1-5 abroad is 3x the hazard after that
    p_agepension=0.6,        # share of NZ-born retirees in Australia who get some Age Pension (NZ pays only then)
    ret_premium=0.0,         # returners' extra direct tax (Australian experience premium)
)


def stayer_flows(A, cal, **kw):
    """Annual net fiscal flow by age for an NZ-born resident, in 2018/19 dollars (no growth, no discounting),
    plus the NZ Super gross amount and the direct-tax component, so the leaver path can be rebuilt."""
    p = {**LM.CENTRAL, "cost": kw.get("cost", "average")}
    _, _, rows = LM.lifetime(0, "NZ-born comparator", A, cal, g=0.0, r=0.0, emigration=False, cost=p["cost"])
    net = np.zeros(len(AGES))
    for age, ysa, alive, n in rows:
        net[age] = n
    nzs = np.where(AGES >= 65, A.nzs, 0.0)
    dtax = np.array([max(A.direct_tax[a] - LM.NZS_TAX * A.nzs[a], 0) for a in AGES])
    return net, nzs, dtax


def hazard_for(share, early_mult, a0=25):
    """Constant-by-phase return hazard h (years 6+) with early_mult*h in years 1-5 such that the share of
    a0-year-old leavers back in NZ by 65 (no deaths) equals `share`."""
    def back(h):
        stay = 1.0
        for ysa in range(1, 65 - a0 + 1):
            hh = min(early_mult * h if ysa <= 5 else h, 0.99)
            stay *= 1 - hh
        return 1 - stay
    lo, hi = 0.0, 0.5
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if back(mid) < share else (lo, mid)
    return mid


def surv_from(a):
    s = np.ones(len(AGES))
    for t in range(a + 1, len(AGES)):
        s[t] = s[t - 1] * (1 - LM.Q[t - 1])
    s[:a] = 0
    return s


def values(a, flows, p, h):
    """PV at age a of NZ's net fiscal flows from an NZ-born person aged a: stay vs leave for Australia."""
    net, nzs, dtax = flows
    r, g = p["r"], p["g"]
    S = surv_from(a)
    t = np.arange(len(AGES))
    df = np.where(t >= a, ((1 + g) / (1 + r)) ** (t - a), 0.0)
    stay = float((S * net * df).sum())

    # leave: track probability abroad (by years abroad) and back in NZ (with years spent in Australia)
    # state: abroad[k] = prob alive & abroad, k years so far; home[k] = prob alive & returned after k years abroad
    pv = 0.0
    abroad = {0: 1.0}
    home = {}
    nz_full = 0.85 * nzs  # gross pro-rata base paid abroad (no NZ tax withheld abroad)
    for age in range(a, len(AGES)):
        d = df[age]
        # cash flows this year
        for k, pr in abroad.items():
            if age >= 65:
                yrs_nz = max(0, min(a, 65) - 20)
                pv -= pr * p["p_agepension"] * nz_full[age] * min(yrs_nz * 12 / 540, 1.0) * d
        for k, pr in home.items():
            f = net[age] + p["ret_premium"] * dtax[age]
            if age >= 65:
                yrs_au = max(0, min(a + k, 67) - max(a, 20))
                au_share = min(yrs_au / 47, 1.0)
                f += p["p_agepension"] * au_share * nzs[age]  # Australian pro-rata pension offsets NZ Super
            pv += pr * f * d
        # transitions to next year
        q = LM.Q[age]
        new_ab, new_home = {}, {}
        for k, pr in abroad.items():
            yrs = k + 1
            hh = min(p["early_mult"] * h if yrs <= 5 else h, 0.99) if age < 80 else 0.0
            alive = pr * (1 - q)
            new_ab[yrs] = new_ab.get(yrs, 0) + alive * (1 - hh)
            new_home[yrs] = new_home.get(yrs, 0) + alive * hh
        for k, pr in home.items():
            new_home[k] = new_home.get(k, 0) + pr * (1 - q)
        abroad, home = new_ab, new_home
        if sum(abroad.values()) + sum(home.values()) < 1e-7:
            break
    return stay, pv


def sunk(a, flows):
    """Undiscounted net fiscal flows from birth to age a-1 (2018/19 $): what NZ put in, net of taxes paid."""
    net = flows[0]
    S = surv_from(0)
    return float((S[:a] * net[:a]).sum() / S[a]) if a > 0 else 0.0


def age_mix():
    a = pd.read_csv(ROOT / "raw/statsnz_migration_2026-09/international-migration-september-2026-estimated-migration-by-age-and-sex.csv")
    a = a[(a.direction == "Departures") & (a.age != "TOTAL") & (a.sex != "TOTAL")]
    a = a[a.year_month.str[:4].astype(int).between(2023, 2025)]
    w = a.groupby("age").estimate.sum()
    lo = w.index.str.extract(r"(\d+)")[0].astype(int).values
    w = pd.Series(w.values, index=lo).sort_index()
    return w / w.sum()


def flows_au():
    """NZ-citizen departures to Australia and arrivals from Australia."""
    plt = pd.read_csv(ROOT / "raw/figurenz_longrun/plt_departures_by_destination.csv")
    plt = plt[plt.Citizenship == "New Zealand"]
    t = plt.pivot_table(index=["Year", "Measure"], columns="Country of residence", values="Value")
    dep = t.xs("Departures", level="Measure")
    arr = t.xs("Arrivals", level="Measure")
    ratio = arr["Australia"].sum() / dep["Australia"].sum()
    au_share = (dep["Australia"] / dep["All countries"]).loc[2014:2017].mean()
    x = pd.read_excel(ROOT / "raw/statsnz_migration_2026-09/international-migration-september-2026.xlsx",
                      sheet_name="Table 4", header=None)
    blk = x.iloc[20:31, [0, 2, 4]].copy()
    blk.columns = ["year", "nz_arr", "nz_dep"]
    blk = blk.astype({"year": int, "nz_arr": float, "nz_dep": float}).set_index("year")
    c = pd.read_csv(ROOT / "raw/statsnz_migration_2026-09/international-migration-september-2026-citizenship-by-visa-by-country-of-last-permanent-residence.csv")
    c = c[(c.citizenship == "NZ") & (c.country_of_residence == "Australia") & (c.visa == "TOTAL") & (c.direction == "Arrivals")]
    c["y"] = c.year_month.str[:4].astype(int)
    c["m"] = c.year_month.str[5:7].astype(int)
    c["ye_sep"] = np.where(c.m >= 10, c.y + 1, c.y)
    from_au = c.groupby("ye_sep").estimate.sum()
    blk["nz_arr_from_au"] = from_au.reindex(blk.index)
    blk["nz_dep_to_au_est"] = blk.nz_dep * au_share
    return dict(plt_ratio=ratio, au_share=au_share, plt=pd.DataFrame({"dep_au": dep["Australia"], "arr_au": arr["Australia"],
                                                                         "dep_all": dep["All countries"]}), recent=blk)


def run(A, cal, mix, **kw):
    p = {**CENTRAL, **kw}
    flows = stayer_flows(A, cal, cost=p["cost"])
    h = hazard_for(p["return_share"], p["early_mult"])
    rows = []
    for a in range(0, 76):
        s, l = values(a, flows, p, h)
        rows.append(dict(age=a, stay=s, leave=l, loss=s - l, sunk=sunk(a, flows)))
    g = pd.DataFrame(rows).set_index("age")
    w = pd.Series(0.0, index=g.index)
    for lo, sh in mix.items():
        ages = [x for x in range(lo, lo + 5) if x in g.index] if lo < 75 else [75]
        for x in ages:
            w[x] += sh / len(ages)
    w = w / w.sum()
    return g, float((g.loss * w).sum()), float((g.stay * w).sum()), float((g.leave * w).sum()), h


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    bins, prof = LM.load_profiles()
    A = LM.Arr(prof)
    cal = LM.calibrate(bins)
    mix = age_mix()
    fl = flows_au()
    pr("== Flows")
    pr(f"PLT 1979-2017: NZ-citizen arrivals from Australia / departures to Australia = {fl['plt_ratio']:.3f}")
    pr(f"Australia's share of NZ-citizen departures, PLT 2014-17 = {fl['au_share']:.3f}")
    pr(fl["recent"].round(0).to_string())
    fl["recent"].to_csv(OUT / "nz_citizen_flows.csv")
    pr("\nDeparture age mix (all migrant departures 2023-25):", (mix.round(3)).to_dict())

    pd.set_option("display.width", 220)
    g, mean_loss, mean_stay, mean_leave, h = run(A, cal, mix)
    pr(f"\n== Central: return hazard {h:.4f}/yr after 5 years ({CENTRAL['early_mult'] * h:.4f} in years 1-5)")
    show = g.loc[[0, 5, 10, 15, 18, 20, 22, 25, 30, 35, 40, 45, 50, 55, 60, 65]] / 1000
    pr(show.round(1).to_string())
    pr(f"Age-mix weighted: stay {mean_stay/1e3:.1f}k, leave {mean_leave/1e3:.1f}k, loss per leaver {mean_loss/1e3:.1f}k")
    g.to_csv(OUT / "loss_by_age_central.csv")

    scen = {
        "central": {},
        "r 2%": dict(r=0.02),
        "r 5%": dict(r=0.05),
        "marginal cost of public goods": dict(cost="marginal"),
        "no one returns": dict(return_share=0.0),
        "20% return": dict(return_share=0.2),
        "50% return": dict(return_share=0.5),
        "returners pay 20% more direct tax": dict(ret_premium=0.2),
        "NZ pays Super abroad to all (p=1)": dict(p_agepension=1.0),
        "NZ pays no Super abroad (p=0)": dict(p_agepension=0.0),
    }
    rows = []
    for name, kw in scen.items():
        gg, ml, ms, mlv, hh = run(A, cal, mix, **kw)
        rows.append(dict(scenario=name, loss_mean=ml, stay_mean=ms, leave_mean=mlv,
                         **{f"loss_age{a}": gg.loss[a] for a in [10, 20, 25, 30, 40, 50, 60]}))
    sc = pd.DataFrame(rows)
    sc.to_csv(OUT / "scenarios.csv", index=False)
    pr("\n== Scenarios ($000)")
    pr((sc.set_index("scenario") / 1000).round(1).to_string())

    # ---- annual aggregate and the immigration offset
    rec = fl["recent"]
    dep_au = rec.loc[2023:2026, "nz_dep_to_au_est"].mean()
    arr_au = rec.loc[2023:2026, "nz_arr_from_au"].mean()
    rd = LM.load_approvals()
    ann_appr = rd[rd.year_month.str[:4].astype(int).between(2017, 2025)].people.sum() / 9
    grid = LM.run_grid(A, cal)
    coh, appr_mean, _ = LM.cohort(grid, rd)
    pr(f"\n== Annual scale (YE Sep 2023-26 average)")
    pr(f"NZ-citizen departures (all) {rec.loc[2023:2026,'nz_dep'].mean():,.0f}; to Australia (x{fl['au_share']:.2f}) {dep_au:,.0f};"
       f" NZ-citizen arrivals from Australia {arr_au:,.0f} (ratio {arr_au/dep_au:.2f})")
    pr(f"Fiscal loss: {dep_au:,.0f} x {mean_loss/1e3:.0f}k = ${dep_au*mean_loss/1e9:.2f}bn per year's leavers (PV, 2018/19 $)")
    pr(f"Residence approvals per year 2017-25 {ann_appr:,.0f}; mean PV {appr_mean/1e3:.0f}k; total ${ann_appr*appr_mean/1e9:.2f}bn")
    pr(f"Approvals needed to offset one year's leavers to Australia: {dep_au*mean_loss/appr_mean:,.0f}")
    pd.DataFrame([dict(dep_au=dep_au, arr_au=arr_au, loss_per_leaver=mean_loss, total_loss_bn=dep_au * mean_loss / 1e9,
                       approvals_per_year=ann_appr, approval_mean=appr_mean,
                       approvals_value_bn=ann_appr * appr_mean / 1e9)]).to_csv(OUT / "annual_scale.csv", index=False)
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
