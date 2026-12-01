#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
run_eval.py — 技能回归测试

跑 tests/cases 下的每个用例，检查：
  1. 转换是否成功
  2. 公众号自检是否 0 错误
  3. 用例声明的结构断言是否命中

结果写到 tests/eval_report.md，有不通过则退出码 1。
"""

import json
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
CASES = SKILL / "tests" / "cases"
REPORT = SKILL / "tests" / "eval_report.md"
sys.path.insert(0, str(HERE))
from validate_output import check_html  # noqa: E402


EXPECT = {
    "case_basic.md": {
        "theme": "minimal",
        "must_contain": ["基础用例：三段式短文章", "本文目录", "pnpm install", "def hello"],
        "must_not_contain": ["<h1", "class=", "<div"],
        "callouts": 0,
    },
    "case_callout.md": {
        "theme": "ink",
        "must_contain": ["一句话结论", "换风格只要改一个词", "外链图片会裂", "摘录"],
        "must_not_contain": ["[!NOTE]", "[!TIP]"],
        "callouts": 4,
    },
    "case_docx.docx": {
        "theme": "sunrise",
        "must_contain": ["Word 用例", "第一章节", "<table"],
        "must_not_contain": ["<h1"],
        "callouts": 0,
    },
}


def build_docx(path):
    from docx import Document
    doc = Document()
    doc.add_heading("Word 用例：从 docx 到公众号", level=1)
    doc.add_paragraph("这是一个由 python-docx 生成的测试文档，用来验证 docx 读取链路。")
    doc.add_heading("第一章节", level=2)
    doc.add_paragraph("正文里有加粗片段：这个很重要。")
    doc.add_paragraph("列表项，用普通段落模拟。")
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "字段"
    table.cell(0, 1).text = "说明"
    table.cell(1, 0).text = "输入"
    table.cell(1, 1).text = "markdown 或 docx"
    doc.save(str(path))


def run_case(name, spec, tmpdir):
    src = CASES / name
    if name.endswith(".docx") and not src.exists():
        build_docx(src)

    out_dir = Path(tmpdir) / name.replace(".", "_")
    cmd = [sys.executable, str(HERE / "wechat_publish.py"),
           str(src), "--outdir", str(out_dir), "--theme", spec["theme"]]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")

    html_file = out_dir / f"{src.stem}_wechat.html"
    result = {"case": name, "returncode": proc.returncode, "checks": []}

    if not html_file.exists():
        result["checks"].append(("转换产出 HTML", False, proc.stdout + proc.stderr))
        return result
    result["checks"].append(("转换产出 HTML", True, str(html_file)))

    html = html_file.read_text(encoding="utf-8")
    check = check_html(html)
    result["checks"].append((f"自检 0 错误", check["ok"], f"{len(check['errors'])} 处错误"))
    result["html"] = html
    result["stats"] = check["stats"]
    result["errors"] = check["errors"]

    for kw in spec["must_contain"]:
        result["checks"].append((f"包含「{kw}」", kw in html, ""))
    for kw in spec["must_not_contain"]:
        result["checks"].append((f"不含「{kw}」", kw not in html, ""))

    n_callout = html.count("border-radius:4px; padding:14px 16px")
    expect_n = spec["callouts"]
    result["checks"].append((f"callout 数量 = {expect_n}", n_callout == expect_n,
                             f"实际 {n_callout}"))
    return result


def main():
    tmpdir = tempfile.mkdtemp(prefix="wxeval_")
    results = []
    for name, spec in EXPECT.items():
        results.append(run_case(name, spec, tmpdir))

    total = sum(len(r["checks"]) for r in results)
    passed = sum(1 for r in results for c in r["checks"] if c[1])

    lines = [f"# 技能评测报告（run_eval.py）", "",
             f"- 运行时间：{datetime.now():%Y-%m-%d %H:%M:%S}",
             f"- 用例数：{len(results)}　检查项：{passed}/{total} 通过",
             f"- 结论：{'全部通过 ✅' if passed == total else '存在未通过项 ❌'}", "",
             "| 用例 | 检查项 | 结果 | 详情 |", "| --- | --- | --- | --- |"]
    for r in results:
        for check_name, ok, detail in r["checks"]:
            detail = (detail or "").replace("|", "／")[:80]
            lines.append(f"| {r['case']} | {check_name} | {'✅' if ok else '❌'} | {detail} |")

    lines += ["", "## 生成物统计", "", "| 用例 | 段落 | 标题 | 表格 | 图片 | 字符数 |",
              "| --- | --- | --- | --- | --- | --- |"]
    for r in results:
        s = r.get("stats") or {}
        lines.append(f"| {r['case']} | {s.get('paragraphs',0)} | {s.get('headings',0)} | "
                     f"{s.get('tables',0)} | {s.get('images',0)} | {s.get('chars',0)} |")

    report = REPORT
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines[:8]))
    print(f"\n报告已写入 {report}")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
