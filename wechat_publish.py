#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wechat_publish.py — 公众号文章生成流水线（基于 starter kit 改造）

Markdown / Word  →  公众号可粘贴 HTML（+ 知乎 Markdown / 纯文本）

与 starter kit 的差异：
  1. 主题系统（4 套配色，配置文件化）
  2. callout 高亮框（> [!NOTE] / [!TIP] / [!WARN] / [!QUOTE]）
  3. 自动目录（从 h2 生成，带序号）
  4. 文章元数据（front matter：标题/作者/日期/摘要/封面）
  5. 自动页脚版权
  6. 中文排版优化（中英文间距、半角标点转全角）
  7. 本地图片 base64 内嵌（预览可用）
  8. 多格式输出（html / 知乎 md / 纯文本）
  9. 输出自检（validate_output.py，可失败退出）
 10. 批量转换

用法：
    python scripts/wechat_publish.py article.md -o out.html --theme sunrise
    python scripts/wechat_publish.py article.md --formats html,zhihu,text
    python scripts/wechat_publish.py ./drafts --batch --theme ink
"""

import argparse
import base64
import html as html_lib
import json
import os
import re
import sys
from datetime import date
from pathlib import Path


# ============================================================
# 依赖
# ============================================================

REQUIRED = ["markdown", "bs4", "docx", "lxml"]


def ensure_deps(auto=True):
    missing = []
    for mod, pkg in (("markdown", "markdown"), ("bs4", "beautifulsoup4"),
                     ("docx", "python-docx"), ("lxml", "lxml")):
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)
    if missing and auto:
        import subprocess
        print(f"[deps] 安装缺失依赖: {', '.join(missing)} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", *missing, "-q"])
        print("[deps] 完成")
    elif missing:
        raise SystemExit(f"缺少依赖: {', '.join(missing)}，请先 pip install")


ensure_deps()

import markdown
from bs4 import BeautifulSoup, NavigableString


# ============================================================
# 主题系统
# ============================================================

THEMES = {
    "sunrise": {
        "label": "日出橙（默认）",
        "title": "#1F2933", "h2": "#D94F2B", "h3": "#243B53",
        "body": "#3B424B", "muted": "#8A9199",
        "accent": "#E4572E", "accent_soft": "#FFF3EE",
        "code_bg": "#F7F3F0", "quote_border": "#E4572E",
    },
    "ink": {
        "label": "墨绿（沉稳长文）",
        "title": "#14261F", "h2": "#1B6E52", "h3": "#1B4332",
        "body": "#37423D", "muted": "#87968F",
        "accent": "#2D8C6B", "accent_soft": "#EDF7F2",
        "code_bg": "#F2F7F4", "quote_border": "#2D8C6B",
    },
    "blossom": {
        "label": "樱粉（个人号/生活向）",
        "title": "#3A2230", "h2": "#C2477F", "h3": "#7A3354",
        "body": "#443941", "muted": "#9C8D95",
        "accent": "#DE6C9E", "accent_soft": "#FDF0F5",
        "code_bg": "#FAF3F6", "quote_border": "#DE6C9E",
    },
    "minimal": {
        "label": "极简灰（知识/干货）",
        "title": "#111111", "h2": "#111111", "h3": "#333333",
        "body": "#333333", "muted": "#999999",
        "accent": "#444444", "accent_soft": "#F7F7F7",
        "code_bg": "#F5F5F5", "quote_border": "#999999",
    },
}

CALLOUT_META = {
    "note": ("#2F6FED", "#EEF3FF", "📘"),
    "tip": ("#1B9A59", "#ECFAF1", "🔧"),
    "warn": ("#C2410C", "#FFF4EC", "⚠️"),
    "quote": ("#7C3AED", "#F5F0FF", "💬"),
}

CALLOUT_LABEL = {"note": "知识点", "tip": "实践提示", "warn": "注意", "quote": "摘录"}


def styles_for(theme_name):
    t = THEMES[theme_name]
    return {
        "title": (f"font-size:24px; font-weight:bold; line-height:1.45; "
                  f"color:{t['title']}; margin:0 0 10px 0; text-align:left;"),
        "meta": (f"font-size:13px; color:{t['muted']}; line-height:1.8; "
                 f"margin:0 0 18px 0;"),
        "abstract": (f"background-color:{t['accent_soft']}; border-left:3px solid "
                     f"{t['accent']}; padding:14px 16px; margin:0 0 22px 0; "
                     f"font-size:15px; line-height:1.8; color:{t['body']};"),
        "toc": (f"background-color:#FAFAFA; border:1px solid #ECECEC; "
                f"padding:14px 16px; margin:0 0 24px 0;"),
        "toc_title": (f"font-size:14px; font-weight:bold; color:{t['accent']}; "
                      f"margin:0 0 8px 0; letter-spacing:0.05em;"),
        "toc_item": (f"font-size:14px; line-height:2; color:{t['body']}; margin:0;"),
        "h2": (f"font-size:20px; font-weight:bold; line-height:1.5; color:{t['h2']}; "
               f"margin:30px 0 12px 0; padding-left:10px; "
               f"border-left:4px solid {t['accent']};"),
        "h3": (f"font-size:17px; font-weight:bold; line-height:1.6; color:{t['h3']}; "
               f"margin:22px 0 8px 0;"),
        "p": (f"font-size:16px; line-height:1.85; color:{t['body']}; "
              f"margin:14px 0; letter-spacing:0.02em;"),
        "li": (f"font-size:16px; line-height:1.85; color:{t['body']}; margin:6px 0;"),
        "ul": "margin:14px 0; padding-left:24px;",
        "ol": "margin:14px 0; padding-left:24px;",
        "strong": f"font-weight:bold; color:{t['h2']};",
        "em": "font-style:italic;",
        "quote": (f"background-color:{t['accent_soft']}; color:{t['body']}; "
                  f"border-left:3px solid {t['quote_border']}; padding:10px 14px; "
                  f"margin:14px 0; font-size:15px; line-height:1.8;"),
        "code_inline": ("background-color:#F3F3F3; color:#B4453A; font-size:14px; "
                        "padding:2px 5px; border-radius:3px;"),
        "code_block": (f"background-color:{t['code_bg']}; color:#333333; font-size:13.5px; "
                       f"line-height:1.75; padding:14px 16px; margin:16px 0; "
                       f"border-radius:4px; overflow-x:auto;"),
        "table": "border-collapse:collapse; width:100%; margin:18px 0; font-size:14px;",
        "th": (f"background-color:{t['accent_soft']}; color:{t['title']}; "
               f"font-weight:bold; padding:9px 10px; text-align:left; "
               f"border:1px solid #E6E6E6;"),
        "td": (f"padding:9px 10px; border:1px solid #E6E6E6; color:{t['body']}; "
               f"line-height:1.7;"),
        "a": f"color:{t['accent']}; text-decoration:underline;",
        "img": ("max-width:100%; height:auto; display:block; margin:16px auto; "
                "border-radius:4px;"),
        "footer": (f"font-size:13px; color:{t['muted']}; line-height:1.8; "
                   f"margin:32px 0 0 0; padding-top:14px; border-top:1px solid #ECECEC;"),
        "hr": "border:none; border-top:1px solid #E8E8E8; margin:26px 0;",
    }


def callout_style(kind):
    color, bg, _ = CALLOUT_META.get(kind, CALLOUT_META["note"])
    return (f"background-color:{bg}; border-left:3px solid {color}; "
            f"border-radius:4px; padding:14px 16px; margin:18px 0; "
            f"font-size:15px; line-height:1.85; color:#333333;")


# ============================================================
# 读取
# ============================================================

def split_front_matter(text):
    meta = {}
    if text.lstrip().startswith("---"):
        stripped = text.lstrip()
        end = stripped.find("\n---", 3)
        if end != -1:
            block = stripped[3:end]
            body = stripped[end + 4:].lstrip("\n")
            for line in block.strip().splitlines():
                if ":" in line and not line.strip().startswith("#"):
                    k, v = line.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"').strip("'")
            return meta, body
    return meta, text


def read_markdown(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    meta, body = split_front_matter(text)
    html = markdown.markdown(body, extensions=[
        "extra", "sane_lists", "tables", "fenced_code", "toc",
    ])
    return meta, html, body


def read_docx(path):
    from docx import Document
    from docx.table import Table

    doc = Document(path)
    parts = []
    for block in doc.element.body.iterchildren():
        tag = block.tag.split('}')[-1]
        if tag == 'p':
            # 找到对应 paragraph 对象
            from docx.text.paragraph import Paragraph
            para = Paragraph(block, doc)
            text = para.text.strip()
            if not text:
                continue
            style = para.style.name if para.style else ""
            if style.startswith("Heading"):
                level = style.replace("Heading", "").strip() or "1"
                tag_name = "h2" if level in ("1", "2") else "h3"
                parts.append(f"<{tag_name}>{html_lib.escape(text)}</{tag_name}>")
            elif style.startswith("List"):
                parts.append(f"<ul><li>{html_lib.escape(text)}</li></ul>")
            else:
                inner = ""
                for run in para.runs:
                    if not run.text:
                        continue
                    t = html_lib.escape(run.text)
                    if run.bold and run.italic:
                        inner += f"<strong><em>{t}</em></strong>"
                    elif run.bold:
                        inner += f"<strong>{t}</strong>"
                    elif run.italic:
                        inner += f"<em>{t}</em>"
                    else:
                        inner += t
                parts.append(f"<p>{inner or html_lib.escape(text)}</p>")
        elif tag == 'tbl':
            table = Table(block, doc)
            rows = []
            for r_i, row in enumerate(table.rows):
                cells = []
                for cell in row.cells:
                    txt = html_lib.escape(cell.text.strip())
                    cells.append(f"<th>{txt}</th>" if r_i == 0 else f"<td>{txt}</td>")
                rows.append("<tr>" + "".join(cells) + "</tr>")
            parts.append("<table>" + "".join(rows) + "</table>")
    return {}, "\n".join(parts), ""


# ============================================================
# 中文排版
# ============================================================

CJK = r"\u4e00-\u9fff"


def cjk_spacing(text):
    text = re.sub(fr"([{CJK}])([A-Za-z0-9])", r"\1 \2", text)
    text = re.sub(fr"([A-Za-z0-9])([{CJK}])", r"\1 \2", text)
    text = re.sub(r"(?<=\S)  +(?=\S)", " ", text)
    return text


def punct_normalize(text):
    pairs = {",": "，", ".": "。", "?": "？", "!": "！", ":": "：", ";": "；"}
    for half, full in pairs.items():
        h = re.escape(half)
        text = re.sub(fr"(?<=[{CJK}]){h}", full, text)
        text = re.sub(fr"{h}(?=[{CJK}])", full, text)
    return text


def typography_pass(container):
    for node in container.find_all(string=True):
        parent = node.parent
        if parent is None:
            continue
        if parent.name in ("code", "pre"):
            continue
        style = parent.get("style") or ""
        if "Menlo" in style or "Consolas" in style:
            continue
        raw = str(node)
        if not raw.strip():
            continue
        new = punct_normalize(cjk_spacing(raw))
        if new != raw:
            node.replace_with(NavigableString(new))


# ============================================================
# 转换核心
# ============================================================

def _merge_lines(lines):
    """把 markdown 里被硬折行的句子重新拼回段落，只在句末标点处断行。"""
    enders = "。！？；：…!?:;"
    out, cur = [], ""
    for ln in lines:
        ln = ln.strip()
        if not ln:
            if cur:
                out.append(cur)
                cur = ""
            continue
        if cur:
            cur += ("" if re.search(fr"[{CJK}]", ln[:1]) and re.search(fr"[{CJK}]", cur[-1:]) else " ")
            cur += ln
        else:
            cur = ln
        if cur.endswith(tuple(enders)):
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


def build_callouts(soup, st):
    """把 > [!NOTE] 之类的引用块变成带边框的高亮框（段落内保留换行）。"""
    for bq in soup.find_all("blockquote"):
        raw = bq.get_text()
        lines = raw.split("\n")
        kind = "quote"
        title = CALLOUT_LABEL["quote"]
        body_lines = lines
        first = next((l for l in lines if l.strip()), "")
        m = re.match(r"\s*\[!(\w+)\]\s*(.*)$", first.strip(), re.I)
        if m:
            kind = m.group(1).lower()
            if kind not in CALLOUT_META:
                kind = "note"
            title = m.group(2).strip() or CALLOUT_LABEL[kind]
            body_lines = [l for l in lines if l.strip() != first.strip()]
        body = _merge_lines(body_lines)

        p = soup.new_tag("p")
        p["style"] = callout_style(kind)
        color, _, icon = CALLOUT_META[kind]
        inner = (f'<span style="font-weight:bold; color:{color}; font-size:15px;">'
                 f"{icon} {html_lib.escape(title)}</span>")
        for line in body:
            inner += "<br>" + html_lib.escape(line)
        p.append(BeautifulSoup(inner, "html.parser"))
        bq.replace_with(p)


def handle_pre(soup, st):
    """代码块 → 带底色的 p；换行用 <br/>，缩进用 &nbsp; 保留。

    注意：不要走"先转义成字符串再塞 <br>"的老路——BeautifulSoup 在片段解析时
    会把 <br> 折叠掉（v1.1.1 修的就是这个：代码块所有行被拼成一行）。
    """
    for pre in soup.find_all("pre"):
        code = pre.find("code")
        raw = code.get_text() if code else pre.get_text()
        raw = raw.replace("\t", "    ").rstrip("\n")
        p = soup.new_tag("p")
        p["style"] = st["code_block"] + "font-family:Menlo,Consolas,monospace;"
        for idx, line in enumerate(raw.split("\n")):
            if idx:
                p.append(soup.new_tag("br"))
            # 每两个空格换一个 nbsp + 空格，保住缩进又不会被 HTML 折叠
            text = re.sub("  ", "\u00a0 ", line)
            p.append(NavigableString(text))
        pre.replace_with(p)


def handle_inline_code(soup, st):
    for code in soup.find_all("code"):
        span = soup.new_tag("span")
        span["style"] = st["code_inline"] + "font-family:Menlo,Consolas,monospace;"
        span.string = code.get_text()
        code.replace_with(span)


def flatten_list_paragraphs(soup):
    for li in soup.find_all("li"):
        for p in li.find_all("p"):
            p.unwrap()


def process_images(soup, st, base_dir, warnings):
    for img in soup.find_all("img"):
        src = (img.get("src") or "").strip()
        alt = (img.get("alt") or "").strip()
        if not src:
            img.decompose()
            continue
        if src.startswith(("http://", "https://")):
            warnings.append(f"外链图片会被公众号丢弃，请粘贴后手动上传素材库：{src}")
        elif src.startswith("data:"):
            pass
        else:
            local = (Path(base_dir) / src).resolve()
            if local.exists() and local.is_file():
                suffix = local.suffix.lower().lstrip(".")
                mime = "image/png" if suffix == "png" else f"image/{suffix or 'png'}"
                b64 = base64.b64encode(local.read_bytes()).decode()
                img["src"] = f"data:{mime};base64,{b64}"
                warnings.append("本地图片已用 base64 内嵌，粘贴到公众号后请改用素材库图片")
            else:
                warnings.append(f"图片路径不存在，已跳过：{src}")
                img.decompose()
                continue
        img["style"] = st["img"]
        if alt:
            img["alt"] = alt


def add_heading_numbers(soup, st):
    """h2 加 01 / 02 序号（用 accent 色的小序号）。"""
    idx = 0
    for h2 in soup.find_all("h2"):
        idx += 1
        text = h2.get_text().strip()
        h2.clear()
        num = soup.new_tag("span")
        num["style"] = f"color:#B9BEC4; font-size:15px; font-weight:normal; margin-right:6px;"
        num.string = f"{idx:02d}"
        h2.append(num)
        h2.append(NavigableString(text))


def build_toc(soup, st):
    heads = soup.find_all("h2")
    if len(heads) < 2:
        return None
    box = soup.new_tag("p")
    box["style"] = st["toc"]
    title = soup.new_tag("span")
    title["style"] = st["toc_title"]
    title.string = "本文目录"
    box.append(title)
    for i, h in enumerate(heads, 1):
        box.append(soup.new_tag("br"))
        item = soup.new_tag("span")
        item["style"] = st["toc_item"]
        item.string = f"{i:02d}　{h.get_text().strip()}"
        box.append(item)
    return box


def apply_element_styles(soup, st):
    mapping = {
        "h2": st["h2"], "h3": st["h3"], "p": st["p"], "li": st["li"],
        "ul": st["ul"], "ol": st["ol"], "table": st["table"],
        "th": st["th"], "td": st["td"], "a": st["a"],
    }
    for tag, style in mapping.items():
        for el in soup.find_all(tag):
            if el.get("style"):
                continue
            el["style"] = style

    for tag in soup.find_all("strong"):
        tag.name = "span"
        tag["style"] = st["strong"]
    for tag in soup.find_all(["em", "i"]):
        tag.name = "span"
        tag["style"] = st["em"]

    for hr in soup.find_all("hr"):
        hr.name = "p"
        hr.clear()
        hr["style"] = st["hr"]


def sanitize_structure(soup, st, base_dir, warnings):
    # 危险/不支持标签
    for name in ("script", "style", "iframe", "form", "input", "video", "audio"):
        for el in soup.find_all(name):
            el.decompose()
    # h1 → h2（公众号禁止 h1）
    for h1 in soup.find_all(["h1"]):
        h1.name = "h2"
    # div / section → p
    for div in soup.find_all(["div", "section", "article"]):
        div.name = "p"
    # thead/tbody 拆掉，tr 保留
    for el in soup.find_all(["thead", "tbody", "tfoot"]):
        el.unwrap()

    handle_pre(soup, st)
    handle_inline_code(soup, st)
    flatten_list_paragraphs(soup)


def clean_attributes(soup, allowed_styles):
    for tag in soup.find_all(True):
        for attr in list(tag.attrs):
            if attr in ("class", "id") or attr.startswith("data-") or attr.startswith("on"):
                del tag.attrs[attr]
        if tag.name in ("html", "head", "body", "[document]"):
            continue
        if tag.name not in ALLOWED_TAGS:
            tag.unwrap()
            continue
        # CSS 只保留白名单属性
        style = tag.get("style")
        if style:
            kept = []
            for decl in style.split(";"):
                if ":" not in decl:
                    continue
                prop = decl.split(":", 1)[0].strip().lower()
                if prop in allowed_styles:
                    kept.append(decl.strip())
            tag["style"] = "; ".join(kept) + ";"
    return soup


ALLOWED_TAGS = {
    "p", "h2", "h3", "ul", "ol", "li", "span", "img", "a",
    "table", "tr", "th", "td", "br",
}

ALLOWED_CSS = {
    "color", "background-color", "font-size", "font-weight", "font-family",
    "line-height", "text-align", "font-style", "margin", "padding",
    "margin-top", "margin-bottom", "margin-left", "margin-right",
    "padding-left", "padding-right", "padding-top", "padding-bottom",
    "border", "border-left", "border-top", "border-radius",
    "border-collapse", "text-decoration", "letter-spacing",
    "max-width", "height", "display", "overflow-x", "width", "vertical-align",
}


def convert_to_html(md_or_html, meta, base_dir=".", theme="sunrise",
                    use_toc=True, use_footer=True):
    st = styles_for(theme)
    warnings = []
    soup = BeautifulSoup(md_or_html, "lxml")
    container = soup.body if soup.body else soup

    # 标题来源：front matter 优先，其次 h1，最后第一个 h2
    h1 = container.find("h1")
    title_from_h1 = None
    if h1 is not None:
        title_from_h1 = h1.get_text().strip()
        h1.decompose()

    sanitize_structure(container, st, base_dir, warnings)
    build_callouts(container, st)
    apply_element_styles(container, st)
    process_images(container, st, base_dir, warnings)

    title_text = (meta.get("title") or title_from_h1 or "").strip()
    if not title_text:
        first = container.find("h2")
        if first is not None:
            title_text = first.get_text().strip()
            first.decompose()
    if not title_text:
        title_text = "未命名文章"

    toc = build_toc(container, st) if use_toc else None
    add_heading_numbers(container, st)

    # 头部：标题 / 作者信息 / 摘要
    header = []

    h = soup.new_tag("p")
    h["style"] = st["title"]
    h.string = title_text
    header.append(h)

    author = meta.get("author", "")
    date_text = meta.get("date", date.today().strftime("%Y-%m-%d"))
    meta_line = " · ".join(x for x in (author, date_text) if x)
    if meta_line:
        m = soup.new_tag("p")
        m["style"] = st["meta"]
        m.string = meta_line
        header.append(m)

    abstract = meta.get("abstract")
    if abstract:
        a = soup.new_tag("p")
        a["style"] = st["abstract"]
        a.append(BeautifulSoup(
            f'<span style="font-weight:bold; color:{THEMES[theme]["accent"]};">摘要　</span>'
            + html_lib.escape(abstract), "html.parser"))
        header.append(a)

    if toc is not None:
        header.append(toc)

    body_children = list(container.children)
    for el in reversed(header):
        container.insert(0, el)

    if use_footer:
        author2 = author or meta.get("author", "")
        year = date_text[:4] if re.match(r"\d{4}", date_text) else str(date.today().year)
        f = soup.new_tag("p")
        f["style"] = st["footer"]
        f.string = (f"© {year} {author2}　本文由 wechat-publisher-pro 技能生成，"
                    f"转载请注明作者与出处。")
        container.append(f)

    typography_pass(container)
    clean_attributes(container, ALLOWED_CSS)

    content = "\n".join(str(c) for c in container.children if str(c).strip())
    shell = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html_lib.escape(title_text)}</title>
</head>
<body style="max-width:640px; margin:0 auto; padding:24px 20px 60px; background-color:#FFFFFF; font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;">
{content}
</body>
</html>"""
    return shell, warnings, title_text


def to_zhihu_md(body_md, meta):
    text = body_md.strip()
    # callout 语法在知乎用引用块表达
    text = re.sub(r"^> \[!(\w+)\]\s*(.*)$", r"> **\2**", text, flags=re.M)
    title = meta.get("title", "")
    head = f"# {title}\n\n" if title else ""
    if meta.get("author"):
        head += f"> 作者：{meta['author']}\n\n"
    return head + text + "\n"


def to_plain_text(html_text):
    soup = BeautifulSoup(html_text, "html.parser")
    for br in soup.find_all("br"):
        br.replace_with("\n")
    for p in soup.find_all(["p", "h2", "h3", "li", "tr"]):
        p.insert_after("\n")
    txt = soup.get_text()
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip() + "\n"


# ============================================================
# 主流程
# ============================================================

def convert_one(src, out_dir, theme, formats, use_toc, use_footer, report=True):
    src = Path(src)
    if not src.exists():
        raise SystemExit(f"输入文件不存在: {src}")
    ext = src.suffix.lower()
    if ext == ".docx":
        meta, raw_html, body_md = read_docx(src)
    elif ext in (".md", ".markdown", ".txt"):
        meta, raw_html, body_md = read_markdown(src)
    elif ext in (".html", ".htm"):
        meta, body_md = {}, ""
        raw_html = src.read_text(encoding="utf-8")
    else:
        raise SystemExit(f"不支持的格式: {ext}（支持 .md / .docx / .html）")

    theme = meta.get("theme", theme)
    if theme not in THEMES:
        theme = "sunrise"

    html_out, warnings, title = convert_to_html(
        raw_html, meta, base_dir=src.parent, theme=theme,
        use_toc=use_toc, use_footer=use_footer)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    produced = {}

    if "html" in formats:
        p = out_dir / f"{stem}_wechat.html"
        p.write_text(html_out, encoding="utf-8")
        produced["html"] = p
    if "zhihu" in formats:
        p = out_dir / f"{stem}_zhihu.md"
        p.write_text(to_zhihu_md(body_md, meta), encoding="utf-8")
        produced["zhihu"] = p
    if "text" in formats:
        p = out_dir / f"{stem}_plain.txt"
        p.write_text(to_plain_text(html_out), encoding="utf-8")
        produced["text"] = p

    info = {"source": str(src), "title": title, "theme": theme,
            "warnings": warnings, "outputs": {k: str(v) for k, v in produced.items()}}

    if report:
        print(f"✅ 已生成：{title}")
        for k, v in produced.items():
            print(f"   [{k}] {v}")
        for w in warnings:
            print(f"   ⚠️  {w}")

    return info, html_out


def validate_or_report(html_out, out_dir, strict=False):
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from validate_output import check_html
    except ImportError:
        return None
    result = check_html(html_out)
    if "html" in result.get("stats", {}) or True:
        (Path(out_dir) / "check_report.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"🔎 自检：{'通过' if result['ok'] else '未通过'}（{len(result['errors'])} 处错误）")
    for e in result["errors"]:
        print(f"   ❌ {e}")
    if strict and not result["ok"]:
        raise SystemExit(1)
    return result


def main():
    ap = argparse.ArgumentParser(description="Markdown/Word → 公众号 HTML 生成流水线")
    ap.add_argument("input", help="源文件或目录（配合 --batch）")
    ap.add_argument("-o", "--output", help="输出 HTML 路径（单文件模式）")
    ap.add_argument("--outdir", default=None, help="输出目录（默认与源文件同目录）")
    ap.add_argument("--theme", default="sunrise", choices=sorted(THEMES.keys()))
    ap.add_argument("--formats", default="html", help="html,zhihu,text 逗号分隔")
    ap.add_argument("--no-toc", action="store_true", help="不生成目录")
    ap.add_argument("--no-footer", action="store_true", help="不加页脚版权")
    ap.add_argument("--batch", action="store_true", help="批量转换目录内所有 md/docx")
    ap.add_argument("--strict", action="store_true", help="自检不通过则退出码 1")
    args = ap.parse_args()

    formats = [f.strip() for f in args.formats.split(",") if f.strip()]

    if args.batch:
        src_dir = Path(args.input)
        out_dir = Path(args.outdir or (src_dir / "output"))
        files = sorted([p for p in src_dir.iterdir()
                        if p.suffix.lower() in (".md", ".docx")])
        if not files:
            raise SystemExit("目录里没有 .md / .docx 文件")
        for f in files:
            info, html_out = convert_one(f, out_dir, args.theme, formats,
                                         not args.no_toc, not args.no_footer)
        print(f"\n共转换 {len(files)} 个文件 → {out_dir}")
        return

    out_dir = Path(args.outdir or Path(args.input).parent)
    info, html_out = convert_one(args.input, out_dir, args.theme, formats,
                                 not args.no_toc, not args.no_footer)

    if args.output:
        Path(args.output).write_text(html_out, encoding="utf-8")
        print(f"   已另存为 {args.output}")

    validate_or_report(html_out, out_dir, strict=args.strict)


if __name__ == "__main__":
    main()
