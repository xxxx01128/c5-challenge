# 示例（examples）

这个目录放**可直接跑的输入**和**对应的期望输出**，用来验证 `clone` 下来的仓库是不是真的能工作。

| 文件 | 说明 |
| --- | --- |
| `demo_article.md` | 示例源稿：带 front matter、4 个 callout、表格、代码块、二级/三级标题 |
| `expected/demo_article_wechat.html` | 公众号 HTML（`--theme ink`）的实际产物 |
| `expected/demo_article_zhihu.md` | 知乎 Markdown 产物 |
| `expected/demo_article_plain.txt` | 纯文本产物 |
| `expected/check_report.json` | 上述 HTML 的自检报告（应为 `"ok": true`、0 错误） |

## 自己跑一遍

```bash
python scripts/wechat_publish.py examples/demo_article.md --outdir examples/_out --theme ink --formats html,zhihu,text --strict
```

产物会写到 `examples/_out/`（已被 `.gitignore` 忽略，不污染仓库）。

## 和 expected 对比

```bash
# Windows PowerShell
Compare-Object (Get-Content examples\expected\demo_article_wechat.html) `
               (Get-Content examples\_out\demo_article_wechat.html)

# macOS / Linux
diff examples/expected/demo_article_wechat.html examples/_out/demo_article_wechat.html
```

> 注意：产物里含生成时的时间戳（页脚年份）与 base64 图片，严格 `diff` 可能有差异；结构一致即可。核心是 `check_report.json` 的 `ok` 为 `true`。
