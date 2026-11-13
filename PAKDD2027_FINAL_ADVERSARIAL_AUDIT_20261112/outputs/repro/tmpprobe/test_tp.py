def test_uses_tmp_path(tmp_path):
    p = tmp_path / "a.txt"
    p.write_text("ok")
    assert p.read_text() == "ok"
