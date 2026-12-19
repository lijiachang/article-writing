#!/bin/bash
# 把 SVG 渲染成 2 倍分辨率的 PNG。用法: svg2png.sh <图.svg> [输出.png]
# 画布大小取自 viewBox="0 0 宽 高"。不给输出路径时,写到 SVG 同目录的同名 .png。
# 需要 Chrome 或 Chromium;不在默认位置时用环境变量 CHROME 指定可执行文件。
set -e
src="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
out="${2:-${src%.svg}.png}"
case "$out" in /*) ;; *) out="$PWD/$out" ;; esac
read -r w h < <(sed -nE 's/.*viewBox="0 0 ([0-9]+) ([0-9]+)".*/\1 \2/p' "$src" | head -1)
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
[ -x "$chrome" ] || chrome=$(command -v google-chrome chromium chromium-browser | head -1)
[ -n "$chrome" ] || { echo "找不到 Chrome,请设置环境变量 CHROME" >&2; exit 1; }
"$chrome" --headless --disable-gpu \
  --hide-scrollbars --force-device-scale-factor=2 --window-size="$w,$h" \
  --screenshot="$out" "file://$src" 2>/dev/null
echo "$out"
