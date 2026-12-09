import json

from tkg.config import load_config
from tkg.runs import finish_run, start_run


def test_run_meta_written(tmp_path):
    cfg = load_config()
    meta, d = start_run("exp0", cfg, seed=3, runs_dir=tmp_path)
    m = json.loads((d / "meta.json").read_text())
    assert m["seed"] == 3 and m["config_hash"] == meta.config_hash and m["status"] == "running"
    assert m["git_commit"]
    finish_run(meta, d, "failed")
    assert json.loads((d / "meta.json").read_text())["status"] == "failed"
