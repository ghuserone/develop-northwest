# Develop the Northwest

A topic modeling analysis of the development of China’s Northwest during the Republican period (1911–1949).

## Repository structure

- `index.qmd` — Master document that assembles all sections for rendering.
- `contents/` — Manuscript source files (`.md`/`.qmd`) before pre-processing. Code chunks that generate figures are embedded in these files and execute during rendering.
- `_quarto.yml` — Quarto project configuration (formats, bibliography, filters).
- `_extensions/` — Custom Quarto/Pandoc Lua filters and Python formatting helpers.
- `_styles/` — Citation style (`hssc.csl`) and Word reference template.
- `data/` — Clean data, utilities, and scripts for data preparation.
- `stm/` — Structural topic modeling scripts and diagnostic figures.
- `roc-map/` — Shapefiles and mapping script for generating the Republic of China map.
- `citebib.json` — All cited bibliographies.
- `citecn.json` — Chinese bibliographies that override entries in `citebib.json` with matching citation keys.
- `.gitignore`, `.vscode/settings.json` — Development environment settings and ignore rules.
- `Makefile` — Convenience targets for rendering `docx`, `html`, and `pdf` via Quarto.

## Prerequisites

- Quarto (includes Pandoc). For PDF rendering, ensure a LaTeX distribution such as TinyTeX is installed.
- R and Python environments as required by the Quarto execution settings.
- Optional (for OCR utilities in `data/`): Python 3 with `python-dotenv` and `google-generativeai` packages, plus a `.env` file containing Gemini API keys.

## Data preparation

- `data/gemini_ocr.py` — OCR pipeline for CNBKSY scans (requires Gemini API keys in `.env`).
- `data/map_places_to_provinces.py` — Helper mappings for Republican-era place names to provinces.
- `data/clean_data.csv` — Article-level metadata of the processed corpus (author, date, publication, place, province, type, source). The full text is not included because the underlying CNBKSY and Shenbao sources are subject to database licensing.

## Topic modeling

- `stm/searchK.r` — Explores optimal topic counts.
- `stm/selectModel.r` — Selects and saves the preferred STM model and diagnostic figures.
- Rendered figures from code chunks in `contents/` and STM scripts are written to Quarto-generated resource folders (`*_files/`, `_freeze/`).

## Rendering outputs

- Use `make docx`, `make html`, or `make pdf` to render individual formats, `make` or `make all` renders all three. The Makefile first runs `_extensions/format-md.py` to pre-process `contents/`, then calls `quarto render index.qmd`.
- Use `make clean` to remove generated outputs and temporary files.
