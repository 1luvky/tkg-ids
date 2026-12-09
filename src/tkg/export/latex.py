"""LaTeX export (milestone M7). Writes tabular bodies and PDFs to report/results/.

Skeleton for now: lists which expected fragments exist. Exporters are added per
experiment as results become available; nothing is ever written by hand.
"""
from __future__ import annotations

from tkg.config import REPO_ROOT

EXPECTED = {
    "label_check": "tex", "exp1_detection": "tex", "exp1_incident": "tex",
    "exp2_latency": "tex", "exp2_latency_cdf": "pdf", "exp3_window": "tex",
    "exp3_tradeoff": "pdf", "exp4_grounding": "tex", "exp4_verifier": "tex",
    "exp4_example": "tex", "exp5_static_vs_stream": "tex", "testbed_summary": "tex",
}


def main() -> None:
    out = REPO_ROOT / "report" / "results"
    for name, ext in EXPECTED.items():
        f = out / f"{name}.{ext}"
        print(f"{'present' if f.exists() else 'pending':8s} {f.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
