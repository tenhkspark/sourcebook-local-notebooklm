"""First-read (一次読み) for one notebook source.

Runs the `paper-firstread` CLI on the source's PDF and caches the one-page report
(claim / key numbers with page citations / limits / questions) next to the source.

The CLI path is configuration, never a hard-coded path:
  1. env `PAPER_FIRSTREAD`
  2. `plugins.entries.sourcebook.settings.firstread_cli`
The interpreter defaults to the running Python (`PAPER_FIRSTREAD_PY` to override).
"""
from __future__ import annotations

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


def run(nb: str, src: str, *, force: bool = False, timeout: int = TIMEOUT) -> dict[str, Any]:
    """Return the cached report, or compute it (force=True to recompute)."""
    if not force:
        hit = cached(nb, src)
        if hit:
            return {**hit, "cached": True}

    pdf = store.get_source_pdf_path(nb, src)
    if not pdf:
        raise RuntimeError("この資料にはPDFがありません（テキスト取り込みのみ）")

    cmd = _cli()
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="sb-firstread.") as tmp:
        proc = subprocess.run(cmd + ["--out", tmp, str(pdf)],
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

    out = _build(bundle, markdown, time.time() - t0, src)
    (_source_dir(nb, src) / CACHE).write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return {**out, "cached": False}
