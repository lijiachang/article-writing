#!/usr/bin/env python3
"""两版文章的左右全文对照 HTML diff，词级高亮，可逐处跳转。用法：mddiff.py 旧.md 新.md 输出.html"""
import difflib, html, json, re, sys

old_p, new_p, out_p = sys.argv[1:4]
old = open(old_p).read().splitlines()
new = open(new_p).read().splitlines()
lab_old = re.search(r'_v\d+', old_p); lab_old = lab_old.group()[1:] if lab_old else '旧'
lab_new = re.search(r'_v\d+', new_p); lab_new = lab_new.group()[1:] if lab_new else '新'
title = re.sub(r'_v\d+\.md$', '', new_p.split('/')[-1])

def tok(s): return re.findall(r'[A-Za-z0-9_`/.=+-]+|\s+|.', s)
def inline(a, b):
    ta, tb = tok(a), tok(b); m = difflib.SequenceMatcher(None, ta, tb, autojunk=False); oa = []; ob = []
    for op, i1, i2, j1, j2 in m.get_opcodes():
        sa = html.escape(''.join(ta[i1:i2])); sb = html.escape(''.join(tb[j1:j2]))
        if op == 'equal': oa.append(sa); ob.append(sb)
        else:
            if sa: oa.append(f'<del>{sa}</del>')
            if sb: ob.append(f'<ins>{sb}</ins>')
    return ''.join(oa), ''.join(ob)
def heading_for(idx):
    for k in range(min(idx, len(new) - 1), -1, -1):
        if new[k].startswith('#'): return new[k].lstrip('# ').replace('*', '').strip()
        if new[k].startswith('**') and new[k].endswith('**'): return new[k].strip('*')
    return ''

# 每行一个 (旧行号, 旧 html, 新行号, 新 html, 改动编号或 0)
rows = []; hunks = []
def row(ln_a, a, ln_b, b, h=0): rows.append((ln_a, a, ln_b, b, h))
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
    if op == 'equal':
        for k in range(i2 - i1):
            row(i1 + k + 1, html.escape(old[i1 + k]), j1 + k + 1, html.escape(new[j1 + k]))
        continue
    h = len(hunks) + 1
    hunks.append((h, len(rows), heading_for(j1)))
    paired = min(i2 - i1, j2 - j1) if op == 'replace' else 0
    for k in range(paired):
        da, db = inline(old[i1 + k], new[j1 + k])
        row(i1 + k + 1, da, j1 + k + 1, db, h)
    for k in range(i1 + paired, i2):
        row(k + 1, f'<del>{html.escape(old[k])}</del>', None, None, h)
    for k in range(j1 + paired, j2):
        row(None, None, k + 1, f'<ins>{html.escape(new[k])}</ins>', h)

def cell(ln, text, side, h):
    if ln is None:
        return '<div class="ln"></div><div class="tx pad"></div>'
    cls = f'tx {side}' if h else 'tx'
    return f'<div class="ln">{ln}</div><div class="{cls}">{text or "&nbsp;"}</div>'

starts = {r: h for h, r, _ in hunks}
body = []
for idx, (la, a, lb, b, h) in enumerate(rows):
    attr = f' data-h="{h}"' if h else ''
    if idx in starts: attr += f' id="h{starts[idx]}"'
    body.append(f'<div class="row{" chg" if h else ""}"{attr}>{cell(la, a, "old", h)}{cell(lb, b, "new", h)}</div>')

total = max(len(rows), 1)
marks = ''.join(f'<a class="mk" href="#h{h}" data-h="{h}" style="top:{r / total * 100:.3f}%" title="#{h} {html.escape(s)}"></a>'
                for h, r, s in hunks)
names = [s for _, _, s in hunks]

page = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>{html.escape(title)} {lab_old} → {lab_new} diff</title>
<style>
body{{font-family:-apple-system,"PingFang SC","Helvetica Neue",sans-serif;font-size:14px;line-height:1.7;color:#222;background:#fafafa;margin:0}}
.bar{{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid #e3e3e3;padding:10px 40px 10px 24px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}}
.bar h1{{font-size:16px;margin:0;flex:1;min-width:200px}}
.bar .sub{{color:#777;font-size:12px}}
.bar button{{font:inherit;font-size:13px;padding:4px 12px;border:1px solid #ccc;border-radius:6px;background:#fff;cursor:pointer}}
.bar button:hover{{background:#f3f4f6}}
#pos{{font-size:13px;color:#444;min-width:180px}}
.cols{{display:grid;grid-template-columns:44px 1fr 44px 1fr;position:sticky;top:var(--barh,52px);z-index:4;background:#f3f4f6;border-bottom:1px solid #e3e3e3;font-size:12px;color:#555;margin-right:16px}}
.cols div{{padding:4px 12px}}
.doc{{margin-right:16px;background:#fff}}
.row{{display:grid;grid-template-columns:44px 1fr 44px 1fr}}
.ln{{color:#aaa;font:11px/2.1 Menlo,monospace;text-align:right;padding-right:8px;user-select:none;background:#fcfcfc;border-right:1px solid #eee}}
.tx{{padding:0 12px;white-space:pre-wrap;word-break:break-all;min-width:0}}
.tx:nth-child(2){{border-right:1px solid #e3e3e3}}
.tx.old{{background:#fff1f0}} .tx.new{{background:#eefaee}} .tx.pad{{background:repeating-linear-gradient(45deg,#f6f6f6,#f6f6f6 4px,#fff 4px,#fff 8px)}}
.row.chg .ln{{color:#666}}
.row.cur .tx.old{{background:#ffe3e0}} .row.cur .tx.new{{background:#dbf3db}}
.row.cur .ln:first-child{{box-shadow:inset 3px 0 #4a90d9}}
del{{background:#ffc9c4;color:#8a1f1a;text-decoration:none;border-radius:2px}}
ins{{background:#b9ebb9;color:#1b5e20;text-decoration:none;border-radius:2px}}
.map{{position:fixed;right:0;top:var(--barh,52px);bottom:0;width:16px;background:#f3f4f6;border-left:1px solid #e3e3e3}}
.mk{{position:absolute;left:2px;right:2px;height:4px;background:#e0a800;border-radius:1px}}
.mk.cur{{background:#4a90d9;height:6px}}
html.dark body{{color:#d4d4d4;background:#181818}}
html.dark .bar{{background:#1f1f1f;border-bottom-color:#333}}
html.dark .bar .sub{{color:#888}}
html.dark .bar button{{background:#2a2a2a;border-color:#444;color:#d4d4d4}}
html.dark .bar button:hover{{background:#353535}}
html.dark #pos{{color:#aaa}}
html.dark .cols{{background:#252525;border-bottom-color:#333;color:#999}}
html.dark .doc{{background:#1e1e1e}}
html.dark .ln{{color:#5a5a5a;background:#1b1b1b;border-right-color:#2c2c2c}}
html.dark .tx:nth-child(2){{border-right-color:#333}}
html.dark .tx.old{{background:#3a2020}} html.dark .tx.new{{background:#1d3322}} html.dark .tx.pad{{background:repeating-linear-gradient(45deg,#232323,#232323 4px,#1e1e1e 4px,#1e1e1e 8px)}}
html.dark .row.chg .ln{{color:#999}}
html.dark .row.cur .tx.old{{background:#4a2624}} html.dark .row.cur .tx.new{{background:#234428}}
html.dark del{{background:#7a2e2a;color:#ffd7d3}}
html.dark ins{{background:#2c6b35;color:#d6f5d6}}
html.dark .map{{background:#252525;border-left-color:#333}}
</style>
<script>{{const h = new Date().getHours(); if (h >= 20 || h < 7) document.documentElement.classList.add('dark');}}</script>
</head><body>
<div class="bar"><h1>{html.escape(title)}<span class="sub"> · {lab_old} → {lab_new} · 共 {len(hunks)} 处改动</span></h1>
<span id="pos"></span><button id="prev" title="快捷键 k / p">↑ 上一处</button><button id="next" title="快捷键 j / n">↓ 下一处</button><button title="切换明暗主题" onclick="document.documentElement.classList.toggle('dark')">◐ 主题</button></div>
<div class="cols"><div></div><div>{lab_old}（左红：删除或修改前）</div><div></div><div>{lab_new}（右绿：新增或修改后）</div></div>
<div class="doc">{''.join(body)}</div>
<div class="map">{marks}</div>
<script>
const N = {len(hunks)}, names = {json.dumps(names, ensure_ascii=False)};
let cur = 0;
const bar = document.querySelector('.bar');
const setBar = () => document.documentElement.style.setProperty('--barh', bar.offsetHeight + 'px');
setBar(); addEventListener('resize', setBar);
function mark(h) {{
  document.querySelectorAll('.row.cur, .mk.cur').forEach(e => e.classList.remove('cur'));
  document.querySelectorAll(`.row[data-h="${{h}}"], .mk[data-h="${{h}}"]`).forEach(e => e.classList.add('cur'));
  cur = h;
  document.getElementById('pos').textContent = h ? `第 ${{h}} / ${{N}} 处 · ${{names[h - 1]}}` : `共 ${{N}} 处`;
}}
function go(h) {{
  if (!N) return;
  h = (h - 1 + N) % N + 1;
  const el = document.getElementById('h' + h);
  const top = el.getBoundingClientRect().top + scrollY - bar.offsetHeight - 80;
  scrollTo({{top, behavior: 'smooth'}});
  mark(h);
}}
document.getElementById('next').onclick = () => go(cur + 1);
document.getElementById('prev').onclick = () => go(cur ? cur - 1 : N);
document.querySelectorAll('.mk').forEach(m => m.onclick = e => {{ e.preventDefault(); go(+m.dataset.h); }});
document.querySelectorAll('.row.chg').forEach(r => r.onclick = () => mark(+r.dataset.h));
addEventListener('keydown', e => {{
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === 'j' || e.key === 'n') go(cur + 1);
  if (e.key === 'k' || e.key === 'p') go(cur ? cur - 1 : N);
}});
mark(0);
</script></body></html>'''
open(out_p, 'w').write(page); print(f'{len(hunks)} 处改动 → {out_p}')
