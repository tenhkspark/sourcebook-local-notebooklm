# Acknowledgments

This project is an independent derivative of
[SourceBook](https://github.com/abundantbeing/sourcebook), created by
**abundantbeing** and distributed under the MIT License. The full upstream
license is included in `third_party/sourcebook/LICENSE`. The upstream project
provided the desktop notebook UI, ingestion, retrieval, citation, and studio
building blocks. This repository adds the whole-context path, local TTS, and
PDF-preview fixes. It is not an official SourceBook release and is not endorsed
by the upstream authors.

The demo used **DeepSeek V4.1 Flash 1017** served locally through vLLM on a
four-node DGX Spark TP4 setup. Model weights are not included. DeepSeek is the
model author; this project does not claim authorship of the model.

The 40-document corpus consists of public research papers and reports. The
source titles and URLs are listed in `bench/sources.tsv`; the PDFs themselves
are not redistributed. Seven arXiv papers are CC-BY 4.0, as recorded in
`LICENSES.md`.

The audio overview uses Apple's macOS `say` command and ffmpeg. The desktop
recording was made from the public SourceBook workspace.

Independent review was provided by **Grok 4.7** (xAI). The build and automation
harness was **Hermes Agent** by Nous Research. Neither is a runtime dependency
of the demo.

The maintainer name shown for this repository is **tenhkspark**. No real name or
personal email address is published here. GitHub's noreply address is used for
commit metadata.
