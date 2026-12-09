import pytest
import yaml

from tkg.config import apply_override, config_hash, deep_merge, load_config


def test_default_loads_and_has_core_sections():
    cfg = load_config()
    for k in ("kafka", "neo4j", "window", "detect", "llm", "verify"):
        assert k in cfg
    assert cfg["kafka"]["partitions"] == 3
    assert cfg["llm"]["temperature"] == 0


def test_override_parses_yaml_and_rejects_unknown_keys():
    cfg = load_config(overrides=["window.W_min=5", "replay.alpha=10"])
    assert cfg["window"]["W_min"] == 5 and cfg["replay"]["alpha"] == 10
    with pytest.raises(KeyError):
        apply_override(cfg, "window.typo=1")


def test_exp_file_merges(tmp_path):
    p = tmp_path / "exp.yaml"
    p.write_text(yaml.safe_dump({"window": {"W_min": 60}}))
    cfg = load_config(exp=p)
    assert cfg["window"]["W_min"] == 60 and cfg["window"]["slide_s"] == 60


def test_hash_is_order_independent_and_sensitive():
    a = {"x": 1, "y": {"z": 2}}
    b = {"y": {"z": 2}, "x": 1}
    assert config_hash(a) == config_hash(b)
    assert config_hash(a) != config_hash(deep_merge(a, {"y": {"z": 3}}))
