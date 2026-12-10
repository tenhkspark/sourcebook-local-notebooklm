# first-read（一次読み）統合

SourceBook の資料インスペクタに「一次読み」ボタンを足す。押すと、その資料のPDFを
paper-firstread（ローカルの長文脈モデル）で丸読みし、**引用付きの1ページ**
（主張／数字／限界／質問）を返して隣に表示する。結果は資料ごとにキャッシュする。

## 変更点（overlay）

```
__init__.py                              from .core import ... firstread を追加
core/firstread.py                        新規: CLI解決・実行・キャッシュ（first-read / ask / compare）
dashboard/plugin_api.py                  POST .../first-read, POST .../ask, POST /notebooks/{nb}/compare
desktop-src/components/SourceInspector.jsx  ボタン＋構造化表示＋p.Nジャンプ＋聞く＋比べる
tests/test_firstread.py                  スタブCLIでの経路・キャッシュ・force・ask・compare（4 tests）
```

## エンドポイント

- `POST /notebooks/{nb}/sources/{src}/first-read[?force=true]` → 1ページのレポート
- `POST /notebooks/{nb}/sources/{src}/ask` `{question}` → ページ付きの答え（質問ごとにキャッシュ）
- `POST /notebooks/{nb}/compare` `{question, source_ids[2..4]}` → 1本1行のページ付き比較

`numbers` は `[{text, page}]` なので、UIはページボタンを出して既存のPDFプレビューをそのページに動かす。
`ask` の答えは `[{text, page, doc, quote}]`、`compare` の行は `[{paper, answer, page, quote}]`。

## 設定（パスは直書きしない）

1. `PAPER_FIRSTREAD` 環境変数、または
2. `plugins.entries.sourcebook.settings.firstread_cli` に `paper-firstread/firstread.py` のパス

解釈は `PAPER_FIRSTREAD_PY`（既定は実行中のPython）。
レスポンスは `source_id, title, biblio, claim, numbers, limits, questions, quotes, pages,
markdown, model, generated_at, seconds, cached`。`?force=true` で再生成。

## 適用

```sh
# SourceBook のチェックアウト直下で
cp -R patches/first-read/overlay/* .
# desktop のバンドルを作り直す（node_modules があれば）
npm run build
```

## 実測（当方）

- 24ページの公開PDF: **7.8秒**（1回目）、2回目はキャッシュで0.0秒
- 引用5件・3ページ分の数字・1ページのレポート
- ask（同じ24ページ）: **5.2秒 / ページ付きの答え5件**、compare（2本）: **6.0秒 / 2行**
- pytest: `tests/test_firstread.py` 4 passed（スタブCLI・モデル不要）
