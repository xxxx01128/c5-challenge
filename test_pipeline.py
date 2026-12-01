#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_pipeline.py — 端到端单元测试（只用标准库 unittest，clone 后无需装 pytest）

运行：
    python -m unittest discover -s tests -v
    python -m unittest tests.test_pipeline -v

覆盖：
    1. 基础 Markdown 转换 + 自检通过
    2. 禁用标签 / class 不残留
    3. 主题色确实生效
    4. callout 数量与标记被吃掉
    5. docx 链路
    6. 多格式输出
    7. 批量模式
    8. 自检工具本身：好产物通过、坏产物报错
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
CASES = ROOT / "tests" / "cases"
sys.path.insert(0, str(SCRIPTS))

from validate_output import check_html  # noqa: E402


def run_cli(args, cwd=ROOT):
    """以仓库根目录为工作目录跑命令行，返回 CompletedProcess。"""
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "wechat_publish.py"), *args],
        cwd=str(cwd), capture_output=True, text=True, encoding="utf-8",
    )


class ConvertBasicTests(unittest.TestCase):
    def test_basic_markdown_converts_and_passes_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_cli([str(CASES / "case_basic.md"), "--outdir", tmp,
                            "--theme", "minimal", "--strict"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

            html_file = Path(tmp) / "case_basic_wechat.html"
            self.assertTrue(html_file.exists(), "未生成 HTML 产物")
            self.assertTrue((Path(tmp) / "check_report.json").exists(),
                            "未生成 check_report.json")

            html = html_file.read_text(encoding="utf-8")
            result = check_html(html)
            self.assertTrue(result["ok"], f"自检未通过：{result['errors']}")

    def test_no_forbidden_markup(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_cli([str(CASES / "case_basic.md"), "--outdir", tmp])
            html = (Path(tmp) / "case_basic_wechat.html").read_text(encoding="utf-8")
            for bad in ("<h1", "<div", "class=", "<script", "<style"):
                self.assertNotIn(bad, html, f"残留了不该出现的标记：{bad}")

    def test_missing_input_returns_nonzero(self):
        proc = run_cli([str(ROOT / "not_exists.md")])
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("不存在", proc.stdout + proc.stderr)


class ThemeAndCalloutTests(unittest.TestCase):
    def test_theme_color_applied(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_cli([str(CASES / "case_callout.md"), "--outdir", tmp, "--theme", "ink"])
            html = (Path(tmp) / "case_callout_wechat.html").read_text(encoding="utf-8")
            # ink 主题的 h2 色值
            self.assertIn("#1B6E52", html, "ink 主题色未生效")

    def test_callouts_rendered_and_markers_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_cli([str(CASES / "case_callout.md"), "--outdir", tmp, "--theme", "ink"])
            html = (Path(tmp) / "case_callout_wechat.html").read_text(encoding="utf-8")
            self.assertEqual(html.count("border-radius:4px; padding:14px 16px"), 4,
                             "callout 数量不是 4")
            self.assertNotIn("[!NOTE]", html)
            self.assertNotIn("[!TIP]", html)
            # 四种 callout 的框内标题（自定义标题应保留）
            for label in ("一句话结论", "换风格只要改一个词", "外链图片会裂", "摘录"):
                self.assertIn(label, html)

    def test_no_footer_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_cli([str(CASES / "case_basic.md"), "--outdir", tmp, "--no-footer"])
            html = (Path(tmp) / "case_basic_wechat.html").read_text(encoding="utf-8")
            self.assertNotIn("本文由 wechat-publisher-pro 技能生成", html)


class DocxAndFormatTests(unittest.TestCase):
    def test_docx_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_cli([str(CASES / "case_docx.docx"), "--outdir", tmp,
                            "--theme", "sunrise", "--strict"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            html = (Path(tmp) / "case_docx_wechat.html").read_text(encoding="utf-8")
            self.assertIn("<table", html, "docx 中的表格未输出")
            self.assertIn("第一章节", html)

    def test_all_formats_produced(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_cli([str(CASES / "case_basic.md"), "--outdir", tmp,
                            "--formats", "html,zhihu,text"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            for name in ("case_basic_wechat.html", "case_basic_zhihu.md",
                         "case_basic_plain.txt"):
                self.assertTrue((Path(tmp) / name).exists(), f"缺少产物 {name}")


class BatchTests(unittest.TestCase):
    def test_batch_converts_every_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            src_dir = Path(tmp) / "drafts"
            src_dir.mkdir()
            for i in (1, 2):
                (src_dir / f"a{i}.md").write_text(
                    f"---\ntitle: 批量用例 {i}\n---\n\n## 第一节\n\n正文 {i}\n",
                    encoding="utf-8")
            proc = run_cli([str(src_dir), "--batch", "--outdir", str(Path(tmp) / "out")])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            produced = list((Path(tmp) / "out").glob("*_wechat.html"))
            self.assertEqual(len(produced), 2, "批量模式没有为每个源文件生成 HTML")


class CodeBlockTests(unittest.TestCase):
    def test_code_block_keeps_line_breaks_and_indent(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "code.md"
            src.write_text("---\ntitle: 代码块\n---\n\n## 示例\n\n"
                           "```python\ndef add(a, b):\n    return a + b\n```\n",
                           encoding="utf-8")
            proc = run_cli([str(src), "--outdir", tmp, "--strict"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            html = (Path(tmp) / "code_wechat.html").read_text(encoding="utf-8")
            self.assertIn("<br/>", html, "代码块换行丢失（所有行被拼成一行）")
            self.assertIn("def add(a, b):", html)
            self.assertIn("\u00a0", html, "缩进没有保留")


class ValidatorTests(unittest.TestCase):
    def test_validator_flags_bad_html(self):
        bad = ("<html><body><h1>标题</h1><div class=\"x\">一段</div>"
               "<p>没有样式的段落</p>"
               "<img src=\"https://example.com/a.png\"></body></html>")
        result = check_html(bad)
        self.assertFalse(result["ok"])
        joined = " ".join(result["errors"])
        for keyword in ("h1", "div", "class", "缺少 inline style", "max-width"):
            self.assertIn(keyword, joined, f"自检漏掉了问题：{keyword}")

    def test_validator_accepts_good_html(self):
        good = ('<html><body><p style="font-size:15px; color:#333;">正常段落</p>'
                '<img src="data:image/png;base64,AAA" style="max-width:100%;">'
                '</body></html>')
        result = check_html(good)
        self.assertTrue(result["ok"], result["errors"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
