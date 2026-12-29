#!/bin/sh
# IM Fell English and Caveat, both under the SIL Open Font License
set -e
cd "$(dirname "$0")"
T=$(mktemp -d)
npm install --silent --prefix "$T" @fontsource/im-fell-english @fontsource/caveat
pip install -q --break-system-packages fonttools brotli opencv-python-headless pillow numpy
python3 - "$T" <<'P'
import sys
from fontTools.ttLib import TTFont
for src, out in (('im-fell-english/files/im-fell-english-latin-400-normal','head.ttf'),('caveat/files/caveat-latin-700-normal','pen.ttf')):
    f = TTFont(f'{sys.argv[1]}/node_modules/@fontsource/{src}.woff2'); f.flavor = None; f.save(out)
P
