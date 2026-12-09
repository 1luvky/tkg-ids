"""Configuration loading (prompt section 0, rule 1; report section 6.4).

Every tunable lives in ``configs/default.yaml``. An experiment config is deep-merged
on top, then ``key.path=value`` overrides. The canonical SHA-256 of the merged
config is logged with every run so that each number is traceable.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = REPO_ROOT / "configs" / "default.yaml"


def deep_merge(base: dict, override: dict) -> dict:
    """Return a new dict: ``override`` merged into ``base`` recursively."""
    out = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def apply_override(cfg: dict, dotted: str) -> dict:
    """Apply one ``a.b.c=value`` override; the value is parsed as YAML."""
    if "=" not in dotted:
        raise ValueError(f"override must be key=value, got {dotted!r}")
    key, raw = dotted.split("=", 1)
    parts = key.strip().split(".")
    out = copy.deepcopy(cfg)
    node = out
    for p in parts[:-1]:
        if p not in node or not isinstance(node[p], dict):
            raise KeyError(f"unknown config section {key!r}")
        node = node[p]
    if parts[-1] not in node:
        raise KeyError(f"unknown config key {key!r} (add it to default.yaml first)")
    node[parts[-1]] = yaml.safe_load(raw)
    return out


def load_config(exp: str | Path | None = None, overrides: list[str] | None = None,
                base: str | Path = DEFAULT_CONFIG) -> dict:
    """Load default config, merge an optional experiment file, apply overrides."""
    with open(base) as f:
        cfg = yaml.safe_load(f) or {}
    if exp is not None:
        with open(exp) as f:
            cfg = deep_merge(cfg, yaml.safe_load(f) or {})
    for o in overrides or []:
        cfg = apply_override(cfg, o)
    return cfg


def config_hash(cfg: dict) -> str:
    """Canonical, order-independent short hash of a config dict."""
    canon = json.dumps(cfg, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canon.encode()).hexdigest()[:16]
