"""The one-page dashboard: two numbers a CFO and a compliance officer both
understand, plus a sensitivity table to argue with. Self-contained HTML,
house style, no frameworks."""

from __future__ import annotations

from html import escape
from pathlib import Path

from .sim import SimResult, simulate

CSS = """
:root{--ink:#1a202c;--sub:#5a6472;--line:#e2e8f0;--brand:#7c3aed;--brand-lt:#f1eafd;
--ok:#1a7f37;--ok-bg:#e8f5ec;--err:#b42318;--err-bg:#fdecea;--chip:#eef2f7}
*{box-sizing:border-box;margin:0}
body{font-family:'Segoe UI',system-ui,Arial,sans-serif;color:var(--ink);background:#f5f7fa;
padding:28px;line-height:1.5}
.wrap{max-width:960px;margin:0 auto}
header h1{font-size:24px;color:var(--brand)}
header .tag{color:var(--sub);font-size:13px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:16px 0}
.big{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px;
box-shadow:0 1px 2px rgba(16,24,40,.04)}
.big h2{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--sub)}
.big .num{font-size:34px;font-weight:800;margin-top:6px}
.big.bad .num{color:var(--err)}
.big.good .num{color:var(--ok)}
.big .sub2{font-size:12.5px;color:var(--sub);margin-top:4px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:14px 0}
.card h2{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--sub);margin-bottom:8px}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:7px 10px;text-align:right;border-bottom:1px solid #eef1f5}
th{color:var(--sub);font-size:11px;text-transform:uppercase;letter-spacing:.05em}
td:first-child,th:first-child{text-align:left}
.badge{display:inline-block;font-size:11px;font-weight:700;padding:2px 9px;border-radius:999px;
background:#102a43;color:#fff;text-transform:uppercase;letter-spacing:.04em}
footer{color:var(--sub);font-size:12px;margin-top:16px;border-top:1px solid var(--line);padding-top:10px}
"""


def _m(x: float) -> str:
    return f"${x / 1e6:,.1f}M" if abs(x) >= 1e6 else f"${x:,.0f}"


def render(r: SimResult, args_str: str) -> str:
    b, w = r.baseline, r.with_review
    avoided = b.recoupment - w.recoupment
    rows = []
    for u in (0.02, 0.04, 0.06, 0.08, 0.10, 0.12):
        s = simulate(n=r.enrollees, base_rate=r.base_rate, unsupported=u,
                     sample_size=r.sample_size)
        rows.append(f"<tr><td>{u:.0%} of codes unsupported</td>"
                    f"<td>{_m(s.baseline.recoupment)}</td>"
                    f"<td>{_m(s.with_review.recoupment)}</td>"
                    f"<td>{_m(s.baseline.recoupment - s.with_review.recoupment)}</td></tr>")

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>AuditReady — RADV exposure</title><style>{CSS}</style></head><body><div class="wrap">
<header><h1>AuditReady</h1><span class="tag">RADV exposure simulator · synthetic contract ·
{r.enrollees:,} enrollees · {r.total_hccs:,} HCCs submitted · annual payment {_m(r.annual_payment)} ·
every number reproducible: <code>{escape(args_str)}</code></span></header>

<div class="grid">
<div class="big bad"><h2>Extrapolated recoupment — no pre-submission review</h2>
<div class="num">{_m(b.recoupment)}</div>
<div class="sub2">CMS samples {r.sample_size} enrollees, finds a {b.sample_error_rate:.1%} payment-error
rate, and projects it across the contract year. This letter arrives every year now.</div></div>
<div class="big good"><h2>With AI-assisted review before submission</h2>
<div class="num">{_m(w.recoupment)}</div>
<div class="sub2">{w.flags_confirmed:,} unsupported codes corrected or deleted proactively
({w.flags_raised:,} flags → human coders, ~{w.coder_hours:,.0f} coder-hours).
Exposure avoided: <b>{_m(avoided)}</b>.</div></div>
</div>

<div class="card"><h2>Ground truth in this simulation <span class="badge">known only because it's synthetic</span></h2>
<p style="font-size:13.5px">{r.unsupported_hccs:,} of {r.total_hccs:,} submitted HCCs
({r.unsupported_hccs / r.total_hccs:.1%}) lack chart support, worth {_m(r.true_overpayment)} in
risk-adjusted payment. In real life nobody knows this number — that is exactly the problem.
The review's job is to find it before the auditor does; the honest move is deleting it either way.</p></div>

<div class="card"><h2>Sensitivity — argue with the assumptions by changing them</h2>
<table><tr><th>If the truth is…</th><th>Exposure, no review</th><th>With review</th><th>Avoided</th></tr>
{''.join(rows)}</table></div>

<footer>Simplified model for discussion: flat base rate, constant demographic RAF, uniform
unsupported probability, single-year extrapolation, no appeals, no fees or interest. All data
synthetic. Not actuarial, legal, or compliance advice. github.com/musharraf3/auditready</footer>
</div></body></html>"""


def write_dashboard(r: SimResult, args_str: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(r, args_str), encoding="utf-8")
    return out
