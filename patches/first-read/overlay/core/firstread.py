"""First-read (一次読み) for one notebook source.

Runs the `paper-firstread` CLI on the source's PDF and caches the one-page report
(claim / key numbers with page citations / limits / questions) next to the source.

The CLI path is configuration, never a hard-coded path:
  1. env `PAPER_FIRSTREAD`
  2. `plugins.entries.sourcebook.settings.firstread_cli`
The interpreter defaults to the running Python (`PAPER_FIRSTREAD_PY` to override).
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Optional

from . import runtime, store

CACHE = "firstread.json"
ASK_CACHE = "firstread_ask.json"
TIMEOUT = 900


def _cli() -> list[str]:
    script = os.environ.get("PAPER_FIRSTREAD") or runtime.get_config("firstread_cli")
    if not script:
        raise RuntimeError(
            "first-read のCLIが未設定です。環境変数 PAPER_FIRSTREAD か "
            "plugins.entries.sourcebook.settings.firstread_cli に "
            "paper-firstread/firstread.py のパスを設定してください")
    path = Path(str(script)).expanduser()
    if not path.is_file():
        raise RuntimeError("first-read のCLIが見つかりません: %s" % path)
    py = os.environ.get("PAPER_FIRSTREAD_PY") or sys.executable
    return [py, str(path)]


def _source_dir(nb: str, src: str) -> Path:
    return store.nb_dir(nb, must_exist=True) / "sources" / src


def cached(nb: str, src: str) -> Optional[dict[str, Any]]:
    p = _source_dir(nb, src) / CACHE
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _build(bundle: dict[str, Any], markdown: str, seconds: float, src: str) -> dict[str, Any]:
    docs = bundle.get("documents") or [{}]
    doc = docs[0] if isinstance(docs[0], dict) else {}
    return {
        "source_id": src,
        "title": doc.get("title") or "",
        "biblio": doc.get("biblio") or {},
        "claim": doc.get("claim") or "",
        "numbers": doc.get("numbers") or [],
        "limits": doc.get("limits") or [],
        "questions": doc.get("questions") or [],
        "quotes": len(doc.get("sources") or []),
        "pages": doc.get("pages") or 0,
        "markdown": markdown,
        "model": bundle.get("model") or "",
        "generated_at": bundle.get("generated") or "",
        "seconds": round(seconds, 1),
    }


def _execute(pdfs: list[Path], extra: list[str], timeout: int) -> tuple[dict[str, Any], str, float]:
    """paper-firstread を1回実行し、(report.json, 最初のreport.md, 秒) を返す。"""
    cmd = _cli()
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="sb-firstread.") as tmp:
        proc = subprocess.run(cmd + ["--out", tmp] + extra + [str(p) for p in pdfs],
                              capture_output=True, text=True, timeout=timeout)
        if proc.returncode != 0:
            lines = (proc.stderr or proc.stdout).strip().splitlines()
            raise RuntimeError("first-read が失敗 (exit %d): %s"
                               % (proc.returncode, lines[-1] if lines else "理由不明"))
        report = Path(tmp) / "report.json"
        if not report.is_file():
            raise RuntimeError("first-read の出力に report.json がありません")
        bundle = json.loads(report.read_text(encoding="utf-8"))
        mds = sorted(Path(tmp).glob("*.report.md"))
        markdown = mds[0].read_text(encoding="utf-8") if mds else ""
    return bundle, markdown, time.time() - t0


def run(nb: str, src: str, *, force: bool = False, timeout: int = TIMEOUT) -> dict[str, Any]:
    """Return the cached report, or compute it (force=True to recompute)."""
    if not force:
        hit = cached(nb, src)
        if hit:
            return {**hit, "cached": True}

    pdf = store.get_source_pdf_path(nb, src)
    if not pdf:
        raise RuntimeError("この資料にはPDFがありません（テキスト取り込みのみ）")

    bundle, markdown, seconds = _execute([Path(pdf)], [], timeout)
    out = _build(bundle, markdown, seconds, src)
    (_source_dir(nb, src) / CACHE).write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return {**out, "cached": False}


def ask(nb: str, src: str, question: str, *, force: bool = False,
        timeout: int = TIMEOUT) -> dict[str, Any]:
    """1本について質問し、ページ付きの答え（照合済み）を返す。質問ごとにキャッシュ。"""
    q = (question or "").strip()
    if not q:
        raise ValueError("質問が空です")
    key = hashlib.sha1(q.encode("utf-8")).hexdigest()[:16]
    cache_path = _source_dir(nb, src) / ASK_CACHE
    if not force and cache_path.is_file():
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception:
            data = None
        if isinstance(data, dict) and data.get("key") == key:
            return {**data, "cached": True}

    pdf = store.get_source_pdf_path(nb, src)
    if not pdf:
        raise RuntimeError("この資料にはPDFがありません（テキスト取り込みのみ）")
    bundle, _, seconds = _execute([Path(pdf)], ["--ask", q], timeout)
    section = bundle.get("ask") or {}
    out = {"question": q, "key": key,
           "answers": section.get("answers") or [],
           "seconds": round(seconds, 1),
           "model": bundle.get("model") or ""}
    cache_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return {**out, "cached": False}


def compare(nb: str, source_ids: list[str], question: str,
            timeout: int = TIMEOUT) -> dict[str, Any]:
    """2〜4本を同じ問いで並べ、行ごとにページ付きの答えを返す。"""
    q = (question or "").strip()
    if not q:
        raise ValueError("質問が空です")
    ids = [s for s in (source_ids or []) if s]
    if not 2 <= len(ids) <= 4:
        raise ValueError("比較は2〜4本の資料を選んでください")
    pdfs: list[Path] = []
    for sid in ids:
        p = store.get_source_pdf_path(nb, sid)
        if not p:
            raise RuntimeError("PDFが無い資料が含まれています: %s" % sid)
        pdfs.append(Path(p))
    bundle, _, seconds = _execute(pdfs, ["--compare", q], timeout)
    section = bundle.get("compare") or {}
    return {"question": q, "source_ids": ids, "rows": section.get("rows") or [],
            "seconds": round(seconds, 1), "model": bundle.get("model") or ""}
