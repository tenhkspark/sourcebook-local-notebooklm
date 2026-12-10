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
        "argv = sys.argv[1:]\n"
        "out = pathlib.Path(argv[argv.index('--out') + 1])\n"
        "out.mkdir(parents=True, exist_ok=True)\n"
        "pathlib.Path(%r).open('a').write('x')\n"
        "ask = None\n"
        "cmp_ = None\n"
        "if '--ask' in argv:\n"
        "    ask = {'question': argv[argv.index('--ask') + 1],\n"
        "           'answers': [{'text': 'stub answer', 'page': 2, 'doc': 'd', 'quote': 'q'}]}\n"
        "if '--compare' in argv:\n"
        "    cmp_ = {'question': argv[argv.index('--compare') + 1],\n"
        "            'rows': [{'paper': 'A', 'answer': 'a1', 'page': 1, 'quote': 'q1'},\n"
        "                     {'paper': 'B', 'answer': 'a2', 'page': 2, 'quote': 'q2'}]}\n"
        "(out / 'report.json').write_text(json.dumps({\n"
        "  'documents': [{'title': 'Stub Paper', 'biblio': {'title': 'Stub Paper', 'year': '2026'},\n"
        "                 'claim': 'stub claim', 'numbers': [{'text': 'n', 'page': 1}],\n"
        "                 'limits': ['l'], 'questions': ['q1'], 'sources': [{'page': 1, 'quote': 'q'}],\n"
        "                 'pages': 3}],\n"
        "  'ask': ask, 'compare': cmp_, 'model': 'stub-model', 'generated': '2026-01-01'}),\n"
        "  encoding='utf-8')\n"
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
    assert out["quotes"] == 1 and out["pages"] == 3
    assert out["numbers"][0]["page"] == 1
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


def test_ask_caches_per_question(isolated_data_dir: Path, tmp_path: Path,
                                 monkeypatch: pytest.MonkeyPatch) -> None:
    pkg = _load_sourcebook_pkg()
    store, firstread = pkg.store, pkg.firstread
    monkeypatch.setenv("PAPER_FIRSTREAD", str(_stub_cli(tmp_path)))
    nb = store.create_notebook("Ask test")["id"]
    sid = store.add_source(nb, "paper", "text", kind="pdf",
                           raw_bytes=b"%PDF-1.4\n% stub\n", raw_ext="pdf")["id"]

    a = firstread.ask(nb, sid, "主要な数字は？")
    assert a["cached"] is False
    assert len(a["answers"]) == 1 and a["answers"][0]["page"] == 2
    calls = (tmp_path / "calls.txt").read_text()
    again = firstread.ask(nb, sid, "主要な数字は？")
    assert again["cached"] is True
    assert (tmp_path / "calls.txt").read_text() == calls      # 同じ質問は再実行しない
    firstread.ask(nb, sid, "別の質問")
    assert (tmp_path / "calls.txt").read_text() == calls + "x"  # 別の質問は実行する


def test_compare_two_sources(isolated_data_dir: Path, tmp_path: Path,
                             monkeypatch: pytest.MonkeyPatch) -> None:
    pkg = _load_sourcebook_pkg()
    store, firstread = pkg.store, pkg.firstread
    monkeypatch.setenv("PAPER_FIRSTREAD", str(_stub_cli(tmp_path)))
    nb = store.create_notebook("Compare test")["id"]
    make = lambda t: store.add_source(nb, t, "text", kind="pdf",
                                      raw_bytes=b"%PDF-1.4\n% stub\n", raw_ext="pdf")["id"]
    s1, s2 = make("a"), make("b")

    res = firstread.compare(nb, [s1, s2], "同じ問い")
    assert len(res["rows"]) == 2
    assert [r["page"] for r in res["rows"]] == [1, 2]
    with pytest.raises(ValueError):
        firstread.compare(nb, [s1], "同じ問い")
