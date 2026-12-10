"""Render paper/paper.template.md -> paper/paper.md (and EXECUTIVE_SUMMARY.template.md, LINKEDIN_POST.template.md)
by substituting {{key}} facts from src/paper/facts.py, then build HTML (pandoc) and PDF (Chromium print of the
HTML; skipped with a message if unavailable).

Generated appendix blocks: {{APPENDIX_ASSUMPTIONS}} from config/assumptions.yaml, {{APPENDIX_LEDGER}} from facts.
"""
from __future__ import annotations

import re
import shutil
import subprocess

from src.paper.facts import build
from src.utils.config import assumptions
from src.utils.io import ROOT

PAPER = ROOT / "paper"
TEMPLATES = [(PAPER / "paper.template.md", PAPER / "paper.md"),
             (ROOT / "EXECUTIVE_SUMMARY.template.md", ROOT / "EXECUTIVE_SUMMARY.md"),
             (ROOT / "LINKEDIN_POST.template.md", ROOT / "LINKEDIN_POST.md"),
             (ROOT / "README.template.md", ROOT / "README.md")]
PH = re.compile(r"\{\{([A-Za-z0-9_]+)\}\}")


def _fmt(v):
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)


def assumptions_table() -> str:
    rows = ["| Block | Parameter | Value | Range | Label | Rationale / source |", "|---|---|---|---|---|---|"]

    def walk(block, d):
        for k, v in d.items():
            if isinstance(v, dict) and "value" in v:
                rat = str(v.get("rationale", v.get("source", ""))).replace("|", "/").replace("\n", " ")
                if len(rat) > 220:
                    rat = rat[:217] + "..."
                rng = v.get("range", "")
                rng = f"{_fmt(rng[0])} to {_fmt(rng[1])}" if isinstance(rng, list) and len(rng) == 2 else ""
                val = v["value"]
                val = "derived" if val is None else (_fmt(val) if not isinstance(val, (dict, list)) else "see config")
                rows.append(f"| {block} | {k} | {val} | {rng} | {v.get('label', '')} | {rat} |")
            elif isinstance(v, dict):
                walk(f"{block}.{k}", v)

    for b, d in assumptions().items():
        if isinstance(d, dict):
            walk(b, d)
    return ("All values live in `config/assumptions.yaml` (rationale text truncated here). Liquidity player "
            "types are listed in full in the config.\n\n" + "\n".join(rows))


def ledger(F) -> str:
    rows = ["| Key | Value | Label | Source (outputs/tables unless noted) |", "|---|---|---|---|"]
    rows += [f"| `{k}` | {f.text} | {f.label} | {f.source} |" for k, f in F.items()]
    return ("Every number substituted into this paper from the model outputs, with its label and source table. "
            "Literal numbers in the text (e.g. the $258.2M cap) are SOURCED facts from `config/sources.yaml` and "
            "`paper/fact_check.md` or ASSUMED values from `config/assumptions.yaml`; `src/paper/audit.py` checks "
            "both.\n\n" + "\n".join(rows))


def render_text(template: str, F=None) -> str:
    F = F or build()
    extra = {}
    if "{{APPENDIX_ASSUMPTIONS}}" in template:
        extra["APPENDIX_ASSUMPTIONS"] = assumptions_table()
    if "{{APPENDIX_LEDGER}}" in template:
        extra["APPENDIX_LEDGER"] = ledger(F)

    def sub(m):
        k = m.group(1)
        if k in extra:
            return extra[k]
        if k not in F:
            raise KeyError(f"unknown fact {{{{{k}}}}}")
        return F[k].text

    return PH.sub(sub, template)


def render_all(F=None) -> dict:
    F = F or build()
    out = {}
    for src, dst in TEMPLATES:
        if src.exists():
            txt = render_text(src.read_text(), F)
            dst.write_text(txt)
            out[dst] = txt
    return out


def build_outputs():
    """paper.md -> paper.html (pandoc, citeproc, self-contained) -> paper.pdf (Chromium print)."""
    if not shutil.which("pandoc"):
        print("pandoc not found: paper.md only")
        return
    css = PAPER / "paper.css"
    cmd = ["pandoc", "paper.md", "-o", "paper.html", "--standalone", "--embed-resources", "--citeproc",
           "--toc", "--toc-depth=1", f"--css={css.name}", "--resource-path=.:..",
           "--metadata", "lang=en"]
    subprocess.run(cmd, cwd=PAPER, check=True)
    print("paper/paper.html written")
    node = shutil.which("node")
    js = ROOT / "src" / "paper" / "print_pdf.js"
    r = subprocess.run([node, str(js), str(PAPER / "paper.html"), str(PAPER / "paper.pdf")], capture_output=True,
                       text=True) if node else None
    if r is not None and r.returncode == 0:
        print("paper/paper.pdf written (Chromium print of the HTML)")
    else:
        print(f"PDF skipped ({'node not found' if r is None else r.stderr.strip()[:200]}); HTML is the reference")


def linkedin_words(txt: str) -> int:
    body = txt.split("\n---\n")[1] if "\n---\n" in txt else txt
    return len(re.findall(r"\S+", body))


def main(offline: bool = False):
    out = render_all()
    li = ROOT / "LINKEDIN_POST.md"
    if li in out:
        print(f"LinkedIn post body: {linkedin_words(out[li])} words (target 250-300)")
    pm = out.get(PAPER / "paper.md", "")
    print(f"paper body (to References): {len(re.findall(r'\S+', pm.split('# References')[0]))} words")
    build_outputs()


if __name__ == "__main__":
    main()
