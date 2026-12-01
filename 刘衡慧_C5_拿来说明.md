# 拿来说明（ATTRIBUTION）

本项目遵循「拿来主义」：**用别人的东西要写明、要改、要说清改在哪。** 下面逐条列出借鉴来源、具体用途、我的改动，以及许可证兼容性。

---

## 一、代码与内容来源

| # | 来源 | 用在哪里 | 我做了什么改动 | 许可 |
| --- | --- | --- | --- | --- |
| 1 | **C4B 挑战提供的 starter kit**（`c4b-wechat-publisher-starter`：`scripts/convert_to_wechat.py` 11.8KB、`references/wechat_restrictions.md`、`examples/sample_article.md`） | `scripts/wechat_publish.py` 的初始结构；`references/wechat_restrictions.md` 的限制清单 | 保留其「Markdown/docx 解析 + 标签清洗 + 样式内联」主干；在此之上重写为 10 项能力（主题系统、callout、自动目录、front matter、页脚、中文排版、图片内嵌、多格式、自检、批量），详见文件头注释 | 挑战材料，允许改造提交 |
| 2 | **Python-Markdown**（`markdown`） | Markdown → HTML 解析 | 直接依赖，未修改；关闭了 `attr_list` 等会引入 `class`/`id` 的扩展 | BSD-3-Clause |
| 3 | **BeautifulSoup4**（`beautifulsoup4`）+ **lxml** | HTML 结构遍历、标签替换、样式注入、自检 | 直接依赖，未修改 | MIT / BSD-3-Clause |
| 4 | **python-docx** | `.docx` 读取（标题层级、加粗、列表、表格） | 直接依赖，未修改 | MIT |
| 5 | **微信公众平台编辑器限制**（平台实际行为 + 官方帮助文档中关于外链、样式、图片的说明） | `references/wechat_restrictions.md`、`validate_output.py` 的 5 类检查 | 把"平台行为"整理成可机检的 5 条规则，并区分 error / warning 两级 | 事实性规则，不涉及版权 |
| 6 | **GitHub Actions 官方文档**（`actions/setup-python`、`actions/checkout` 的 README 示例） | `.github/workflows/ci.yml` | 按本项目的零依赖测试方式改写：去掉 pytest，改用 `unittest discover`；矩阵改为 3.9–3.12 + ubuntu/windows | MIT（文档示例） |
| 7 | **GitHub 官方 Issue 表单 / PR 模板格式**（`.github/ISSUE_TEMPLATE` 的 YAML form 语法） | `.github/ISSUE_TEMPLATE/*.yml`、`PULL_REQUEST_TEMPLATE.md` | 字段按本项目重写（版本、Python 版本、主题、源文件类型、`check_report.json`） | 格式规范，无版权限制 |
| 8 | **Elite20 C5 挑战说明中的 README 模板** | `README.md` 的章节骨架 | 保留必需章节（一句话 / 解决什么问题 / 快速开始 / 示例 / 结构 / 技术栈 / AI 说明 / 借鉴来源 / License），补充徽章、参数表、主题表、callout 语法、FAQ | 挑战材料 |
| 9 | **Keep a Changelog** 的版本日志约定 | `CHANGELOG.md` 的结构 | 按其 Added / Changed / Fixed 分类书写 | CC-BY-4.0（约定文本），本项目仅借用结构 |
| 10 | **Contributor Covenant 2.1** 的行为准则结构 | `CODE_OF_CONDUCT.md` | 精简为 5 条约 200 字版本，保留联系与处理流程 | CC-BY-4.0 |

---

## 二、明确没有使用的部分

为避免"看起来像借鉴、实际没用到"的含糊表述，以下内容**不是**来自他人代码：

- `THEMES` 四套配色的具体色值：由 AI 给初稿、我按对比度要求手动调整定稿（过程见 `AI_LOG.md` R4）。
- callout 的四种标记语法（`[!NOTE]` / `[!TIP]` / `[!WARN]` / `[!QUOTE]`）：本项目自定义，不对应任何现有项目的语法。
- 中文排版规则（中英文间距、半角标点转全角）：按常见中文排版惯例实现，未复制具体实现代码。
- `validate_output.py` 的检查项拆分与 error/warning 分级：按公众号实际限制自行设计。
- 示例文章 `examples/demo_article.md`：原创。

---

## 三、许可证兼容性

| 依赖 | 许可证 | 与本项目 MIT 的关系 |
| --- | --- | --- |
| markdown | BSD-3-Clause | 宽松许可，可商用、可再分发，保留版权声明即可 |
| beautifulsoup4 | MIT | 兼容 |
| lxml | BSD-3-Clause | 兼容 |
| python-docx | MIT | 兼容 |

本项目以 **MIT** 发布（见 `LICENSE`）。运行时通过 `pip` 安装上述依赖，不把其源码打包进本仓库，因此只需在本文档保留来源与许可说明。

---

## 四、如果我要用别人的 C5

按挑战规则，fork 别人的仓库再改进也是有效提交。我的做法会是：

1. 在本文档新增一行，写清 fork 自哪个仓库、哪个 commit；
2. 在自己的 README 顶部标注 "forked from …"；
3. 把改动以 PR 形式回馈原仓库，而不是只在自己 fork 上默默改。

这条同样适用于后续维护者。
