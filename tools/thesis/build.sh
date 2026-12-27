#!/usr/bin/env bash
# Rebuild the pages in thesis/ from the LaTeX source.
# Usage: tools/thesis/build.sh ../msc-thesis
# Needs: latexml, cleveref (texlive-latex-extra), pdftocairo (poppler-utils), python3-lxml
set -euo pipefail
src=$(realpath "$1"); tool=$(realpath "$(dirname "$0")"); blog=$(realpath "$tool/../..")
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
python3 "$tool/prepare.py" "$src" "$work"
cd "$work"
latexml --quiet --dest=thesis.xml thesis.tex
latexmlpost --quiet --dest=html/index.html --format=html5 --split --splitat=chapter --splitnaming=label \
  --nographicimages --nopictureimages --nodefaultresources --nomathimages --presentationmathml \
  --bibliography=literature.bib thesis.xml
python3 "$tool/publish.py" "$src" "$work" "$blog"
