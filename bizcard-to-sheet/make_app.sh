#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# builder venv (py3.11)
python3.11 -m venv .venv || true
./.venv/bin/python -m pip install --upgrade pip

# pin deps (keep NumPy < 2)
./.venv/bin/python -m pip install "numpy==1.26.4" "opencv-python-headless==4.7.0.72" \
  "pillow==11.3.0" "pillow-heif==1.1.0" "phonenumbers==9.0.14" "rapidfuzz==3.14.1" \
  "vobject==0.9.9" "nameparser==1.1.3" "pyinstaller==6.1.0" "six==1.17.0" "sympy==1.13.3"

# torch/vision/easyocr WITHOUT deps so numpy doesn't upgrade
./.venv/bin/python -m pip install --no-deps "torch==2.2.2" "torchvision==0.17.2" "easyocr==1.7.1"

# prefetch EasyOCR models
./.venv/bin/python - <<'PY'
import easyocr
easyocr.Reader(['en'], gpu=False, verbose=False)
print("EasyOCR models cached at ~/.EasyOCR")
PY

# build .app
rm -rf build dist
./.venv/bin/pyinstaller CardIngest.spec
echo "✅ Built: dist/CardIngest.app"
