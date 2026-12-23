"""NZ goods trade by partner, annual, UN Comtrade public preview endpoint (no key; max 500 rows per call).

The files are not in the repository because of UN Comtrade's re-dissemination terms. Files already present are kept."""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests
OUT = Path(__file__).resolve().parents[2] / "raw" / "un_comtrade"; OUT.mkdir(parents=True, exist_ok=True)
def get(a):
    y, f = a; p = OUT / f"nz_{f}_{y}.json"
    if p.exists(): return f"{y}{f} cached"
    for k in range(5):
        try:
            r = requests.get("https://comtradeapi.un.org/public/v1/preview/C/A/HS", timeout=90,
                params=dict(reporterCode=554, period=y, cmdCode="TOTAL", flowCode=f, partner2Code=0, motCode=0, customsCode="C00"))
            if r.status_code == 429: time.sleep(5*(k+1)); continue
            r.raise_for_status(); d = r.json()
            if not d.get("data"): return f"{y}{f} EMPTY {str(d)[:100]}"
            assert d["count"] < 500; p.write_text(json.dumps(d)); return f"{y}{f} {d['count']}"
        except Exception as e: err = str(e)[:100]; time.sleep(3)
    return f"{y}{f} FAILED {err if 'err' in dir() else '429'}"
with ThreadPoolExecutor(2) as ex:
    M = list(ex.map(get, [(y, f) for y in range(2024, 2006, -1) for f in "XM"])); print(*M, sep="\n")
A = OUT/"partnerAreas.json"
if not A.exists(): r = requests.get("https://comtradeapi.un.org/files/v1/app/reference/partnerAreas.json", timeout=60); r.raise_for_status(); A.write_bytes(r.content)
sys.exit(any("FAILED" in m or "EMPTY" in m for m in M))
