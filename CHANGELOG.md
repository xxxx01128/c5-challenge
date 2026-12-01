# 更新日志（CHANGELOG）

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

## [1.1.1] - 2026-12-02

### Fixed
- **代码块换行丢失**：`handle_pre` 先把代码转义成字符串、再塞 `<br>` 交给 BeautifulSoup 片段解析，`<br>` 被折叠，导致多行代码被拼成一行（示例文章里 `def hello` 与 `return` 挤在同一行）。改为按行构建 `NavigableString` + `soup.new_tag("br")`，缩进用 `&nbsp;` 保留。
- 新增回归测试 `test_code_block_keeps_line_breaks_and_indent`（12 项 unittest 全绿）。

## [1.1.0] - 2026-12-02

开源仓库化（对应 C5 挑战）。转换能力不变，补齐"别人能看懂、能复现、能参与"的部分。

### Added
- `README.md` 按开源项目标准重写：一句话 IO、解决什么问题、安装/使用、示例输入输出、项目结构、参数表、主题表、callout 语法、FAQ
- `LICENSE`（MIT）、`.gitignore`
- `AI_LOG.md`（9 轮 AI 协作记录，含失败经验与一个上线前才发现的代码块 bug）、`ATTRIBUTION.md`（逐条来源与改动）
- `CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`CHANGELOG.md`
- `.github/workflows/ci.yml`：Python 3.9–3.12 × ubuntu/windows 跑 `unittest` 与 `run_eval.py`
- `.github/ISSUE_TEMPLATE/`（bug / feature 表单）、`.github/PULL_REQUEST_TEMPLATE.md`
- `tests/test_pipeline.py`：12 项 unittest（转换链路、禁用标签、主题色、callout 数量、docx、多格式、批量、自检通过、代码块换行）
- `examples/`：`demo_article.md` 与三种格式的期望输出
- `docs/architecture.md`：转换管线与设计取舍
- `assets/demo_output.png`：示例产物的实际渲染截图

### Changed
- 安装方式明确为 `pip install -r requirements.txt`（此前文档里出现的 `pip install wechat-publisher-pro` 是错的，包不在 PyPI 上）
- CI 从 pytest 改为 `unittest discover`，保证 clone 后零额外依赖即可测试

### Fixed
- README 中示例路径与仓库实际结构对齐（`examples/expected/`）

## [1.0.0] - 2026-12-01

可作为技能交付使用（对应 C4B 挑战）。

### Added
- 主题系统：`sunrise` / `ink` / `blossom` / `minimal` 四套配色
- callout 高亮框：`[!NOTE]` / `[!TIP]` / `[!WARN]` / `[!QUOTE]`，普通引用块渲染为「摘录」
- 自动目录（从 `h2` 生成，带 01/02 序号；`h2` 少于 2 个时不生成）
- front matter：标题 / 作者 / 日期 / 摘要 / 主题
- 中文排版修正：中英文间距、半角标点转全角
- 本地图片 base64 内嵌（预览可用，粘贴后需在素材库重传）
- 多格式输出：公众号 HTML / 知乎 Markdown / 纯文本
- 批量转换 `--batch`
- 自动页脚版权（`--no-footer` 可关）
- `scripts/run_eval.py` 与 3 个用例（基础 md、callout、docx），26 项断言全部通过
- `references/`：`publish_sop.md`、`themes.md`、`wechat_restrictions.md`

### Fixed
- 目录序号重复（编号在目录生成之后又被加了一次）
- callout 使用 `div` 容器导致自检全部失败，改为带 `border-left` 的 `p`
- `h1` 被当成文章标题吃掉后，正文一级标题消失的问题（在文档中明确改为 `##` 的用法）

## [0.2.0] - 2026-12-01

### Added
- `scripts/validate_output.py`：5 类自检（禁用标签、class/id、inline style、图片宽度、外链图），error/warning 分级，`--strict` 退出码
- 每次转换自动生成 `check_report.json`

## [0.1.0] - 2026-12-01

### Added
- 基于 starter kit 的首版转换器：Markdown / docx → 公众号 HTML，标签清洗与样式内联
- 首个可跑通的样例输出（`source/runs/v1_smoke/`，当时自检仍有 12 处错误，见 `AI_LOG.md` R3）


