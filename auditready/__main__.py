"""CLI.

  python -m auditready                                   # defaults, prints summary
  python -m auditready --unsupported 0.05 --recall 0.9   # argue with the model
  python -m auditready --html dashboard.html             # write the dashboard
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .sim import simulate


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="auditready", description=__doc__)
    ap.add_argument("--enrollees", type=int, default=20000)
    ap.add_argument("--base-rate", type=float, default=1050.0,
                    help="monthly base payment per 1.0 RAF (default 1050)")
    ap.add_argument("--unsupported", type=float, default=0.08,
                    help="probability a submitted HCC lacks chart support (default 0.08)")
    ap.add_argument("--sample", type=int, default=200,
                    help="RADV sample size, 35-200 in practice (default 200)")
    ap.add_argument("--recall", type=float, default=0.80,
                    help="share of unsupported codes the AI review catches (default 0.80)")
    ap.add_argument("--precision", type=float, default=0.60,
                    help="share of AI flags that are truly unsupported (default 0.60)")
    ap.add_argument("--minutes-per-flag", type=float, default=12.0)
    ap.add_argument("--seed", type=int, default=2027)
    ap.add_argument("--html", type=str, default=None,
                    help="also write the one-page dashboard to this path")
    args = ap.parse_args(argv)

    r = simulate(n=args.enrollees, base_rate=args.base_rate,
                 unsupported=args.unsupported, sample_size=args.sample,
                 recall=args.recall, precision=args.precision,
                 minutes_per_flag=args.minutes_per_flag, seed=args.seed)
    b, w = r.baseline, r.with_review

    def m(x: float) -> str:
        return f"${x / 1e6:,.2f}M" if abs(x) >= 1e6 else f"${x:,.0f}"

    print("=" * 68)
    print(f"AuditReady — synthetic contract, {r.enrollees:,} enrollees, "
          f"{r.total_hccs:,} HCCs, annual payment {m(r.annual_payment)}")
    print(f"ground truth (synthetic): {r.unsupported_hccs:,} HCCs "
          f"({r.unsupported_hccs / r.total_hccs:.1%}) lack support = "
          f"{m(r.true_overpayment)} overpayment")
    print("=" * 68)
    print(f"RADV audit, sample of {r.sample_size}:")
    print(f"  no pre-submission review : error {b.sample_error_rate:5.1%} → "
          f"extrapolated recoupment {m(b.recoupment)}")
    print(f"  AI review + human coders : error {w.sample_error_rate:5.1%} → "
          f"extrapolated recoupment {m(w.recoupment)}")
    print(f"  exposure avoided: {m(b.recoupment - w.recoupment)}  "
          f"({w.flags_confirmed:,} codes fixed proactively, {w.flags_raised:,} flags, "
          f"~{w.coder_hours:,.0f} coder-hours)")
    print("=" * 68)
    print("All synthetic. Change any assumption with a flag; run --help.")

    if args.html:
        from .dashboard import write_dashboard
        argv_str = "python -m auditready " + " ".join(
            f"--{k.replace('_', '-')} {v}" for k, v in vars(args).items()
            if v is not None and k != "html")
        path = write_dashboard(r, argv_str, Path(args.html))
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
