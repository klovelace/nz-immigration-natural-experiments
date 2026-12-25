"""Rerun the whole study, Tests A-W, in dependency order.

Usage:  python replicate.py            # everything
        python replicate.py C E H      # only some tests (plus the shared build steps)

Each step runs as its own process from the repository root. A step that fails is
reported and the run continues, so one missing input does not stop the rest.
Test E's household microdata step needs the World Bank LTIMS files, which are not
redistributed here (see README); it is skipped with a note when they are absent.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A = "analysis"

BUILD = [
    "build_tables.py",          # processed/ tables from raw Stats NZ / MBIE files (imports economy.py)
    f"{A}/prepare_inputs.py",
]
STEPS = {
    "A": ["test_a/build_panel.py", "test_a/models.py", "test_a/supplement.py", "test_a/charts.py"],
    "B": ["test_b/build_panel.py", "test_b/models.py", "test_b/build_regional.py",
          "test_b/models_regional.py", "test_b/charts.py", "test_b/charts_regional.py"],
    "C": ["test_c/lifetime_model.py", "test_c/charts.py"],
    "D": ["test_d/build_panel.py", "test_d/models.py", "test_d/sensitivity.py", "test_d/charts.py"],
    "E": ["test_e/ballot_fiscal.py", "test_e/microdata.py", "test_e/charts.py", "test_e/charts_microdata.py"],
    "F": ["test_f/build_panel.py", "test_f/models.py", "test_f/charts.py"],
    "G": ["test_g/brain_gain.py", "test_g/charts.py"],
    "H": ["test_h/transtasman.py", "test_h/charts.py"],
    "I": ["test_i/build_exposure.py", "test_i/models.py", "test_i/charts.py"],
    "J": ["test_j/crime.py"],
    "K": ["test_k/firms.py"],
    "L": ["test_l/schools.py"],
    "M": ["test_m/upgrading.py"],
    "N": ["test_n/trust.py"],
    "O": ["test_o/second_gen.py"],
    "P": ["test_p/housing_supply.py"],
    "Q": ["test_q/push_iv.py", "test_q/synth_border.py"],
    "R": ["test_r/leaveout_push.py", "test_r/tasman_policy.py"],
    "S": ["test_s/models.py", "test_s/checks.py"],
    "T": ["test_t/fetch_trade.py", "test_t/models.py"],   # fetch needs internet the first time (UN Comtrade)
    "U": ["test_u/models.py"],
    "V": ["test_v/models.py"],
    "W": ["test_w/make_crosswalk.py", "test_w/power.py", "test_w/post.py", "test_w/chart.py",
          "test_w/make_unit_map.py", "test_w/vacancies.py", "test_w/chart_vacancies.py"],
}
CHARTS = ["small_sample_inference.py", "charts_jkmn.py", "charts_lo.py", "charts_pq.py", "charts_r.py", "synthesis_chart.py"]
NEEDS_MICRODATA = {"test_e/microdata.py", "test_e/charts_microdata.py"}
MICRODATA = ROOT / "raw" / "world bank" / "WLD_2013_LTIMS_v01_M_CSV"


def run(script: str) -> bool:
    t = time.time()
    r = subprocess.run([sys.executable, "-W", "ignore", str(ROOT / script)], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = r.returncode == 0
    print(f"{'ok  ' if ok else 'FAIL'} {script}  ({time.time() - t:.0f}s)", flush=True)
    if not ok:
        print("     " + "\n     ".join((r.stderr or r.stdout).strip().splitlines()[-6:]), flush=True)
    return ok


def main(tests: list[str]) -> int:
    tests = [t.upper() for t in tests] or list(STEPS)
    failed = []
    plan = BUILD + [f"{A}/{s}" for t in tests for s in STEPS[t]]
    if not tests or set(tests) == set(STEPS) or {"J", "K", "L", "M", "N", "O", "P", "Q", "R"} & set(tests):
        plan += [f"{A}/{c}" for c in CHARTS]
    for script in plan:
        if script.removeprefix(f"{A}/") in NEEDS_MICRODATA and not MICRODATA.exists():
            print(f"skip {script}  (World Bank LTIMS microdata not present; see README)")
            continue
        if not run(script):
            failed.append(script)
    print(f"\n{len(plan) - len(failed)} of {len(plan)} steps succeeded." + (f" Failed: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
