# WeChat Publisher Pro

**输入一篇 Markdown 或 Word 文档，输出可以直接粘贴进公众号编辑器的排版 HTML。**

**Python 3.9+** · **MIT License** · **12 项 unittest + 26 项评测断言全绿（本地实测）** · [CI 配置](./.github/workflows/ci.yml)（推送后在 Actions 里查看运行状态）

公众号排版是写作流程里最不该由人来做的一环：把写好的文章粘进编辑器，标题层级丢了、行距乱了、代码块变白底、图片在手机上溢出——然后你花四十分钟手工调回来。这个项目把这一步变成一条命令。

```bash
python scripts/wechat_publish.py article.md --theme ink
```

---

## 解决什么问题

**没有它之前：** 写完一篇 2000 字的长文，复制进公众号编辑器 → 逐个标题调字号和颜色 → 手动加目录 → 给每段设行距 → 代码块单独截屏或重新排版 → 手机上预览发现图片溢出，回来再调。一次排版 30–45 分钟，而且下一篇还得重来一遍。

**有了它之后：** 文章继续用 Markdown 写（或者直接用 Word 稿），一条命令生成带主题配色、高亮框、自动目录、中文排版修正的 HTML；浏览器打开 → `Ctrl+A` → `Ctrl+C` → 编辑器里 `Ctrl+V`。排版时间压到 1 分钟以内，且每次结果一致。

**给谁用：**

- 写公众号但不想学排版的人（个人号、校园号、知识类账号）
- 用 Markdown 写作、需要多平台分发的人（同一份源稿同时出公众号 HTML / 知乎 Markdown / 纯文本）
- 想把「写作 → 转换 → 自检 → 发布」固化成流程的 AI Agent 使用者（本仓库同时是一个可安装的 Claude Skill）

| 痛点 | 本项目的处理 |
| --- | --- |
| 公众号不认外部 CSS | 所有样式内联到元素上，无 `class` / `id` |
| 公众号禁用 `div` / `section` / `h1` | 结构只输出 `p` / `h2` / `h3` / `table` / `img` 等安全标签 |
| 图片在手机上溢出 | 统一输出 `max-width:100%` |
| 中英文之间没有间距、标点半角 | 中文排版规则自动修正 |
| 粘完不知道哪里坏了 | 每次转换自动自检，输出 `check_report.json`，`--strict` 下不通过即失败 |

---

## 快速开始

### 安装

```bash
git clone https://github.com/liuhenghui/wechat-publisher-pro.git
cd wechat-publisher-pro

# Python 3.9+，安装依赖（脚本也会在缺依赖时自动补装）
pip install -r requirements.txt
```

> 没有 git？在 GitHub 页面点 **Code → Download ZIP**，解压后进入目录，从 `pip install` 那一步开始即可。

### 使用

```bash
# 1. 最简：转一篇 Markdown，默认 sunrise 主题
python scripts/wechat_publish.py article.md

# 2. 指定主题和输出文件
python scripts/wechat_publish.py article.md -o article_wechat.html --theme ink

# 3. 一次出三种格式（公众号 HTML + 知乎 Markdown + 纯文本）
python scripts/wechat_publish.py article.md --formats html,zhihu,text

# 4. 批量转换一个目录（.md / .markdown / .txt / .docx）
python scripts/wechat_publish.py ./drafts --batch --theme blossom

# 5. 单独校验已有成品（--strict 有错则退出码 1，可接进 CI）
python scripts/validate_output.py article_wechat.html --strict
```

发布流程：浏览器打开生成的 HTML → `Ctrl+A` / `Ctrl+C` → 公众号编辑器 `Ctrl+V` → 手机预览 → 发布。完整步骤见 [`references/publish_sop.md`](./references/publish_sop.md)。

---

## 示例

**输入**（`examples/demo_article.md`，节选）：

```markdown
---
title: 我给自己的公众号装了一条流水线
author: 刘衡慧
date: 2026-12-01
theme: sunrise
---

## 排版不该是写作流程里的一环

写完一篇长文，排版要四十分钟，粘进公众号还全乱了。

> [!TIP] 主题是参数，不是改代码
> 换风格只需要改 `--theme` 后面那个词。
```

**输出**（`examples/expected/demo_article_wechat.html`，节选）：

```html
<h2 style="font-size:19px; font-weight:bold; color:#D94F2B; ...">01　排版不该是写作流程里的一环</h2>
<p style="font-size:15px; color:#3B424B; line-height:1.9; ...">写完一篇长文，排版要四十分钟，粘进公众号还全乱了。</p>
```

生成的页面在浏览器里长这样（`assets/demo_output.png` 为示例产物的实际渲染截图，760px 宽）：

![示例输出](./assets/demo_output.png)

自检报告（`check_report.json`）：

```json
{
  "ok": true,
  "errors": [],
  "warnings": [],
  "stats": { "paragraphs": 12, "headings": 4, "tables": 1, "images": 0, "chars": 1832 }
}
```

跑一遍全部用例（3 个用例，含 docx 链路与 callout 断言）：

```bash
python scripts/run_eval.py     # 结果写入 tests/eval_report.md，有不通过则退出码 1
python -m unittest discover -s tests -v
```

---

## 项目结构

```
wechat-publisher-pro/
├── README.md
├── LICENSE                  # MIT
├── CHANGELOG.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── AI_LOG.md                # AI 使用日志（开发全程记录）
├── ATTRIBUTION.md           # 拿来说明：借鉴了谁、怎么改的
├── SKILL.md                 # Claude Skill 主指令，可直接安装使用
├── requirements.txt
├── scripts/
│   ├── wechat_publish.py    # 主转换器：Markdown/docx → 公众号 HTML / 知乎 md / txt
│   ├── validate_output.py   # 自检：禁用标签、class/id、内联样式、图片宽度、外链图
│   └── run_eval.py          # 回归评测：跑 tests/cases 并生成 eval_report.md
├── references/
│   ├── publish_sop.md       # 从 HTML 到公众号发表的操作手册
│   ├── themes.md            # 主题配色规范与自定义方法
│   └── wechat_restrictions.md  # 公众号编辑器限制清单（自检规则的依据）
├── tests/
│   ├── cases/               # 3 个用例：基础 md、callout、docx
│   ├── test_pipeline.py     # unittest：转换链路 + 自检 + 结构断言
│   └── eval_report.md       # run_eval.py 的产物
├── examples/
│   ├── demo_article.md
│   ├── README.md
│   └── expected/            # 示例输出（html / zhihu md / txt / check_report.json）
├── assets/                  # README 用图
├── docs/
│   └── architecture.md      # 转换管线与设计取舍
└── .github/
    ├── workflows/ci.yml     # GitHub Actions：多版本 Python 跑测试 + 评测
    ├── ISSUE_TEMPLATE/      # bug / feature 模板
    └── PULL_REQUEST_TEMPLATE.md
```

---

## 参数一览

| 参数 | 作用 |
| --- | --- |
| `-o, --output` | 单文件模式下指定 HTML 输出路径 |
| `--outdir` | 输出目录（默认与源文件同目录） |
| `--theme` | `sunrise` / `ink` / `blossom` / `minimal` |
| `--formats` | `html,zhihu,text`，逗号分隔，可任意组合 |
| `--no-toc` | 不生成目录（`h2` 少于 2 个时本来也不生成） |
| `--no-footer` | 不追加页脚版权 |
| `--batch` | 转换目录下所有 `.md` / `.markdown` / `.txt` / `.docx` |
| `--strict` | 自检不通过时返回非零退出码 |

## 主题

`--theme` 四选一，也可以在 front matter 里写 `theme: ink` 覆盖命令行参数。

| 值 | 风格 | 适合 |
| --- | --- | --- |
| `sunrise` | 暖橙 | 默认，通用个人号 |
| `ink` | 墨绿 | 长文、知识类 |
| `blossom` | 樱粉 | 生活、校园、个人向 |
| `minimal` | 极简灰 | 干货、教程 |

自定义主题只需在 `scripts/wechat_publish.py` 的 `THEMES` 字典里加一项（title / h2 / h3 / body / accent 等色值），步骤见 [`references/themes.md`](./references/themes.md)。

## Callout 高亮框

在引用块里写标记即可，`[!NOTE]` 后面的文字就是框内标题：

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

不带标记的普通引用块渲染成「摘录」样式。

---

## 技术栈

- **语言**：Python 3.9+（在 3.9 / 3.10 / 3.11 / 3.12 上跑 CI）
- **Markdown 解析**：`markdown`（扩展 `fenced_code` / `tables` / `attr_list` 关闭）
- **HTML 处理**：`beautifulsoup4` + `lxml`（标签替换、内联样式注入、结构校验）
- **Word 支持**：`python-docx`（读取标题层级、加粗、列表、表格）
- **测试**：`unittest`（零额外依赖，clone 后可直接跑）+ `run_eval.py` 用例评测
- **CI**：GitHub Actions（多 Python 版本测试 + 评测报告 artifact）
- **AI 集成**：开发全程由 Claude / 豆包辅助完成，详见 `AI_LOG.md`；运行时不依赖任何 LLM API，纯本地转换

---

## AI 生成说明

本项目使用 AI 辅助开发：仓库骨架、README 初稿、测试用例（12 项）、CI 配置均由 AI 生成后人工审校，核心转换逻辑在 9 轮迭代中由 AI 产出、人工定位问题并回填约束。逐轮 prompt、产出与人工修正见 [AI_LOG.md](./AI_LOG.md)。

## 借鉴来源

转换器的初始结构来自挑战提供的 starter kit，排版规则参考了微信公众平台编辑器的实际限制与若干开源排版项目。逐条来源与改动说明见 [ATTRIBUTION.md](./ATTRIBUTION.md)。

## 贡献

欢迎提 Issue 和 PR。新增主题、补充用例、修正排版规则都很适合作为第一个 PR，流程见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## License

[MIT](./LICENSE) © 2026 刘衡慧

