"""一次読み（first-read）統合テスト: スタブCLIで経路・キャッシュ・forceを確かめる。

モデルは呼ばない（PAPER_FIRSTREAD をスタブに差し替える）。
"""
import importlib.util
import json
import sys
from pathlib import Path

import pytest


def _load_sourcebook_pkg():
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "_sb_test_pkg", root / "__init__.py", submodule_search_locations=[str(root)])
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "_sb_test_pkg"
    mod.__path__ = [str(root)]
    sys.modules["_sb_test_pkg"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture()
def isolated_data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    data_dir = tmp_path / "sourcebook_data"
    data_dir.mkdir()
    monkeypatch.setenv("SOURCEBOOK_DATA_DIR", str(data_dir))
    return data_dir


def _stub_cli(tmp_path: Path) -> Path:
    """report.json と *.report.md を書くだけの偽 CLI（呼び出し回数を記録する）。"""
    counter = tmp_path / "calls.txt"
    stub = tmp_path / "stub_firstread.py"
    stub.write_text(
        "import json, sys, pathlib\n"
        "out = pathlib.Path(sys.argv[sys.argv.index('--out') + 1])\n"
        "out.mkdir(parents=True, exist_ok=True)\n"
        "pathlib.Path(%r).open('a').write('x')\n"
        "(out / 'report.json').write_text(json.dumps({\n"
        "  'documents': [{'title': 'Stub Paper', 'biblio': {'title': 'Stub Paper', 'year': '2026'},\n"
        "                 'claim': 'stub claim', 'numbers': ['1'], 'limits': ['l'],\n"
        "                 'questions': ['q1'], 'sources': ['s1', 's2'], 'pages': 3}],\n"
        "  'model': 'stub-model', 'generated': '2026-01-01'}), encoding='utf-8')\n"
        "(out / 'stub.report.md').write_text('# Stub\\n\\n## CLAIM\\nstub\\n', encoding='utf-8')\n"
        % str(counter), encoding="utf-8")
    return stub


def test_first_read_runs_caches_and_forces(isolated_data_dir: Path, tmp_path: Path,
                                           monkeypatch: pytest.MonkeyPatch) -> None:
    pkg = _load_sourcebook_pkg()
    store, firstread = pkg.store, pkg.firstread
    stub = _stub_cli(tmp_path)
    monkeypatch.setenv("PAPER_FIRSTREAD", str(stub))

    nb = store.create_notebook("First read test")["id"]
    src = store.add_source(nb, "paper", "text", kind="pdf",
                           raw_bytes=b"%PDF-1.4\n% stub\n", raw_ext="pdf")
    sid = src["id"]

    out = firstread.run(nb, sid)
    assert out["cached"] is False
    assert out["claim"] == "stub claim"
    assert out["quotes"] == 2 and out["pages"] == 3
    assert out["markdown"].startswith("# Stub")
    assert (isolated_data_dir / "notebooks" / nb / "sources" / sid / "firstread.json").is_file()

    again = firstread.run(nb, sid)
    assert again["cached"] is True
    assert (tmp_path / "calls.txt").read_text() == "x"      # 2回目はCLIを呼ばない

    forced = firstread.run(nb, sid, force=True)
    assert forced["cached"] is False
    assert (tmp_path / "calls.txt").read_text() == "xx"     # forceは呼び直す


def test_first_read_without_pdf_raises(isolated_data_dir: Path,
                                       monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    pkg = _load_sourcebook_pkg()
    store, firstread = pkg.store, pkg.firstread
    monkeypatch.setenv("PAPER_FIRSTREAD", str(_stub_cli(tmp_path)))
    nb = store.create_notebook("No pdf")["id"]
    sid = store.add_source(nb, "text only", "hello", kind="text")["id"]
    with pytest.raises(RuntimeError):
        firstread.run(nb, sid)
