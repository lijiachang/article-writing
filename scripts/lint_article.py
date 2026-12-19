#!/usr/bin/env python3
"""文章交付前的机械检查。用法: python3 lint_article.py <文章.md>
代码块内不查。有命中时退出码为 1。
禁用词表从文章所在目录逐级向上找 banned_words.txt 或 tools/banned_words.txt,没有就不查;一行一个词,# 后是注释。"""
import os, re, sys

path = sys.argv[1]


def find_words():
    d = os.path.dirname(os.path.abspath(path))
    while True:
        for name in ("banned_words.txt", "tools/banned_words.txt"):
            p = os.path.join(d, name)
            if os.path.isfile(p):
                return p
        if d == os.path.dirname(d):
            return None
        d = os.path.dirname(d)


P = r"[!-/:-@\[-`{-~]"
checks = [
    ("加粗边界", re.compile(P + r"\*\*(?=[^\x00-\x7F])|(?<=[^\x00-\x7F])\*\*" + P)),
    ("资料来源", re.compile(r"文档|笔记|网上|参考资料")),
    ("交叉引用", re.compile(r"[0-9]\.[0-9] 节|第[一二三四五六七八九十]节|前几篇|那一篇")),
]
words = []
words_file = find_words()
for line in open(words_file, encoding="utf-8") if words_file else []:
    w = line.split("#")[0].strip()
    if w:
        words.append(r"(?<![A-Za-z0-9_])" + re.escape(w) + r"(?![A-Za-z0-9_])" if w.isascii() else re.escape(w))
if words:
    checks.append(("禁用词", re.compile("|".join(words), re.I)))

hits, dashes, in_code = 0, 0, False
for no, line in enumerate(open(path, encoding="utf-8"), 1):
    if line.lstrip().startswith("```"):
        in_code = not in_code
        continue
    if in_code:
        continue
    dashes += line.count("——")
    for name, rx in checks:
        m = rx.search(line)
        if m:
            hits += 1
            print(f"{no}: [{name}] {m.group(0)} | {line.strip()[:60]}")
print(f"命中 {hits} 处;破折号 {dashes} 个")
sys.exit(1 if hits else 0)
