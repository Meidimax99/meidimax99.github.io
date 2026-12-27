#!/usr/bin/env bash
# Rebuild the pages of a thesis from the LaTeX source.
# Usage: tools/thesis/build.sh master ../msc-thesis
#        tools/thesis/build.sh bachelor ../bachelors_thesis
# Needs: latexml, listings (texlive-latex-recommended), cleveref (texlive-latex-extra), poppler-utils, python3-lxml
set -euo pipefail
src=$(realpath "$2"); tool=$(realpath "$(dirname "$0")"); conf="$tool/$1.json"; blog=$(realpath "$tool/../..")
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
python3 "$tool/prepare.py" "$src" "$work" "$conf"
cd "$work"
latexml --quiet --dest=thesis.xml thesis.tex
latexmlpost --quiet --dest=html/index.html --format=html5 --split --splitat=chapter --splitnaming=label \
  --nographicimages --nopictureimages --nodefaultresources --nomathimages --presentationmathml \
  --bibliography=literature.bib thesis.xml
python3 "$tool/publish.py" "$src" "$work" "$blog" "$conf"
