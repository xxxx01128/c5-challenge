# 架构说明（docs/architecture.md）

## 一句话

Markdown/docx → 中间 HTML → BeautifulSoup 结构重写（样式内联 + 标签清洗）→ 自检 → 多格式导出。

## 管线

```
源文件 (.md / .docx / .txt)
      │
      ├─ read_markdown() ── front matter 解析（title/author/date/abstract/theme）
      └─ read_docx()     ── python-docx 读标题层级 / 加粗 / 列表 / 表格
      │
      ▼
   raw HTML
      │
      ▼
convert_to_html()
      1. markdown → html（扩展：fenced_code / tables，关闭 attr_list 避免 class/id）
      2. callout 预处理：> [!TYPE] 标题 → 带 border-left 的 p（不用 div）
      3. 替换禁用标签（h1→p/h2、div/section→p、去掉 script/style/iframe）
      4. apply_inline_styles：按元素类型注入 style（全部来自 THEMES）
      5. build_toc：从**原始** h2 文本生成目录
      6. add_numbering：给 h2 加 01/02（必须在 build_toc 之后）
      7. 图片：相对路径 → base64 内嵌；统一 max-width:100%
      8. typography_pass：中英文间距、半角标点转全角
      9. clean_attributes：只保留白名单 CSS 属性，删除 class/id
      │
      ▼
  公众号 HTML ──► validate_output.check_html()
      │                 └─► check_report.json（error / warning 分级）
      ├─► to_zhihu_md()   ──► *_zhihu.md
      └─► to_plain_text() ──► *_plain.txt
```

## 五个设计取舍

**1. 单文件主脚本，不做多层包。**
这个工具的复杂度不足以支撑 `pipeline/`、`renderers/`、`utils/` 的分层。一个 700 行的 `wechat_publish.py` 比七个模块更容易被非程序员读懂和改。`validate_output.py` 拆开是因为它需要被 `run_eval.py` 和测试单独 import。

**2. 容器只用 `p` / `table` / `blockquote`。**
公众号编辑器会丢弃 `div`、`section`、`h1`，早期版本用 `div` 做 callout 导致自检 12 处错误（见 `AI_LOG.md` R3）。现在所有"框"都是带 `border-left` 的 `p`——视觉上一样，规则上合法。

**3. 样式全部内联，且只允许白名单属性。**
公众号不加载外部样式表，也不认 `class`。`clean_attributes()` 在最后一道工序里删掉全部 `class`/`id`，只保留 `CSS_WHITELIST` 里的属性，避免出现"浏览器里好看、粘进去全掉"的假成功。

**4. 自检分级：error 拦住，warning 只提示。**
- error：禁用标签、残留 class/id、块级元素缺 style、图片缺 `max-width` —— 这些必然导致排版坏掉。
- warning：外链图片（会被丢弃，但文章仍可发）、非白名单 CSS 属性（可能被忽略但不影响主体）。
把 warning 当 error 会让大量正常稿件无法通过 `--strict`，反而迫使使用者关掉自检。

**5. 目录在编号之前生成。**
`build_toc()` 读的是原始 h2 文本，`add_numbering()` 之后再加序号。顺序反了会出现「01 01 标题」的重复编号（`AI_LOG.md` R5 的 bug）。这条约束写进了 `SKILL.md` 的排错表。

## 可验证性

| 层 | 验证方式 | 失败表现 |
| --- | --- | --- |
| 单次转换 | 转换后立即 `check_html()`，写 `check_report.json` | `--strict` 时退出码 1 |
| 结构断言 | `run_eval.py` 对 3 个用例做 26 项断言 | 退出码 1，报告写入 `tests/eval_report.md` |
| 端到端 | `tests/test_pipeline.py` 12 项 unittest | `unittest` 失败 |
| 持续集成 | GitHub Actions 4 个 Python 版本 × 2 个 OS | PR 上红叉，阻断合并 |

## 已知限制

- 不支持自动发布：需要公众号管理员扫码登录，属于账号持有者的操作。
- 公众号不接受 `data:` 图片：base64 仅用于本地预览，粘贴后需在素材库重传。
- 表格列数建议 ≤ 4：手机端窄屏会挤压，脚本不做自动拆表。
- 不解析复杂 Word 样式（艺术字、文本框、嵌入图表）。

