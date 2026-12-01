# 贡献指南（CONTRIBUTING）

感谢你愿意改进这个项目。它是一个小工具，所以贡献门槛很低：加一套配色、补一个用例、修一处排版规则，都是合格的 PR。

---

## 一、先跑起来（3 分钟）

```bash
git clone https://github.com/liuhenghui/wechat-publisher-pro.git
cd wechat-publisher-pro
pip install -r requirements.txt

# 跑全部测试（零额外依赖，不需要 pytest）
python -m unittest discover -s tests -v
python scripts/run_eval.py
```

两个命令都通过（退出码 0），说明你的环境是干净的，可以开始改。

---

## 二、可以贡献什么

| 类型 | 怎么做 | 需要附什么 |
| --- | --- | --- |
| **新主题** | 在 `scripts/wechat_publish.py` 的 `THEMES` 加一项，同步更新 `references/themes.md` 与 README 主题表 | 一张浏览器渲染截图 + 正文对比度说明（≥ 7:1） |
| **新用例** | 在 `tests/cases/` 加源文件，在 `scripts/run_eval.py` 的 `EXPECT` 加断言 | 说明这个用例防的是哪一类回归 |
| **修排版规则** | 改 `apply_inline_styles` 或 `validate_output.py` | 说明依据（公众号的实际行为，最好附复现步骤） |
| **新输出格式** | 在 `--formats` 里加一种（如 Markdown 到小红书、头条） | 示例输出 + 自检是否仍 0 错误 |
| **文档** | README、references、docs | — |
| **修 bug** | 见下方 Issue 规范 | 最小复现源文件 |

**不建议的方向**（会提高维护成本，通常不合并）：引入需要登录的微信 API、加 GUI、把单文件拆成多层包、引入非必要第三方依赖。

---

## 三、开发约定

- **Python 3.9+**，只用标准库 + `requirements.txt` 里的依赖；新增依赖需要在 PR 里说明理由。
- **零配置可跑**：`clone` 后不装额外开发依赖就能测试（所以测试用 `unittest`，不用 `pytest`）。
- **不破坏 IO 契约**：命令行的现有参数不能改名或删除；新参数必须是可选的。
- **每次改动都要过自检**：转换器改动后，产物必须 `validate_output.py` 0 错误。
- **中文文案**：仓库文档用中文，代码注释与变量名用英文/拼音均可，但要一致。

### 提交信息

采用 `type: 简述` 的形式，一行说清做了什么：

```
feat: 新增 ocean 主题（深蓝长文向）
fix: 修复 h2 数量为 1 时不生成目录的问题
test: 补 docx 表格列数 > 4 的用例
docs: README 补充 ImageMagick 截图说明
chore: CI 矩阵加入 Python 3.13
```

### 分支与 PR

1. 从 `main` 切分支：`git checkout -b feat/ocean-theme`
2. 改完跑测试：`python -m unittest discover -s tests -v && python scripts/run_eval.py`
3. 提交并推送，开 PR，按模板填：**改了什么 / 为什么 / 怎么验证的**
4. 一个 PR 只做一件事；顺手格式化无关文件会让 review 变慢

---

## 四、Issue 规范

提 bug 请带上这四项，缺一项通常无法复现：

1. 运行命令（完整，含参数）
2. 源文件（可脱敏，但保留结构：标题层级、callout、表格、图片）
3. `check_report.json` 内容或终端输出
4. Python 版本与操作系统

功能建议请说明**使用场景**（谁在什么情况下会用到），而不只是"希望加一个 XX 参数"。

---

## 五、PR 合并标准

- [ ] 测试通过（`unittest` + `run_eval.py`）
- [ ] 转换器改动后自检 0 错误
- [ ] 新功能有对应用例或示例
- [ ] 文档同步更新（README / references 至少一处）
- [ ] 没有提交 `__pycache__`、临时输出、`check_report.json` 等产物
- [ ] 如果用到他人代码，在 `ATTRIBUTION.md` 增加一行

---

## 六、行为准则

参与本项目即表示同意遵守 [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md)。简单说：对事不对人，新手问题也认真回答。
