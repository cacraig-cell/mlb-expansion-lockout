"""Number audit for paper/paper.md, EXECUTIVE_SUMMARY.md and LINKEDIN_POST.md. Exit code 1 on any failure.

Checks
  1. STALE: each rendered file equals a fresh render of its template from the current outputs/tables. Every
     {{fact}} is read directly from a table (src/paper/facts.py), so this catches any number that has drifted
     from the outputs.
  2. UNTRACED: every literal number typed into a template (outside {{facts}}) must match, at its displayed
     precision, a value in outputs/tables/*.csv, outputs/figures/data/*.csv, data/processed/cbt_payroll.csv,
     config/*.yaml or paper/fact_check.md (the SOURCED ledger), or be a year / section / figure reference, or be
     listed with a reason in paper/audit_whitelist.yaml.
  3. LEDGER: each fact names an existing source table.
Limitation: check 2 matches values, not meanings: a small integer will usually find some match. Check 1 is the
strict one, which is why every model result in the paper is a {{fact}}.
"""
from __future__ import annotations

import re
import sys

import numpy as np
import pandas as pd
import yaml

from src.paper.facts import build
from src.paper.render import PH, TEMPLATES, render_text
from src.utils.io import FIGURES, PROCESSED, ROOT, TABLES

NUM = re.compile(r"(?<![\w.\-/])([-−]?)\$?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?![\w.]*\.(?:png|csv|py|md|yaml))")
CONTEXT_OK = re.compile(r"(Section|Sections|Figure|Figures|Appendix|Phase|p\.|Art\.|step|Step|H|M|R|N =|Table)\s?$")
SCALES = (1, 100, 1e-3, 1e-6, 1e-9, 1e-2)


def allowed_values() -> dict[int, set[str]]:
    vals: list[float] = []
    files = list(TABLES.glob("*.csv")) + list((FIGURES / "data").glob("*.csv")) + [PROCESSED / "cbt_payroll.csv"]
    for f in files:
        try:
            d = pd.read_csv(f)
        except Exception:  # noqa: BLE001
            continue
        num = d.select_dtypes("number").to_numpy(dtype=float).ravel()
        vals.extend(num[np.isfinite(num)].tolist())
        # numbers inside text cells (notes, ranges)
        for c in [c for c in d.columns if not pd.api.types.is_numeric_dtype(d[c])]:
            for t in d[c].dropna().astype(str).unique()[:500]:
                vals.extend(float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", t)
                            if x.replace(",", "").replace(".", "").isdigit())
    for f in list((ROOT / "config").glob("*.yaml")) + [ROOT / "paper" / "fact_check.md"]:
        txt = f.read_text()
        for x in re.findall(r"\d[\d,]*\.?\d*", txt):
            try:
                vals.append(float(x.replace(",", "").rstrip(".")))
            except ValueError:
                pass
    v = np.abs(np.array(vals))
    out: dict[int, set[str]] = {}
    for d in range(4):
        s = set()
        for sc in SCALES:
            s.update(f"{x:.{d}f}" for x in np.round(v * sc, d))
        out[d] = s
    return out


def whitelist() -> dict[str, str]:
    p = ROOT / "paper" / "audit_whitelist.yaml"
    return yaml.safe_load(p.read_text()) or {} if p.exists() else {}


def literal_tokens(template: str):
    t = re.sub(r"^---.*?---", "", template, flags=re.S)           # front matter
    t = PH.sub(" ", t)                                               # facts are checked by STALE
    t = re.sub(r"`[^`]*`", " ", t)                                   # code / file names
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", lambda m: m.group(0).split("](")[0], t)   # keep caption, drop path
    t = re.sub(r"\[@[^\]]*\]|\[-@[^\]]*\]", " ", t)                  # citations
    for m in NUM.finditer(t):
        yield m, t


def check() -> int:
    F = build()
    fails = []
    for src, dst in TEMPLATES:
        if not src.exists():
            continue
        fresh = render_text(src.read_text(), F)
        if not dst.exists() or dst.read_text() != fresh:
            fails.append(f"STALE: {dst.relative_to(ROOT)} differs from a fresh render (run src/paper/render.py)")
    for k, f in F.items():
        s = f.source.split(" ")[0]
        if s.endswith(".csv") and not (TABLES / s).exists():
            fails.append(f"LEDGER: fact {k} cites missing table {s}")
    allowed, wl = allowed_values(), whitelist()
    n_tok = 0
    for src, _ in TEMPLATES:
        if not src.exists():
            continue
        for m, t in literal_tokens(src.read_text()):
            n_tok += 1
            sign, intpart, dec = m.groups()
            raw = (intpart + (dec or "")).replace(",", "")
            d = len(dec) - 1 if dec else 0
            x = float(raw)
            pre = t[max(0, m.start() - 12):m.start()]
            if d == 0 and 1850 <= x <= 2060:
                continue                                             # years
            if CONTEXT_OK.search(pre):
                continue                                             # Section 6, Figure 3, H1, p. 77 ...
            if raw in wl or m.group(0) in wl:
                continue
            if d <= 3 and f"{x:.{d}f}" in allowed[d]:
                continue
            ctx = t[max(0, m.start() - 40):m.end() + 25].replace("\n", " ")
            fails.append(f"UNTRACED: {src.name}: '{m.group(0)}' in ...{ctx}...")
    print(f"audit: {len(F)} facts, {n_tok} literal numeric tokens checked, {len(fails)} failures")
    for f in fails:
        print("  " + f)
    return 1 if fails else 0


def main(offline: bool = False):
    if check():
        raise SystemExit("number audit failed: see UNTRACED/STALE lines above")


if __name__ == "__main__":
    sys.exit(check())
