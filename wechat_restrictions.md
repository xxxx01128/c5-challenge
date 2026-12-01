# 公众号 HTML 限制清单

这份清单是 `scripts/wechat_publish.py` 清洗规则和 `scripts/validate_output.py` 检查项的共同依据。

## 标签黑白名单

| 允许 | 说明 |
| --- | --- |
| `p` | 段落，唯一可靠的块级容器 |
| `h2` / `h3` | 标题（`h1` 被禁止） |
| `ul` / `ol` / `li` | 列表 |
| `span` | 行内样式载体，加粗/斜体/代码都用它 |
| `img` | 图片（必须带 `max-width:100%`） |
| `a` | 链接（外链在公众号内会被限制跳转，建议改成纯文本） |
| `table` / `tr` / `th` / `td` | 表格 |
| `br` | 换行 |

| 禁止 | 处理方式 |
| --- | --- |
| `h1` | 事件标题被吃掉；正文中的 h1 降级为 h2 |
| `div` / `section` / `article` | 统一改名 `p` |
| `script` / `iframe` / `form` / `input` | 直接删除 |
| `style`（标签）| 删除，样式必须 inline |
| `video` / `audio` | 删除（公众号不支持直接嵌入） |
| `class` / `id` | 删除，公众号不解析选择器 |
| `svg` | 不保留，保存时消失，需要时导出 PNG |
| `thead` / `tbody` | 拆掉，只留 `tr` |

## CSS 规则

只有 inline style 生效。允许的属性（白名单）：

```
color, background-color, font-size, font-weight, font-family, line-height,
text-align, font-style, margin*, padding*, border*, border-radius,
border-collapse, text-decoration, letter-spacing, max-width, width, height,
display, overflow-x, vertical-align
```

不支持的典型项：`position`、`float`、`flex`、`grid`、`transform`、`animation`、`box-shadow`（部分版本会被吃掉）。

## 图片

- 外链图片粘贴后大概率裂图，必须在公众号素材库重新上传。
- `data:image/...;base64` 仅用于本地预览，公众号编辑器不接受。
- 统一加 `max-width:100%; height:auto;` 防止手机端溢出。

## 长度与保存

- 单篇正文建议 2000–5000 字，过长会触发编辑器卡顿甚至保存失败。
- 一次粘贴内容过多时，建议先在编辑器里保存草稿再继续粘贴剩余部分。

## 自检项映射

| 检查项 | 对应限制 |
| --- | --- |
| 禁用标签残留 | 标签黑名单 |
| `class` / `id` 残留 | 选择器不解析 |
| 块级元素缺 `style` | 只认 inline CSS |
| 图片缺 `max-width:100%` | 移动端溢出 |
| 外链图片（警告） | 图片必须走公众号 CDN |
