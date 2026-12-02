# Licenses and source terms

## This repository

- Original scripts, documentation, patches, and demo artifacts:
  MIT, copyright (c) 2026 tenhkspark. See `LICENSE`.
- The SourceBook patches are derivative works of SourceBook and remain subject
  to SourceBook's MIT license.

## SourceBook

- SourceBook, MIT, copyright (c) 2026 abundantbeing.
- Upstream: https://github.com/abundantbeing/sourcebook
- Pinned commit: `c5f8b5b745d98cc425b4ac84b45907ad9d40525f`
- Full upstream license: `third_party/sourcebook/LICENSE`
- This repository is an independent derivative; it is not affiliated with or
  endorsed by the SourceBook authors.

## The 40 public PDFs

The PDFs are **not** redistributed in this repository. `bench/sources.tsv`
contains the source titles and URLs. Each PDF remains under its own publisher
or repository terms.

Seven arXiv papers in the corpus are CC-BY 4.0:

- 2404.16130
- 2404.06654
- 2306.15595
- 2403.10131
- 2406.13121
- 2402.05136
- 2401.07883

For the other documents, check the source URL and terms in
`bench/sources.tsv` before redistributing extracted text or figures. The demo
shows the local UI and only the short passages needed for citation
demonstration.

## Local media and models

- Audio overview: generated locally with macOS `say` and ffmpeg; no external
  TTS service.
- Mind map and summaries: generated locally by the model endpoint used for the
  demo. No model weights are included.
- No proprietary fonts, icons, or stock media are included.
