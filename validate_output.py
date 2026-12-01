#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_output.py — 公众号 HTML 自检工具

检查项（对应 references/wechat_restrictions.md）：
  1. 是否残留 h1 / div / script / style / iframe 等被禁标签
  2. 是否残留 class / id 属性
  3. 块级元素是否都带 style（公众号不允许外部 CSS）
  4. 图片是否带 max-width:100%（防止手机端溢出）
  5. 是否存在外链图片（会被公众号丢弃）

用法：
    python scripts/validate_output.py output.html
    python scripts/validate_output.py output.html --strict   # 有错退出码 1
"""

import json
import sys
from pathlib import Path
from collections import Counter

from bs4 import BeautifulSoup

FORBIDDEN = {"script", "style", "iframe", "form", "input", "h1",
             "div", "section", "video", "audio", "thebody"}
REQUIRE_STYLE = {"p", "h2", "h3", "ul", "ol", "li", "table", "th", "td", "a"}
CSS_WHITELIST = {
    "color", "background-color", "font-size", "font-weight", "font-family",
    "line-height", "text-align", "font-style", "margin", "padding",
    "margin-top", "margin-bottom", "margin-left", "margin-right",
    "padding-left", "padding-right", "padding-top", "padding-bottom",
    "border", "border-left", "border-top", "border-radius",
    "border-collapse", "text-decoration", "letter-spacing",
    "max-width", "height", "display", "overflow-x", "width", "vertical-align",
}


def check_html(html_text):
    soup = BeautifulSoup(html_text, "html.parser")
    errors, warnings = [], []

    body = soup.find("body")
    if body is None:
        errors.append("缺少 body（输出结构异常）")
        body = soup

    # 1. 禁用标签
    for tag in body.find_all(True):
        name = tag.name.lower()
        if name in FORBIDDEN:
            snippet = tag.get_text()[:30].replace("\n", " ")
            errors.append(f"禁用标签 <{name}>：{snippet}")

    # 2. class / id
    for tag in body.find_all(True):
        if "class" in tag.attrs:
            errors.append(f"残留 class：<{tag.name} class=\"{tag.get('class')}\">")
        if "id" in tag.attrs:
            errors.append(f"残留 id：<{tag.name} id=\"{tag.get('id')}\">")

    # 3. 块级元素必须有 style
    for tag in body.find_all(True):
        if tag.name in REQUIRE_STYLE and not tag.get("style"):
            snippet = tag.get_text()[:30].replace("\n", " ")
            errors.append(f"<{tag.name}> 缺少 inline style：{snippet}")

    # 4. style 里是否有白名单外的属性
    for tag in body.find_all(True):
        style = tag.get("style") or ""
        for decl in style.split(";"):
            if ":" not in decl:
                continue
            prop = decl.split(":", 1)[0].strip().lower()
            if prop and prop not in CSS_WHITELIST:
                warnings.append(f"<{tag.name}> 使用了非白名单属性：{prop}")

    # 5. 图片
    imgs = body.find_all("img")
    for img in imgs:
        style = (img.get("style") or "").replace(" ", "")
        if "max-width:100%" not in style:
            errors.append("图片缺少 max-width:100%")
        src = img.get("src") or ""
        if src.startswith(("http://", "https://")):
            warnings.append(f"外链图片（粘贴后需手动上传素材库）：{src[:60]}")

    # 统计
    tag_counts = Counter(t.name for t in body.find_all(True))
    stats = {
        "elements": len(body.find_all(True)),
        "paragraphs": tag_counts.get("p", 0),
        "headings": tag_counts.get("h2", 0) + tag_counts.get("h3", 0),
        "tables": tag_counts.get("table", 0),
        "images": len(imgs),
        "lists": tag_counts.get("ul", 0) + tag_counts.get("ol", 0),
        "chars": len(body.get_text(strip=True)),
    }

    return {"ok": not errors, "errors": errors, "warnings": warnings, "stats": stats}


def main():
    if len(sys.argv) < 2:
        print("用法: python validate_output.py <output.html> [--strict]")
        sys.exit(2)
    path = Path(sys.argv[1])
    strict = "--strict" in sys.argv
    if not path.exists():
        print(f"文件不存在: {path}")
        sys.exit(2)

    result = check_html(path.read_text(encoding="utf-8"))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] or not strict else 1)


if __name__ == "__main__":
    main()
