#!/bin/bash
# 生成新旧版本的左右对照页面并用浏览器打开。
# 用法: showdiff.sh <新版本.md> [旧版本.md]   省略旧版本时取上一个 _vN(_v2 的上一个是原文件)。
# 输出目录: $MDDIFF_OUT,默认 $TMPDIR/mddiff,不进项目目录。
set -e
new="$1"; dir=$(dirname "$new"); name=$(basename "$new" .md)
if [ -n "$2" ]; then
  old="$2"
else
  base=$(printf '%s' "$name" | sed -E 's/_v[0-9]+$//')
  n=$(printf '%s' "$name" | sed -nE 's/.*_v([0-9]+)$/\1/p')
  [ -n "$n" ] || { echo "不是 _vN 文件,请指定旧版本" >&2; exit 1; }
  if [ "$n" -le 2 ]; then old="$dir/$base.md"; else old="$dir/${base}_v$((n - 1)).md"; fi
fi
out="${MDDIFF_OUT:-${TMPDIR:-/tmp}/mddiff}"; mkdir -p "$out"
html="$out/$name.diff.html"
python3 "$(dirname "$0")/mddiff.py" "$old" "$new" "$html"
if [ "$(uname)" = Darwin ]; then
  open -a "Google Chrome" "$html" 2>/dev/null || open "$html"
else
  xdg-open "$html"
fi
