#!/usr/bin/env bash
# The installed OpenCV build may ship without its Haar cascade files. PyPI is reachable,
# so pull the opencv-python-headless wheel and extract just the frontal-face cascade.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
pip download --no-deps opencv-python-headless==4.10.0.84 -d "$TMP" -q
python3 - "$TMP" "$HERE" <<'PY'
import sys, zipfile, glob
z = zipfile.ZipFile(glob.glob(sys.argv[1] + '/*.whl')[0])
n = [x for x in z.namelist() if x.endswith('haarcascade_frontalface_default.xml')][0]
open(sys.argv[2] + '/haarcascade_frontalface_default.xml', 'wb').write(z.read(n))
print('saved haarcascade_frontalface_default.xml')
PY
