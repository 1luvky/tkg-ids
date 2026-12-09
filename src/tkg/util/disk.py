"""Free-disk check before downloads (prompt section 0, rule 5)."""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def free_gb(path: str | Path) -> float:
    p = Path(path)
    while not p.exists():
        p = p.parent
    return shutil.disk_usage(p).free / 1e9


def require_free(path: str | Path, need_gb: float) -> bool:
    """Print the requirement and return False if there is not enough space."""
    have = free_gb(path)
    if have < need_gb:
        print(f"[disk] need >= {need_gb:.0f} GB free at {path}, have {have:.1f} GB. "
              f"Free up space or point paths.data at a larger volume.", file=sys.stderr)
        return False
    print(f"[disk] ok: {have:.1f} GB free at {path} (need {need_gb:.0f} GB)")
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default="data")
    ap.add_argument("--need-gb", type=float, default=80)
    a = ap.parse_args()
    sys.exit(0 if require_free(a.path, a.need_gb) else 1)
