# tech-article-writing

中文文章的写作 skill，用于 Claude Code 等支持 Agent Skills 的工具。规则从作者对历史文章的手动修改中提炼而来，覆盖标题、引言、正文结构、措辞、配图和审稿，重点是事实准确、表述克制、去除 AI 味。不限主题，适用于博客、公众号、专栏、教程等。

## 安装

```bash
git clone https://github.com/lijiachang/tech-article-writing.git ~/.claude/skills/tech-article-writing
```

## 使用

直接描述任务，或用 `/tech-article-writing` 调用：

- 写一篇关于某个主题的文章
- 按写作规范审一下这篇文章，去掉 AI 味
- 给这篇文章起几个标题
- 给这篇文章画一张配图

## 内容

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | 写作流程和写作规范 |
| `references/review-standards.md` | 审稿细则和反例 |
| `references/technical-articles.md` | 含代码、实测数据、终端输出的文章的补充规则，用到时才读取 |
| `references/figure-style.md` | 手绘风格配图的画法 |
| `assets/figure-example.svg`、`.png` | 配图示例 |
| `scripts/lint_article.py` | 检查加粗边界、资料来源指涉、章节交叉引用和禁用词 |
| `scripts/newver.sh` | 复制出文章的下一个版本 `_vN` |
| `scripts/showdiff.sh` | 生成两个版本的左右对照页面并在浏览器打开 |
| `scripts/svg2png.sh` | 把 SVG 渲染成 2 倍分辨率的 PNG |

脚本需要 Bash 和 Python 3，渲染配图需要 Chrome 或 Chromium。

## 自定义

- **禁用词**：在文章所在目录或上级目录放 `banned_words.txt`（或 `tools/banned_words.txt`），一行一个词，`#` 后是注释，适合填不想公开的项目名、公司名。
- **项目约定**：写在项目的 `CLAUDE.md` 里，优先于本 skill。
