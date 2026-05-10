#!/usr/bin/env bash
# Build the REGCOMP BioInfoMed 2026 paper: LaTeX -> PDF.
# Usage: ./build_paper.sh [output_dir]
#
# Requires: xelatex / lualatex / pdflatex (texlive or similar)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$SCRIPT_DIR"
TEX_FILE="$REPO_ROOT/docs/REGCOMP_PAPER_BIOINFOMED.tex"
OUTPUT_DIR="${1:-$REPO_ROOT/docs}"
OUTPUT_DIR="$(cd "$REPO_ROOT" && mkdir -p "$OUTPUT_DIR" && cd "$OUTPUT_DIR" && pwd)"

if [ ! -f "$TEX_FILE" ]; then
    echo "Error: $TEX_FILE not found" >&2
    exit 1
fi

LATEX_ENGINE=""
for eng in xelatex lualatex pdflatex; do
    if command -v "$eng" &>/dev/null; then
        LATEX_ENGINE="$eng"
        break
    fi
done
if [ -z "$LATEX_ENGINE" ]; then
    echo "Error: no LaTeX engine found (xelatex/lualatex/pdflatex). Install texlive:" >&2
    echo "  sudo apt-get install texlive-xetex texlive-latex-extra" >&2
    exit 1
fi

mkdir -p "$OUTPUT_DIR"
TEX_BASENAME="$(basename "$TEX_FILE")"
PDF_BASENAME="${TEX_BASENAME%.tex}.pdf"

echo "Compiling $TEX_BASENAME -> $PDF_BASENAME (engine: $LATEX_ENGINE) ..."
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
cp -r "$(dirname "$TEX_FILE")/." "$WORK_DIR/"
cp "$TEX_FILE" "$WORK_DIR/$TEX_BASENAME"
cd "$WORK_DIR"
"$LATEX_ENGINE" -interaction=nonstopmode "$TEX_BASENAME" > /dev/null 2>&1 || true
"$LATEX_ENGINE" -interaction=nonstopmode "$TEX_BASENAME" > build.log 2>&1
if [ ! -f "$WORK_DIR/$PDF_BASENAME" ]; then
    echo "Error: PDF not produced. Last 30 lines of build log:" >&2
    tail -30 "$WORK_DIR/build.log" >&2
    exit 1
fi
cp "$WORK_DIR/$PDF_BASENAME" "$OUTPUT_DIR/$PDF_BASENAME"

echo "PDF written to: $OUTPUT_DIR/$PDF_BASENAME"
