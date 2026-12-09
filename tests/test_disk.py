from tkg.util.disk import require_free


def test_require_free(tmp_path):
    assert require_free(tmp_path, 0.0)
    assert not require_free(tmp_path, 1e9)
