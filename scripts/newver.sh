#!/bin/bash
# 复制出文章的下一个版本。用法: newver.sh <文章.md 或它的任一 _vN 版本>
# 找到最大的 _vN,复制为 _v(N+1),打印新文件名。没有 _vN 时从原文件复制为 _v2。
set -e
f="$1"; dir=$(dirname "$f"); name=$(basename "$f" .md)
base=$(printf '%s' "$name" | sed -E 's/_v[0-9]+$//')
max=1
for g in "$dir/$base"_v*.md; do
  [ -e "$g" ] || continue
  n=$(basename "$g" .md | sed -E 's/.*_v([0-9]+)$/\1/')
  [ "$n" -gt "$max" ] && max=$n
done
if [ "$max" -eq 1 ]; then src="$dir/$base.md"; else src="$dir/${base}_v$max.md"; fi
dst="$dir/${base}_v$((max + 1)).md"
cp -n "$src" "$dst"
echo "$dst"
