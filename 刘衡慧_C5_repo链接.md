# 刘衡慧_C5_repo链接

> 项目：**wechat-publisher-pro** — 输入 Markdown / Word，输出可直接粘贴进公众号编辑器的排版 HTML
> 仓库地址：`https://github.com/liuhenghui/wechat-publisher-pro`
> 状态：**代码与文档已完成、本地可运行；仓库待推送（推送需要 GitHub 账号登录授权，属账号持有者操作）**

---

## 一、一句话项目说明（群里分享用）

> 这是我的 C5 GitHub repo：`https://github.com/liuhenghui/wechat-publisher-pro` —— 输入一篇 Markdown 或 Word，一条命令就能得到能直接粘进公众号编辑器的排版 HTML（主题配色 + 高亮框 + 自动目录 + 自检），欢迎 star、fork、提 Issue！

---

## 二、链接填这里

| 项 | 值 |
| --- | --- |
| GitHub 仓库 | `https://github.com/liuhenghui/wechat-publisher-pro` |
| 若你的 GitHub 用户名不是 `liuhenghui` | 把上面链接和 README 徽章里的用户名替换成你自己的，全局替换即可（共 4 处：README 徽章 1 处、安装命令 1 处、issue 模板 config 2 处） |
| 仓库可见性 | 必须是 **Public**（Private 仓库别人 clone 不了，C5 核心分拿不到） |
| 本地仓库位置 | 同目录下的 `wechat-publisher-pro/`（完整可运行，已通过 12 项测试与 26 项评测） |

---

## 三、推送步骤（约 8 分钟，需账号持有者操作）

```bash
# 1. 安装 git（Windows 用 winget 一条命令）
winget install --id Git.Git -e --source winget

# 2. 进入本地仓库
cd wechat-publisher-pro

# 3. 初始化并提交（建议按 CHANGELOG 分 4 个 commit，体现迭代）
git init -b main
git add .
git commit -m "chore: 初始化仓库（v0.1 基础转换器 + 自检）"
# 若想还原迭代轨迹，可分批 add 对应文件分别提交，见 CHANGELOG 的版本划分

# 4. 在 GitHub 网页端 New repository，命名 wechat-publisher-pro，选 Public，不要勾选任何初始化文件
git remote add origin https://github.com/liuhenghui/wechat-publisher-pro.git
git push -u origin main
```

推送后在网页端确认三件事：

1. 仓库是 Public，README 正常渲染（徽章、表格、代码块都在）；
2. **Actions** 标签页里 CI 跑绿（4 个 Python 版本 × 2 个 OS）；
3. **Issues** 新建页能看到「Bug 报告 / 功能建议」两个表单。

---

## 四、为什么没有替你推送

- 这台电脑上没有 git，也没有任何 GitHub 登录态；创建公开仓库、推送代码都需要账号授权，属于账号持有者本人的操作。
- 按挑战规则，**用假链接或私有仓库充数没有意义**：评审第一条就是"别人能不能 clone 下来跑"。所以这里如实标注"待推送"，而不是贴一个 404 链接。

代码本身已经验证可用：本地 `python -m unittest discover -s tests -v` 12 项全绿，`python scripts/run_eval.py` 26/26 通过，示例产物自检 0 错误。推送只是最后一步搬运。

---

## 五、如果你暂时不想装 git

GitHub 网页端支持直接上传文件夹（**Add file → Upload files**），拖入 `wechat-publisher-pro/` 整个目录即可，但有两个注意点：

- 网页上传**不会**保留 `.github/workflows/ci.yml` 的 Actions 权限，需在 Settings → Actions 里确认 workflow 已启用；
- 网页上传是一次 commit，没有迭代轨迹。建议后续用 `git` 补几次有意义的小 commit（例如加 CHANGELOG 里的 `fix:` 项），"持续迭代"是 C5 的加分信号。
