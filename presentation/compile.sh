#!/bin/sh
cd "$(dirname "$0")" && ../tools/tectonic presentation.tex && echo "PDF updated: $(pwd)/presentation.pdf"
