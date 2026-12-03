# first-read（一次読み）統合

SourceBook の資料インスペクタに「一次読み」ボタンを足す。押すと、その資料のPDFを
paper-firstread（ローカルの長文脈モデル）で丸読みし、**引用付きの1ページ**
（主張／数字／限界／質問）を返して隣に表示する。結果は資料ごとにキャッシュする。

## 変更点（overlay）

```
__init__.py                              from .core import ... firstread を追加
core/firstread.py                        新規: CLI解決・実行・キャッシュ
dashboard/plugin_api.py                  POST /notebooks/{nb}/sources/{src}/first-read
desktop-src/components/SourceInspector.jsx  ボタン＋表示＋再生成
tests/test_firstread.py                  スタブCLIでの経路・キャッシュ・force
```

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
- pytest: `tests/test_firstread.py` 2 passed（スタブCLI・モデル不要）
