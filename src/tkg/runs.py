"""Run bookkeeping (prompt section 0, rule 1).

Every experiment run gets a directory ``runs/<exp>/<run_id>/`` with a
``meta.json`` holding run ID, config hash, git commit (and dirty flag), seed and
the full merged config. Exported numbers must be computed from these runs.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path

from tkg.config import REPO_ROOT, config_hash


def git_commit() -> tuple[str, bool]:
    """Return (commit sha or 'nogit', dirty flag)."""
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True,
                             text=True, check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                                    cwd=REPO_ROOT, capture_output=True, text=True).stdout.strip())
        return sha, dirty
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "nogit", True


@dataclass
class RunMeta:
    exp: str
    seed: int | None
    config: dict
    run_id: str = ""
    config_hash: str = ""
    git_commit: str = ""
    git_dirty: bool = True
    started_utc: float = field(default_factory=time.time)
    host: str = field(default_factory=platform.node)
    python: str = field(default_factory=platform.python_version)
    status: str = "running"

    def __post_init__(self) -> None:
        self.config_hash = config_hash(self.config)
        self.git_commit, self.git_dirty = git_commit()
        if not self.run_id:
            ts = time.strftime("%Y%m%dT%H%M%S", time.gmtime(self.started_utc))
            self.run_id = f"{self.exp}-{ts}-{self.config_hash[:8]}-s{self.seed}-{uuid.uuid4().hex[:6]}"


def start_run(exp: str, cfg: dict, seed: int | None = None, runs_dir: str | Path | None = None) -> tuple[RunMeta, Path]:
    """Create the run directory and write ``meta.json``; return (meta, dir)."""
    meta = RunMeta(exp=exp, seed=seed, config=cfg)
    base = Path(runs_dir or (REPO_ROOT / cfg.get("paths", {}).get("runs", "runs")))
    d = base / exp / meta.run_id
    d.mkdir(parents=True, exist_ok=False)
    _write(meta, d)
    return meta, d


def finish_run(meta: RunMeta, d: Path, status: str = "ok") -> None:
    """Mark a run finished ('ok' or 'failed'); failed runs are kept, never deleted."""
    meta.status = status
    _write(meta, d)


def _write(meta: RunMeta, d: Path) -> None:
    tmp = d / "meta.json.tmp"
    tmp.write_text(json.dumps(asdict(meta), indent=2, sort_keys=True, default=str))
    os.replace(tmp, d / "meta.json")
