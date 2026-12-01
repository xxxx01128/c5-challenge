---
name: wechat-publisher-pro
description: >
  Convert Markdown or Word documents into WeChat Official Account (微信公众号) ready HTML
  with inline CSS, themes, callouts, auto TOC, Chinese typography fixes, and a built-in
  self-check. Also exports 知乎 Markdown and plain text from the same source.
  Use when the user asks to 排版公众号文章、把 Markdown/Word 转成公众号格式、生成公众号 HTML、
  convert to WeChat article、make a WeChat-ready post, or wants a WeChat article pipeline
  (写作 → 转换 → 自检 → 粘贴发布). Trigger on "公众号排版", "公众号文章", "转公众号",
  "wechat html", "paste into WeChat editor", and on any .md/.docx the user wants published
  to a WeChat Official Account.
---

# WeChat Publisher Pro — 公众号文章生成流水线

把一份 Markdown 或 Word 文档变成「能直接粘进公众号编辑器」的 HTML：
主题配色、callout 高亮框、自动目录、中文排版修正、输出自检，一条命令全部完成。

## 核心承诺（IO 契约）

| 项 | 内容 |
| --- | --- |
| 输入 | `.md` / `.markdown` / `.txt` / `.docx`（UTF-8；docx 支持标题、加粗、列表、表格） |
| 输出 | 公众号 HTML（默认）、知乎 Markdown、纯文本，可任选组合 |
| 一条命令 | `python scripts/wechat_publish.py 文章.md --theme sunrise` |
| 可验证 | 每次运行自动跑 `validate_output.py`，输出 `check_report.json`；`--strict` 时不通过即退出码 1 |
| 无副作用 | 只写输出目录，不改源文件 |

## 快速开始

```bash
# 1. 装依赖（脚本会自动补装）
pip install markdown beautifulsoup4 python-docx lxml

# 2. 转换一篇
python scripts/wechat_publish.py article.md -o article_wechat.html --theme ink

# 3. 三平台同时出
python scripts/wechat_publish.py article.md --formats html,zhihu,text

# 4. 批量
python scripts/wechat_publish.py ./drafts --batch --theme blossom

# 5. 单独校验成品
python scripts/validate_output.py article_wechat.html --strict
```

发布：浏览器打开 HTML → `Ctrl+A` `Ctrl+C` → 公众号编辑器 `Ctrl+V` → 手机预览 → 发布。
完整步骤见 `references/publish_sop.md`。

## 文章写法（源文件约定）

在 Markdown 顶部写 front matter，其余交给脚本：

```markdown
---
title: 我给自己的公众号装了一条流水线
author: 刘衡慧
date: 2026-12-01
abstract: 一句话摘要，会渲染成摘要框。
theme: sunrise
---

正文从这里开始……
```

规则：

- `title` 缺省时依次回退到 `# 一级标题`、第一个 `##` 二级标题。
- 正文里的 `##` 会变成公众号二级标题（自动加 01/02 序号），`###` 变三级。
- 不要写 `<style>`、`class`、`<div>`——脚本会清掉，写了也没用。
- 本地图片用相对路径，会被 base64 内嵌供预览；**粘贴到公众号后需在素材库重新上传**（脚本会提示）。

## Callout 高亮框

四种语法，写进引用块即可：

```markdown
> [!NOTE] 一句话结论
> 排版不该是写作流程里的一环。

> [!TIP] 实践提示
> 主题是参数，不是改代码。

> [!WARN] 注意
> 外链图片粘贴后会裂。

> [!QUOTE] 摘录
> 拿来主义不是把别人的代码跑通就完事。
```

`[!NOTE]` 后面的文字就是框内标题，省略则用默认标题（知识点 / 实践提示 / 注意 / 摘录）。
不带标记的普通引用块会渲染成「摘录」样式。

## 主题

`--theme` 四选一，也可以在 front matter 里写 `theme: ink` 覆盖命令行。

| 值 | 风格 | 适合 |
| --- | --- | --- |
| `sunrise` | 暖橙 | 默认，通用个人号 |
| `ink` | 墨绿 | 长文、知识类 |
| `blossom` | 樱粉 | 生活、校园、个人向 |
| `minimal` | 极简灰 | 干货、教程 |

要加自己的主题：在 `scripts/wechat_publish.py` 的 `THEMES` 里加一项（title / h2 / h3 / body / accent 五个色值即可），详见 `references/themes.md`。

## 参数一览

| 参数 | 作用 |
| --- | --- |
| `-o, --output` | 单文件模式下另存 HTML 到指定路径 |
| `--outdir` | 输出目录（默认与源文件同目录） |
| `--theme` | sunrise / ink / blossom / minimal |
| `--formats` | `html,zhihu,text` 逗号分隔 |
| `--no-toc` | 不生成目录（h2 少于 2 个时本来也不生成） |
| `--no-footer` | 不加页脚版权 |
| `--batch` | 转换目录下所有 md/docx |
| `--strict` | 自检不通过返回非零退出码 |

## 输出自检看什么

`scripts/validate_output.py` 检查 5 类问题，全部对应公众号的真实限制：

1. 残留禁用标签（`h1` `div` `section` `script` `style` `iframe` …）
2. 残留 `class` / `id`
3. 块级元素缺 inline `style`（公众号不认外部样式表，缺了就掉格式）
4. 图片缺 `max-width:100%`（手机端会溢出）
5. 外链图片（会被丢弃，给出提示而不是报错）

不通过会打印具体元素与文本片段，方便直接回去改源文件。

## 排错

| 现象 | 原因 / 处理 |
| --- | --- |
| 标题多出一层 | 写了一条 `# H1`，它会被吃掉当文章标题；想保留就改成 `##` |
| 目录序号重复 | 已修复（目录在编号前生成），若自定义主题请勿改调用顺序 |
| 中文后面多空格 | 排版规范会在中英文之间补空格，属预期行为 |
| 段落挤在一起 | 源文件需空行分段，脚本不用 `nl2br` |
| 图片裂了 | 公众号不接收 data URI，粘贴后请在素材库重新上传 |
| 长文超过公众号限制 | 脚本会提示，建议拆成系列文 |
| 表格在手机端太宽 | 单元格文本尽量短；列数控制在 4 列以内 |

## 迭代与评测

`tests/cases/` 放了 3 个用例，`scripts/run_eval.py` 跑一遍会生成 `eval_report.md`：

```bash
python scripts/run_eval.py
```

通过标准：每个用例的 HTML 自检必须 0 错误，且命中用例声明的结构断言（目录、callout 数量、主题色、页脚等）。
修改脚本后务必重跑，避免"改 A 坏 B"。
