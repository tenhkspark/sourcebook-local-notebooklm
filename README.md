# Local NotebookLM on SourceBook

An independent, local **1M-context research notebook** demo built on
[SourceBook](https://github.com/abundantbeing/sourcebook).

It reads 40 public research PDFs as one whole-context corpus, answers targeted
questions with citations, opens the cited PDF page, and generates a local audio
overview, a mind map, and summaries at three lengths. The UI is SourceBook's
existing desktop UI; this project adds the missing whole-context and local-media
paths.

Created by **tenhkspark**. This is a derivative work, not an official SourceBook
release and not endorsed by the upstream authors.

## What is demonstrated

- **40 public PDFs / 916 chunks / 3,349,655 characters** ingested.
- One whole-context request uses **975,942–975,954 input tokens**.
- Targeted questions are answered with citations; unsupported claims are
  checked, and an unsupported question returns `NOT FOUND`.
- Clicking a citation shows **PDF Page Preview 7/27** with the cited passage
  highlighted.
- A **118.2-second local audio overview** is generated with macOS `say` and
  ffmpeg. No external TTS service is used.
- A **152-node mind map** and **three summary lengths** are included as
  artifacts.
- A **60.0-second, 1210×950 UI recording** shows the question, citation, and PDF
  page preview.

Measured query times for the four test questions were **4.5–8.6 seconds**
(whole-context prefill included). These are demo measurements, not a general
benchmark.

## What was changed in SourceBook

Three patches are in `patches/`:

1. `sourcebook-1m-whole-context.patch`
   - Adds a `whole_context` result and retrieval metadata to `ask()`.
   - Records provider usage and adds a 600-second structured-output timeout.
   - Adds a fully local macOS `say` + ffmpeg TTS provider.
2. `sourcebook-pdf-preview-flag.patch`
   - Exposes PDF preview when a PDF source exists, instead of hiding it because
     of a worker-local `fitz` import probe.
3. `sourcebook-pdf-preview-flex.patch`
   - Adds `flex-shrink: 0` so the PDF preview card does not collapse to 1.6px.

The patches apply to SourceBook commit
`c5f8b5b745d98cc425b4ac84b45907ad9d40525f`.

A fourth change, **first-read (一次読み)**, is shipped as an overlay rather than a
patch (`patches/first-read/`, see its README):

- Each PDF source gets a **一次読み** button in the Passage Inspector.
- It runs [paper-firstread](https://github.com/tenhkspark/konkyo) on that
  source's PDF with the local long-context model and shows a one-page report
  (claim / key numbers with page citations / limits / questions) next to the
  source. Results are cached per source; `force` regenerates.
- Every number carries a `p.N` button: clicking it jumps the PDF preview to
  that page.
- **ask**: ask that one paper a question; answers come back page-cited with the
  original quote and are cached per question (`firstread_ask.json`).
- **compare**: pick 2–4 PDFs and ask them the same question; one page-cited row
  per paper.
- Measured: **7.8 s** for a 24-page public PDF, **0.0 s** from cache, 5 verified
  quotes; ask **5.2 s** (5 page-cited answers on a 24-page paper); compare
  **6.0 s** (2 papers). The CLI path is configuration (`PAPER_FIRSTREAD` or
  `plugins.entries.sourcebook.settings.firstread_cli`), never a hard-coded path.

## Reproduce

You need a model endpoint with a context window large enough for the corpus and
a local SourceBook installation.

1. Clone SourceBook at the pinned commit:

   ```bash
   git clone https://github.com/abundantbeing/sourcebook.git
   cd sourcebook
   git checkout c5f8b5b745d98cc425b4ac84b45907ad9d40525f
   ```

2. Apply the three patches:

   ```bash
   git apply /path/to/patches/sourcebook-1m-whole-context.patch
   git apply /path/to/patches/sourcebook-pdf-preview-flag.patch
   git apply /path/to/patches/sourcebook-pdf-preview-flex.patch
   ```

3. Install SourceBook and enable its desktop plugin. Set
   `context_budget_chars` high enough for the corpus (this demo used
   `3,800,000`) and set `tts_provider` to `local_say`.

4. Put the 40 public PDFs in a local `bench/pdfs/` directory. The PDFs are **not**
   included in this repository; `bench/sources.tsv` lists the source URLs and
   titles. Ingest the directory with SourceBook's `ingest_local_path()` API.

5. Ask the questions in `bench/questions_results.json`. The demo used the local
   board at `127.0.0.1:4000` with `DeepSeek V4.1 Flash 1017`; no cloud LLM is
   required by the design.

The exact local model server and hardware are not bundled. A 1M-context endpoint
is required for the whole-context path; the numbers above were produced on a
four-node DGX Spark TP4 setup.

## Requirements and alternatives

- **Same-class setup (full demo):** a 1M-context model endpoint and a
  four-node DGX Spark TP4-class machine. The numbers in this repository were
  measured on that setup.
- **Cloud 1M API (easiest):** if sending the documents outside your network is
  acceptable, point SourceBook at an OpenAI-compatible 1M-context endpoint.
  No four-node machine is required. This gives up the local-only property.
- **Smaller local model:** 40 documents will not fit a small context window.
  Reduce the corpus to the documents that fit, or use the normal SourceBook RAG
  path. The whole-context recall advantage is reduced.
- **Non-macOS machine:** the bundled local TTS path uses macOS `say`. Replace it
  with Piper/Kokoro or disable audio; the rest of the notebook is independent of
  that TTS path.
- **Different SourceBook version:** the patches target commit
  `c5f8b5b745d98cc425b4ac84b45907ad9d40525f`; rebase or adjust them for other
  versions.

The model weights and the four-node server are not included. Code changes are
the last resort; most substitutions are provider/configuration changes.

## What is in this repository

- `patches/` — the three SourceBook patches.
- `bench/sources.tsv` — the 40 public-paper source list.
- `bench/questions_results.json` and `bench/q_*.json` — measured answers,
  citations, token usage, and timings.
- `demo/` — the 60-second recording, citation screenshot, local audio, mind map,
  and three summary lengths.
- `LICENSE` — MIT for this repository's original material.
- `LICENSES.md` / `third_party/sourcebook/LICENSE` — upstream and source terms.
- `ACKNOWLEDGMENTS.md` — attribution.

## Limits

- This is a demo and verification kit, not a production notebook product.
- The corpus is 40 documents and about 3.35 million characters. 100+ documents
  and inputs beyond 1M tokens were not tested.
- Long context increases prefill time and can reduce decode speed.
- One LongBench table cell was misread in an earlier experiment; that run is not
  used as evidence here.
- Summary output sizes are not guaranteed to be monotonic
  (`standard` was larger than `long` in this run).
- Scanned PDFs, tables, figures, and OCR quality are not guaranteed.
- The PDF files are not redistributed; users must obtain them under their own
  terms.

## Privacy and attribution

Only public research documents were used. No private documents, contracts,
emails, or chat logs are included. The recording uses a cropped UI region and
shows only the public SourceBook workspace.

SourceBook is MIT-licensed, copyright (c) 2026 abundantbeing. The full upstream
license is in `third_party/sourcebook/LICENSE`. This repository is an independent
derivative and is not affiliated with or endorsed by the SourceBook authors.
