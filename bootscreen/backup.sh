#!/usr/bin/env bash
set -euo pipefail

adb wait-for-device
adb shell mount -o remount,rw /system || true
adb pull /system/media/bootanimation.zip .
rm -rf output
unzip -o bootanimation.zip -d output

if [[ ! -x venv/bin/python3 ]]; then
  rm -rf venv
  python3 -m venv venv
  # optional: upgrade venv tooling
  venv/bin/python3 -m pip install --upgrade pip
fi

if [[ -f requirements.txt ]]; then
  venv/bin/python3 -m pip install -r requirements.txt
else
  venv/bin/python3 -m pip install Pillow
fi

venv/bin/python3 generate.py
