# AI 使用日志（AI_LOG）

> 项目：**wechat-publisher-pro** — Markdown / Word → 公众号可粘贴 HTML
> 周期：2026-12-01（能力开发，对应 C4B）→ 2026-12-02（开源仓库化，对应 C5）
> 使用的 AI 工具：Claude（Skill 与脚本开发）、豆包 Doubao（本地执行、测试与仓库化）
> 人工职责：定 IO 契约、核对公众号真实限制、逐轮验收产物、定位失败原因、决定取舍

本日志按 Elite20「AI-First」第二原则记录。原则是：**AI 不是一键生成器，而是被反复校准的合作者。** 下面每一轮都写清 prompt、AI 产出、我的判断与修正，以及可复核的证据文件；失败的那几轮同样保留。

---

## 一、协作方式总览

| 阶段 | AI 做什么 | 我做什么 | 证据 |
| --- | --- | --- | --- |
| 0 读材料 | — | 读挑战说明、starter kit、公众号限制清单 | `references/wechat_restrictions.md` |
| 1 定契约 | 帮我列出「输入/输出/失败模式」三种方案并比较 | 拍板 IO 契约（一条命令、四种主题、三格式、自检） | `SKILL.md` 核心承诺表 |
| 2 骨架 | 生成目录结构与脚本骨架 | 删掉不需要的抽象层，改成单文件可跑 | `scripts/wechat_publish.py` |
| 3 转换核心 | 写 Markdown→HTML、样式内联、标签清洗 | 对照公众号真实限制逐条验收，打回 2 次 | `scripts/wechat_publish.py` |
| 4 主题与 callout | 生成 4 套配色、callout 解析、自动目录 | 调色值、定 4 种标记语法、修目录序号重复 | `THEMES`、`CALLOUT_META` |
| 5 自检 | 写 `validate_output.py` 的 5 类检查 | 补「图片 max-width」规则、把外链图降级为 warning | `scripts/validate_output.py` |
| 6 评测 | 写 `run_eval.py` 与 3 个用例 | 设计结构断言（目录、callout 数、主题色、页脚） | `tests/eval_report.md`（26/26 通过） |
| 7 仓库化 | 生成 README 初稿、LICENSE、CI、issue 模板、unittest | 审校事实、改掉 AI 编的安装步骤、补拿来说明 | 本仓库 `.github/`、`tests/` |

---

## 二、逐轮记录

### R1｜读 starter，先别写代码

**Prompt（原文要点）**

> 这是一个公众号排版 starter kit（`scripts/convert_to_wechat.py` 11.8KB，`references/wechat_restrictions.md`）。先别改代码：告诉我它已经解决了什么、没解决什么、如果要做成「一条命令出成品」还缺哪几块，按优先级排。

**AI 产出**：列出 6 个缺口（无主题、无目录、无 metadata、无自检、无多格式、无批量），并把「自检」排在第一位，理由是"排版出错时用户无法判断是源稿问题还是转换问题"。

**我的判断**：接受优先级，但否掉 AI 提议的「先做 GUI 预览」——超出挑战范围，且公众号最终效果只能在手机端确认。

**留下**：`references/wechat_restrictions.md`（starter 原文保留，作为自检规则的依据）。

---

### R2｜定 IO 契约（AI 给三案，我选一案）

**Prompt**

> 给这个转换器设计三种 IO 契约：极简版、功能全版、Agent 友好版。每种写清命令行长什么样、输出什么文件、失败时怎么表现。不要写代码。

**AI 产出对比**：

| 方案 | 命令 | 输出 | 失败表现 |
| --- | --- | --- | --- |
| 极简 | `convert.py in.md` | 同名 html | 抛异常 |
| 功能全 | `convert.py in.md --theme --formats --toc...` | 多文件 | 打印错误 |
| Agent 友好 | 同上 + `--strict` + 结构化 `check_report.json` | 多文件 + 报告 | 非零退出码 |

**我的选择**：功能全 + Agent 友好的合并版——**默认就把自检跑掉，`--strict` 时把自检结果变成退出码**。理由：这个技能最终要被 Agent 调用，退出码是唯一可靠的失败信号；同时人也能直接看 JSON。

**修正**：AI 最初把 `--formats` 设计成 `--zhihu --text` 三个开关，我改成 `--formats html,zhihu,text` 一个参数——批量转换时开关组合会爆炸。

**证据**：`SKILL.md` 的「核心承诺（IO 契约）」表就是这一轮的产物。

---

### R3｜转换核心：第一版被自检打回

**Prompt**

> 按刚定的契约实现 `scripts/wechat_publish.py`：Markdown → 公众号 HTML，样式全部内联，禁用标签清洗掉，支持 docx。用 markdown + beautifulsoup4 + lxml。输出必须能过 `validate_output.py`。

**AI 产出（v1）**：函数拆分清晰（`parse_markdown` / `build_soup` / `apply_inline_styles` / `render`），但用了 `div` 做 callout 容器、`section` 做分节。

**失败**：跑自检 12 处错误——`<div>` `class=` 全部命中禁用规则。v1 的产物留证在 `source/runs/v1_smoke/`（`check_report.json` 记了当时的错误数）。

**我的修正**：把「容器只能用 `p` / `table` / `blockquote`」写死成约束回灌给 AI，并要求**每改一版必须自跑 `validate_output.py`**。AI 第二版把 callout 改成带 `border-left` 的 `p`，自检归零。

**教训**：AI 会用"前端常识"（div + class）解题，而公众号的规则是反常识的。约束必须显式写进 prompt，不能指望它记得。

---

### R4｜主题系统：AI 给色值，我改对比度

**Prompt**

> 加 4 套主题（sunrise / ink / blossom / minimal），每套给 title、h2、h3、body、muted、accent、accent_soft、code_bg、quote_border 九个色值。要求正文与背景对比度不低于 7:1，h2 与正文有明显区分。

**AI 产出**：4 套配色一次给全，但 `sunrise` 的正文色 `#8A9199` 对比度只有 3.1:1，手机上看发灰。

**我的修正**：正文改 `#3B424B`，muted 才用 `#8A9199`；`blossom` 的 h2 从 `#E86FA5` 压到 `#C2477F`（浅粉在公众号白底上会糊）。这一步是我手动调色，AI 只提供起点。

**证据**：`scripts/wechat_publish.py` 的 `THEMES`；`references/themes.md` 记录了对比度要求。

---

### R5｜自动目录的序号重复 bug

**现象**：第一版目录里出现「01 01 排版不该是…」——标题编号被加了两次。

**AI 第一次诊断**：说"markdown 的 toc 扩展重复渲染"，建议关掉扩展。**这个诊断是错的**：扩展本来就没开。

**我的定位**：读代码发现 `add_numbering()` 在 `build_toc()` 之后又对 h2 文本做了一次编号替换，而目录是从已编号的 h2 文本生成的，所以第二次编号叠上去。

**修正**：把顺序固定为「先 build_toc（读原始 h2 文本）→ 再 add_numbering」。并把这条写进 `SKILL.md` 的排错表（"若自定义主题请勿改调用顺序"），防止后来者改回去。

**教训**：AI 的第一次归因经常是"最像的那个原因"，不是真原因。**必须自己看代码验证**，否则会改错地方还引入新 bug。

---

### R6｜自检脚本：从"报错"到"分级"

**Prompt**

> 写 `validate_output.py`，检查公众号的五类真实限制。要求：能被 `run_eval.py` import，返回 dict；`--strict` 时退出码 1。

**AI 产出**：5 类检查齐全，但把「外链图片」当成 error。

**我的修正**：外链图不是错误——公众号会丢弃它，但文章本身仍然可发，应该给 warning + 提示"粘贴后到素材库重传"。改成 error 会让大量正常稿件被 --strict 拦住。同理补了「图片必须有 max-width:100%」这条硬规则（AI 漏了）。

**证据**：`scripts/validate_output.py` 的 `errors` / `warnings` 分流；`check_report.json` 结构。

---

### R7｜评测用例：断言写太松等于没写

**Prompt**

> 写 `run_eval.py` 和 3 个用例（基础 md、callout、docx），每个用例声明 must_contain / must_not_contain / callout 数量。

**AI 第一版**：must_contain 只写文章标题，must_not_contain 只写 `<h1`。跑出来"全部通过"，但实际 callout 全没渲染也检测不出来。

**我的修正**：按「每条断言都要能抓住一次真实回归」重写断言——加入 `本文目录`、`pnpm install`（代码块）、`def hello`（代码高亮）、callout 4 条各自的标题词、`[!NOTE]` 必须消失、`<table` 必须存在。最终 3 用例 26 项检查。

**证据**：`tests/eval_report.md`（26/26 通过）、`tests/cases/`。

---

### R8｜C5 仓库化：AI 生成初稿，我删掉编造的部分

**Prompt**

> 把这个技能做成一个公开 GitHub 仓库：README 按 C5 模板（一句话、解决什么问题、快速开始、示例、结构、技术栈、AI 说明、借鉴来源、License），补 LICENSE(MIT)、.gitignore、AI_LOG、ATTRIBUTION、CONTRIBUTING、CHANGELOG、issue 模板、PR 模板、GitHub Actions CI、unittest 测试。

**AI 产出**：结构齐了，但三处必须改：

1. README 的安装命令写成 `pip install wechat-publisher-pro`——**这个包并不在 PyPI 上，是编的**。改成 `pip install -r requirements.txt`。
2. CI 里写 `pytest`，但仓库没有 pytest 依赖。改成 `python -m unittest discover -s tests`，保证 clone 后零额外依赖就能跑。
3. 提议在 README 放"平均节省 40 分钟/篇"的性能数字——没有测量依据，删掉，只保留"30–45 分钟 → 1 分钟以内"的过程描述（这是我自己排版时的实际感受，不作为量化承诺）。

**我的补充（非 AI 生成）**：拿来说明逐条核对（starter 的哪些文件被用、怎么改的）、issue 模板里的字段、CI 的矩阵版本。

**验证**：本地 `python -m unittest discover -s tests -v` 全绿；`python scripts/run_eval.py` 26/26。

---

### R9｜截图暴露的代码块 bug（仓库化之后才发现的）

**怎么发现的**：C5 要给 README 放一张示例产物的渲染截图。截完图一看，代码块里的 `def hello(...)` 和 `return ...` 挤在同一行——但 3 个用例的 26 项断言全过了。

**为什么断言没抓到**：`run_eval.py` 的 `case_basic.md` 只断言「包含 `def hello`」，没断言换行。断言只检查文本存在，不检查结构，所以"能拼起来"的 bug 一路绿灯。

**AI 诊断**：说 `html.parser` 不支持 `<br>` 自闭合标签。**不完全对**——问题在我自己的实现路径：先把代码 `html.escape` 成字符串，再 `.replace("\n", "<br>")`，然后交给 `BeautifulSoup(fragment, "html.parser")` 片段解析，`<br>` 在这一步被折叠成了空白。

**修正**：`handle_pre` 改为按行构建——每行一个 `NavigableString`，行间 `soup.new_tag("br")`，缩进用 `&nbsp;`。并新增 `test_code_block_keeps_line_breaks_and_indent`，断言产物里必须有 `<br/>` 与 `\u00a0`。

**教训**：**截图是最便宜的结构测试。** 断言告诉你"内容在不在"，截图告诉你"人看着对不对"。这次是两个都做了才发现不一致；如果只跑测试，这个 bug 会直接进 C5 仓库。

---

## 三、手动完成的部分（反向举证）

按规则，不是 AI 生成的部分要说明原因：

| 内容 | 为什么手动 |
| --- | --- |
| 主题色值最终定稿 | AI 给的浅色系在手机白底上对比度不足，需要人眼看 + 对比度计算 |
| 公众号限制清单核对 | 规则来自平台实际行为，AI 记忆里有版本偏差，逐条对照 `references/wechat_restrictions.md` 人工确认 |
| R5 的 bug 定位 | AI 首次归因错误，人工读代码定位（见 R5） |
| 拿来说明（ATTRIBUTION） | 涉及"我到底用了谁的什么"，必须自己核对，不能由 AI 代述 |
| README 中所有命令 | 逐条在本地真跑一遍，跑不通就删（见 R8 第 1、2 条） |

---

## 四、失败经验汇总（同时用于 AAR）

1. **把前端常识带进公众号**：v1 用 `div` + `class`，全被禁用规则打回。约束要写进 prompt，不能靠 AI 自觉。
2. **相信 AI 的第一次归因**：目录重复编号被误判为 markdown 扩展问题，浪费一轮。此后固定流程：AI 给假设 → 我读代码验证 → 再改。
3. **断言太软**：评测全绿但功能没生效，比没有评测更危险。断言必须能抓住一次真实回归。
4. **AI 会编造"看起来很专业"的细节**：PyPI 包名、性能数字、CI 里的 pytest。凡是写进 README 的命令和数字，必须本地可验证。
5. **一次性 prompt 出不来好产物**：9 轮里真正让质量跳变的是 R3（约束回灌）和 R7（断言重写），都是"打回重做"带来的。

---

## 五、可复核的证据链

| 证据 | 位置 |
| --- | --- |
| 转换器源码与主题/callout 实现 | `scripts/wechat_publish.py` |
| 自检规则与分级 | `scripts/validate_output.py` |
| 评测脚本与报告（26/26） | `scripts/run_eval.py`、`tests/eval_report.md` |
| 3 个用例（md / callout / docx） | `tests/cases/` |
| 单元测试 | `tests/test_pipeline.py` |
| CI 配置 | `.github/workflows/ci.yml` |
| 示例输入与输出 | `examples/` |
| AAR 复盘 | `刘衡慧_C5_复盘AAR.md`（交付目录） |

