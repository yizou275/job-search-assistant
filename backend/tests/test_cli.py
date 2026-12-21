import pytest

from app import cli


def run(monkeypatch, path):
    monkeypatch.setattr("sys.argv", ["cli", str(path)])
    cli.main()


def test_prints_a_result(monkeypatch, capsys, tmp_path):
    (tmp_path / "jd.txt").write_text("A job", encoding="utf-8")
    run(monkeypatch, tmp_path / "jd.txt")
    assert '"verdict"' in capsys.readouterr().out


@pytest.mark.parametrize("content", [b"", b"  \n", b"\xff\xfe", None], ids=["empty", "blank", "encoding", "missing"])
def test_bad_input_exits_with_a_message(monkeypatch, capsys, tmp_path, content):
    path = tmp_path / "jd.txt"
    if content is not None:
        path.write_bytes(content)
    with pytest.raises(SystemExit) as exit_info:
        run(monkeypatch, path)
    assert exit_info.value.code == 2
    assert "error:" in capsys.readouterr().err
