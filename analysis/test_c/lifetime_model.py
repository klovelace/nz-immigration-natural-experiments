"""Test C: lifetime fiscal balance of migrants to New Zealand, by age at arrival and visa type.

Generational-accounting style model:
  annual net fiscal contribution (taxes - spending) by single year of age, taken from
  NZ Treasury AN 24/09 (IDI, tax year 2018/19), scaled to Crown totals, then adjusted per
  migrant type for employment, earnings, benefit use, health use, benefit stand-downs,
  Parent-category sponsorship and NZ Super residency rules; discounted over the remaining
  lifetime with mortality and onward emigration.

All dollars are 2018/19 NZD. Positive = net contributor to the Crown.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
MAXAGE = 105
AGES = np.arange(0, MAXAGE + 1)

# ---------------------------------------------------------------- 1. age profiles
def load_profiles():
    t = pd.read_csv(ROOT / "raw/treasury_an24_09/data.csv")
    t = t[t["Group or category"].str.match(r"^Age ")].copy()
    t["lo"] = t["Group or category"].str.extract(r"Age (\d+)").astype(int)

    def get(stat, share="No sharing"):
        x = t[(t.Statistic == stat) & (t["Sharing assumption"] == share)]
        return x.set_index("lo").Estimate.fillna(0)  # suppressed cells -> 0 (small groups)

    bins = pd.DataFrame({
        "pop": t[(t.Statistic == "Average Direct taxes") & (t["Sharing assumption"] == "No sharing")]
        .set_index("lo")["Population base"],
        "direct_tax": get("Average Direct taxes"),
        "indirect_tax": get("Average Indirect taxes", "Intra-family mOECD"),
        "income_support": get("Average Income support"),
        "nzs": get("Average NZ Super and Vets"),
        "education": get("Average Education spending"),
        "health": get("Average Health spending"),
        "market_income": get("Average Market income"),
    }).sort_index()
    bins["other_support"] = (bins.income_support - bins.nzs).clip(lower=0)
    # step function to single years (80+ flat to MAXAGE)
    idx = np.minimum(AGES // 5 * 5, 80)
    prof = bins.reindex(idx).reset_index(drop=True)
    prof.index = AGES
    prof["pop"] = prof["pop"] / np.where(AGES >= 80, MAXAGE - 80 + 1, 5)
    return bins, prof


class Arr:
    """numpy view of the profile table for fast per-year access."""
    def __init__(self, prof):
        for c in prof.columns:
            setattr(self, c, prof[c].to_numpy(dtype=float))


# ---------------------------------------------------------------- 2. Crown totals 2018/19
GDP_YEJUN2019 = (302_075 + 319_560) / 2 * 1e6  # mean of calendar 2018/2019 nominal GDP (processed/economy_annual.csv)
CORE_CROWN_REVENUE = 0.30121519 * GDP_YEJUN2019  # figure.nz core Crown revenue % GDP, YE June 2019
FUNCTION_2019 = {  # core Crown expenses by function, NZD m, YE June 2019 (figure.nz MICh0hHa9tR97pI8)
    "social_security": 28806, "health": 18268, "education": 14293,
    "law_order": 4625, "defence": 2395, "core_gov": 5166, "transport": 2889,
    "economic": 3006, "heritage_other": 3820, "finance_costs": 3691,
}
CORE_CROWN_EXPENSES = 86959e6
PURE_PUBLIC = ["defence", "finance_costs"]  # zero marginal cost per extra resident


def calibrate(bins):
    pop = bins["pop"]
    tot = {k: float((bins[k] * pop).sum()) for k in
           ["direct_tax", "indirect_tax", "income_support", "nzs", "education", "health"]}
    N = float(pop.sum())
    # scale in-kind spending to Crown functional totals (IDI allocates most but not all of each Vote)
    scale = {"health": FUNCTION_2019["health"] * 1e6 / tot["health"],
             "education": FUNCTION_2019["education"] * 1e6 / tot["education"]}
    alloc_exp = tot["income_support"] + FUNCTION_2019["health"] * 1e6 + FUNCTION_2019["education"] * 1e6
    resid_exp = CORE_CROWN_EXPENSES - alloc_exp
    pure = sum(FUNCTION_2019[k] for k in PURE_PUBLIC) * 1e6
    resid_rev = CORE_CROWN_REVENUE - tot["direct_tax"] - tot["indirect_tax"]
    cal = dict(N=N, totals=tot, scale=scale, resid_exp_pc=resid_exp / N,
               congestible_pc=(resid_exp - pure) / N, pure_pc=pure / N,
               resid_rev_pc=resid_rev / N, resid_rev=resid_rev,
               revenue=CORE_CROWN_REVENUE, expenses=CORE_CROWN_EXPENSES)
    return cal


# ---------------------------------------------------------------- 3. demography
def gompertz_survival(e0_target=81.8, makeham=0.0002, B=0.1):
    """One-year death probabilities q(x); Gompertz-Makeham calibrated to NZ period e0 (2017-19 ~ 81.8)."""
    def q_of(A):
        mu = makeham + A * np.exp(B * (AGES + 0.5))
        q = 1 - np.exp(-mu)
        q[-1] = 1.0
        return q

    def e0(A):
        S = np.cumprod(np.r_[1, 1 - q_of(A)[:-1]])
        return S.sum() - 0.5

    lo, hi = 1e-7, 1e-3
    for _ in range(80):
        mid = np.sqrt(lo * hi)
        lo, hi = (mid, hi) if e0(mid) > e0_target else (lo, mid)
    return q_of(mid)


Q = gompertz_survival()


def emigration_hazard(ysa, migrant=True):
    """Onward migration of residence-visa migrants. Calibrated so ~70% of a residence cohort is still in NZ
    after 14 years net of deaths (Treasury AN 26/02: 2010 residence arrivals, 68% resident in 2024)."""
    if not migrant:
        return 0.0
    return 0.04 if ysa < 5 else 0.015


# ---------------------------------------------------------------- 4. NZ Super residency rule
def nzs_requirement(birth_year, rule):
    """Years of residence since age 20 required. 'old' = 10. 'new' (from 1 July 2024, by birth date):
    born before 1 Jul 1959 -> 10; then +1 year per two-year birth cohort; born on/after 1 Jul 1977 -> 20."""
    if rule == "old":
        return 10
    if birth_year < 1959.5:
        return 10
    return int(min(20, 11 + (birth_year - 1959.5) // 2))


def nzs_eligible_age(age_arr, birth_year, rule):
    R = nzs_requirement(birth_year, rule)
    return max(65, max(age_arr, 20) + R, max(age_arr, 50) + 5)


# ---------------------------------------------------------------- 5. migrant types
# Multipliers relative to the NZ average person of the same age. Employment (emp) and earnings (earn)
# converge from arrival value (…0) to long-run value over tau years. Sources for the central values:
#  - Australian Treasury FIONA (Varela et al. 2021), Chart 11 employment gaps by years since arrival
#    and Table 6 income quintiles (skilled primary ~1.3x mean, partner/secondary ~0.7x mean);
#  - NZ Treasury AN 26/02: foreign-born are 32% of population but pay 38% of market-income tax (checked below).
TYPES = {
    "Skilled principal":  dict(emp0=1.06, emp=1.11, earn0=1.10, earn=1.25, is0=0.3, is_=0.3, health=1.0, standdown=2),
    "Skilled secondary":  dict(emp0=0.62, emp=0.86, earn0=0.65, earn=0.75, is0=0.6, is_=0.8, health=1.0, standdown=2),
    "Partnership":        dict(emp0=0.60, emp=0.87, earn0=0.65, earn=0.75, is0=1.0, is_=1.0, health=1.0, standdown=2),
    "Pacific quota":      dict(emp0=0.80, emp=1.00, earn0=0.65, earn=0.75, is0=1.2, is_=1.2, health=1.0, standdown=2),
    "Parent":             dict(emp0=0.40, emp=0.40, earn0=0.60, earn=0.60, is0=1.0, is_=1.0, health=1.0, standdown=10),
    "Refugee quota":      dict(emp0=0.35, emp=0.75, earn0=0.55, earn=0.65, is0=3.0, is_=1.6, health=1.2, standdown=0),
    "NZ-born comparator": dict(emp0=1.0, emp=1.0, earn0=1.0, earn=1.0, is0=1.0, is_=1.0, health=1.0, standdown=0),
}
TAU = 5.0          # convergence time constant, years
TAX_ELAST = 1.2    # direct tax rises ~1.2% per 1% earnings (progressive schedule)
CONS_ELAST = 0.6   # indirect tax (GST/excise) rises ~0.6% per 1% income
NZS_TAX = 0.17     # average tax rate on NZ Super (taxable income)

CENTRAL = dict(r=0.03, g=0.01, health_extra=0.0, cost="average", resid_rev="per_capita",
               emigration=True, nzs_rule="new", arrival_year=2025, scale_mult=1.0, child_mult=1.0,
               work_scale=1.0)


class _Row:
    __slots__ = ("a", "age")

    def __init__(self, a, age):
        self.a, self.age = a, age

    def __getattr__(self, k):
        return getattr(self.a, k)[self.age]


def conv(v0, v1, ysa):
    return v1 + (v0 - v1) * np.exp(-ysa / TAU)


def lifetime(age_arr, typ, prof, cal, **kw):
    p = {**CENTRAL, **kw}
    par = TYPES[typ]
    comparator = typ == "NZ-born comparator"
    birth = p["arrival_year"] - age_arr
    nzs_age = 0 if comparator else nzs_eligible_age(age_arr, birth, p["nzs_rule"])
    if comparator:
        nzs_age = 65
    alive, npv = 1.0, 0.0
    rows = []
    for ysa, age in enumerate(range(age_arr, MAXAGE + 1)):
        child = age_arr < 18  # arrived as a child: NZ-raised outcomes (scenario child_mult)
        if comparator:
            emp = earn = ism = 1.0
        elif child:
            emp, earn, ism = 1.0, p["child_mult"], 1.0
        else:
            emp = conv(par["emp0"], par["emp"], ysa)
            earn = 1 + (conv(par["earn0"], par["earn"], ysa) - 1) * p["scale_mult"]
            ism = conv(par["is0"], par["is_"], ysa)
            if ysa < par["standdown"]:
                ism = 0.0
        pr = _Row(prof, age)
        nzs_rec = pr.nzs if age >= nzs_age else 0.0
        if age >= 65 and nzs_rec == 0 and not comparator:
            ism = 0.0  # not NZS-eligible: no main benefit at 65+ (sponsor / own means)
        work = emp * earn ** TAX_ELAST
        if not comparator and not child:
            work *= p["work_scale"]
            earn *= p["work_scale"] ** (1 / TAX_ELAST)
        market_tax = max(pr.direct_tax - NZS_TAX * pr.nzs, 0)
        dtax = market_tax * work + NZS_TAX * nzs_rec
        inc_base = pr.market_income + pr.nzs + pr.other_support
        inc_ratio = ((pr.market_income * emp * earn + nzs_rec + pr.other_support * ism) / inc_base) if inc_base > 0 else 1.0
        itax = pr.indirect_tax * (inc_ratio ** CONS_ELAST if age >= 15 else 1.0)
        grow = (1 + p["g"]) ** ysa
        health = pr.health * cal["scale"]["health"] * (1 + p["health_extra"]) ** ysa * (1.0 if child else par["health"])
        educ = pr.education * cal["scale"]["education"]
        other = pr.other_support * ism
        if p["cost"] == "average":
            pub = cal["resid_exp_pc"]
        elif p["cost"] == "marginal":
            pub = cal["congestible_pc"]
        else:
            pub = 0.0
        if p["resid_rev"] == "per_capita":
            rrev = cal["resid_rev_pc"]
        elif p["resid_rev"] == "with_tax":  # company & other taxes follow direct tax paid
            rrev = cal["resid_rev"] / cal["totals"]["direct_tax"] * dtax
        else:
            rrev = 0.0
        net = (dtax + itax + rrev - nzs_rec - other - health - educ - pub) * grow
        disc = (1 + p["r"]) ** -ysa
        npv += alive * net * disc
        rows.append((age, ysa, alive, net))
        stay = 1 - (emigration_hazard(ysa, not comparator) if p["emigration"] else 0.0)
        alive *= (1 - Q[age]) * stay
        if alive < 1e-6:
            break
    return npv, nzs_age, rows


def cross_section_net(prof, cal, typ="NZ-born comparator", ysa=10, **kw):
    """Annual net contribution by age for a given type at a given years-since-arrival (for checks)."""
    out = {}
    for a in AGES:
        _, _, rows = lifetime(max(a - ysa, 0), typ, prof, cal, g=0.0, r=0.0, emigration=False, **kw)
        k = min(a - max(a - ysa, 0), len(rows) - 1)
        out[a] = rows[k][3]
    return pd.Series(out)


# ---------------------------------------------------------------- 6. runs
SUB_MAP = {"Skilled Migrant": "Skilled principal", "SMC Skilled Residence": "Skilled principal",
           "Green List": "Skilled principal", "Straight to Residence": "Skilled principal",
           "Residence from Work": "Skilled principal", "2021 Resident Visa": "Skilled principal",
           "Partnership": "Partnership", "Partnership Deferral Family": "Partnership",
           "Partnership Deferral Skilled": "Partnership",
           "Parent": "Parent", "Parent Retirement": "Parent",
           "Samoa Quota": "Pacific quota", "Pacific Access": "Pacific quota",
           "Refugee Quota": "Refugee quota", "Refugee Family Support Tiers": "Refugee quota"}
AGE_SPREAD = {"0-19 Years": range(0, 20), "20-29 Years": range(20, 30), "30-39 Years": range(30, 40),
              "40-49 Years": range(40, 50), "50-59 Years": range(50, 60), "60-64 Years": range(60, 65),
              "65+ Years": range(65, 76)}
SKILLED_SPLIT = ("20-29 Years", "30-39 Years", "40-49 Years", "50-59 Years")  # 50/50 principal/secondary
GROUPS = {"0-14": range(0, 15), "15-29": range(15, 30), "30-64": range(30, 65), "65-*": range(65, MAXAGE + 1)}


def load_approvals():
    rd = pd.read_csv(ROOT / "processed/residence_decisions_by_age_gender_monthly.csv")
    rd = rd[rd.decision == "Approved"].copy()
    rd["type"] = rd.substream.map(SUB_MAP)
    return rd.dropna(subset=["type"])


def run_grid(A, cal, **kw):
    g = [dict(type=t, age_at_arrival=a, npv=lifetime(a, t, A, cal, **kw)[0]) for t in TYPES for a in range(0, 81)]
    return pd.DataFrame(g)


def cell_value(npv_c, typ, ar):
    ages = AGE_SPREAD[ar]
    v = np.mean([npv_c[(typ, a)] for a in ages])
    if typ == "Skilled principal" and ar in SKILLED_SPLIT:
        v = 0.5 * v + 0.5 * np.mean([npv_c[("Skilled secondary", a)] for a in ages])
    return v


def cohort(grid, rd):
    npv_c = grid.set_index(["type", "age_at_arrival"]).npv
    coh = pd.DataFrame([dict(type=t, age_range=ar, people=n, mean_npv=cell_value(npv_c, t, ar))
                        for (t, ar), n in rd.groupby(["type", "age_range"]).people.sum().items()])
    tot = coh.people.sum()
    return coh, float((coh.people * coh.mean_npv).sum() / tot), float(coh[coh.mean_npv < 0].people.sum() / tot)


def breakeven(grid, typ, lo=18):
    g = grid[(grid.type == typ) & (grid.age_at_arrival >= lo)]
    pos = g[g.npv > 0]
    return int(pos.age_at_arrival.max()) if len(pos) else np.nan


def census_stock():
    c = pd.read_csv(ROOT / "raw/figurenz_district/census_birthplace_age_TA_2013_2018_2023.csv")
    c = c[(c.Unit == "Count") & (c["Territorial authority"] == "New Zealand") & (c.Birthplace.isin(["New Zealand", "Overseas"]))]
    return {yr: c[c.Year == yr].pivot_table(index="Age group", columns="Birthplace", values="Value", aggfunc="sum")
            for yr in [2013, 2018, 2023]}


def group_mean(prof, series, rng):
    w = prof.loc[list(rng), "pop"]
    return float((series.loc[list(rng)] * w).sum() / w.sum())


def validate_tax_share(prof, stock):
    """Treasury AN 26/02: in 2024 the foreign-born were 32% of the population and paid 38% of market-income tax."""
    val = []
    for yr, cy in stock.items():
        dt = {bp: sum(cy.loc[g, bp] * group_mean(prof, prof.direct_tax, r) for g, r in GROUPS.items())
              for bp in ["New Zealand", "Overseas"]}
        pop_share = cy.loc[list(GROUPS), "Overseas"].sum() / cy.loc[list(GROUPS), ["New Zealand", "Overseas"]].sum().sum()
        val.append(dict(year=yr, overseas_pop_share=pop_share,
                        overseas_tax_share_age_only=dt["Overseas"] / (dt["Overseas"] + dt["New Zealand"]),
                        uplift_needed_to_hit_38pct=((0.38 / 0.62) / (dt["Overseas"] / dt["New Zealand"])) if yr == 2023 else np.nan))
    return pd.DataFrame(val)


def approvals_work_multiplier(rd):
    """Approvals-weighted long-run direct-tax multiplier of adult (20-64) migrants under the central parameters."""
    m = {t: TYPES[t]["emp"] * TYPES[t]["earn"] ** TAX_ELAST for t in TYPES}
    x = rd[rd.age_range.isin(["20-29 Years", "30-39 Years", "40-49 Years", "50-59 Years", "60-64 Years"])]
    w = x.groupby("type").people.sum()
    sk = x[(x.type == "Skilled principal") & x.age_range.isin(SKILLED_SPLIT)].people.sum()
    tot = sum(w[t] * m[t] for t in w.index) - 0.5 * sk * (m["Skilled principal"] - m["Skilled secondary"])
    return tot / w.sum(), m


def main():
    bins, prof = load_profiles()
    A = Arr(prof)
    cal = calibrate(bins)
    print("== Calibration (2018/19)")
    print(f"population in profiles: {cal['N']:,.0f}")
    for k, v in cal["totals"].items():
        print(f"  IDI-allocated {k:15s} ${v/1e9:6.2f}bn")
    print(f"  health scale {cal['scale']['health']:.3f}, education scale {cal['scale']['education']:.3f}")
    print(f"  core Crown revenue ${cal['revenue']/1e9:.1f}bn; residual (company tax etc) ${cal['resid_rev']/1e9:.1f}bn"
          f" = ${cal['resid_rev_pc']:,.0f}/person")
    print(f"  residual spending ${cal['resid_exp_pc']:,.0f}/person (pure public goods ${cal['pure_pc']:,.0f},"
          f" congestible ${cal['congestible_pc']:,.0f})")
    nz = cross_section_net(A, cal)
    bal = float((nz * prof["pop"]).sum())
    print(f"  implied core Crown balance (all residents, average cost): ${bal/1e9:.1f}bn "
          f"(actual revenue-expenses ${(cal['revenue']-cal['expenses'])/1e9:.1f}bn)")
    pd.DataFrame({"age": AGES, "net_per_person": nz.values}).to_csv(OUT / "annual_net_by_age_nz.csv", index=False)

    rd = load_approvals()
    stock = census_stock()
    val = validate_tax_share(prof, stock)
    val.to_csv(OUT / "validation_tax_share.csv", index=False)
    uplift = float(val.loc[val.year == 2023, "uplift_needed_to_hit_38pct"].iloc[0])
    wm, m = approvals_work_multiplier(rd)
    k_nz = uplift / wm
    print("\n== Validation vs Treasury AN 26/02 (foreign-born 32% of population, 38% of tax)")
    print(val.round(3).to_string())
    print("long-run direct-tax multipliers:", {k: round(v, 2) for k, v in m.items()})
    print(f"approvals-weighted adult multiplier (Australian-based central) {wm:.2f}; NZ stock implies {uplift:.2f};"
          f" NZ-calibrated work scale k = {k_nz:.2f}")

    scen = {
        "central (r 3%, average cost)": {},
        "NZ-calibrated earnings (Treasury 38% share)": dict(work_scale=k_nz),
        "r 2%": dict(r=0.02),
        "r 5%": dict(r=0.05),
        "marginal cost of public goods": dict(cost="marginal"),
        "company tax follows earnings": dict(resid_rev="with_tax"),
        "no onward emigration": dict(emigration=False),
        "old NZS rule (10 yrs)": dict(nzs_rule="old"),
        "health costs +1%/yr faster": dict(health_extra=0.01),
        "migrant earnings gaps 50% worse": dict(scale_mult=1.5),
        "child arrivals earn 15% less": dict(child_mult=0.85),
    }
    rows, coh_rows, grids = [], [], {}
    for name, kw in scen.items():
        grid = run_grid(A, cal, **kw)
        grids[name] = grid
        grid.assign(scenario=name).to_csv(OUT / f"grid_{len(grids):02d}.csv", index=False)
        coh, mean, neg = cohort(grid, rd)
        nzb = grid[(grid.type == "NZ-born comparator") & (grid.age_at_arrival == 0)].npv.iloc[0]
        coh_rows.append(dict(scenario=name, approvals_mean_npv=mean, share_in_negative_cells=neg, nz_newborn_npv=nzb,
                             **{f"mean_{t}": float((c.people * c.mean_npv).sum() / c.people.sum())
                                for t, c in coh.groupby("type")}))
        for t in TYPES:
            r = {"scenario": name, "type": t, "last_positive_age": breakeven(grid, t)}
            for a in [0, 10, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70]:
                r[a] = grid[(grid.type == t) & (grid.age_at_arrival == a)].npv.iloc[0]
            rows.append(r)
        if name.startswith("central"):
            coh.to_csv(OUT / "cohort_by_type_age_central.csv", index=False)
            grid.to_csv(OUT / "npv_by_age_type_central.csv", index=False)
    sc = pd.DataFrame(rows)
    sc.to_csv(OUT / "scenarios.csv", index=False)
    cs = pd.DataFrame(coh_rows)
    cs.to_csv(OUT / "scenario_cohort_summary.csv", index=False)
    pd.concat([g.assign(scenario=n) for n, g in grids.items()]).to_csv(OUT / "npv_grid_all_scenarios.csv", index=False)
    for f in OUT.glob("grid_*.csv"):
        f.unlink()

    # ---- Parent category & NZS rule
    pa = []
    for a in range(50, 76):
        new, nzs_new, _ = lifetime(a, "Parent", A, cal)
        old, nzs_old, _ = lifetime(a, "Parent", A, cal, nzs_rule="old")
        pa.append(dict(age_at_arrival=a, npv_new_rule=new, nzs_age_new=nzs_new, npv_old_rule=old, nzs_age_old=nzs_old))
    pa = pd.DataFrame(pa)
    pa.to_csv(OUT / "parent_nzs_rule.csv", index=False)
    par_year = rd[rd.type == "Parent"].groupby(rd.year_month.str[:4]).people.sum()
    par_age = rd[rd.type == "Parent"].groupby("age_range").people.sum()
    par_year.to_csv(OUT / "parent_approvals_by_year.csv")

    # ---- annual contribution of the 2013 migrant stock (BERL 2013: +$2.9bn)
    cy = stock[2013]
    ann = {}
    for label, up in {"age only (multipliers = 1)": 1.0, "with Treasury-implied tax uplift": uplift}.items():
        s_os = sum(cy.loc[g, "Overseas"] * (group_mean(prof, nz, r) + (up - 1) * group_mean(prof, prof.direct_tax, r))
                   for g, r in GROUPS.items())
        s_nz = sum(cy.loc[g, "New Zealand"] * group_mean(prof, nz, r) for g, r in GROUPS.items())
        ann[label] = dict(overseas_bn=s_os / 1e9, nz_born_bn=s_nz / 1e9,
                          overseas_per_person=s_os / cy.loc[list(GROUPS), "Overseas"].sum(),
                          nz_born_per_person=s_nz / cy.loc[list(GROUPS), "New Zealand"].sum())
    ann = pd.DataFrame(ann).T
    ann.to_csv(OUT / "annual_stock_contribution_2013.csv")

    pd.set_option("display.width", 250)
    print("\n== Lifetime NPV ($000) by age at arrival, central")
    show = sc[sc.scenario == "central (r 3%, average cost)"].set_index("type").drop(columns="scenario")
    print((show.drop(columns="last_positive_age") / 1000).round(0).to_string())
    print("\n== Lifetime NPV ($000), NZ-calibrated earnings")
    show = sc[sc.scenario.str.startswith("NZ-calibrated")].set_index("type").drop(columns="scenario")
    print((show.drop(columns="last_positive_age") / 1000).round(0).to_string())
    print("\n== Last adult arrival age with positive lifetime NPV")
    print(sc.pivot(index="scenario", columns="type", values="last_positive_age").to_string())
    print("\n== Cohort (residence approvals 2016-07 onward) by scenario")
    print(cs.round(3).to_string())
    print("\n== Parent: NPV under new vs old NZS rule")
    print(pa.set_index("age_at_arrival").iloc[::5].round(0).to_string())
    print("\nParent approvals by year:", par_year.to_dict(), "\nby age:", par_age.to_dict())
    print("\n== Annual net contribution of the 2013 census stock, 2018/19 policy & prices (BERL 2013: +$2.9bn)")
    print(ann.round(2).to_string())


if __name__ == "__main__":
    main()
