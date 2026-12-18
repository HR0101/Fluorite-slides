#!/usr/bin/env python3
"""
Fluorite Slides — Python スクリプト群の単体＆視覚検証テスト（標準ライブラリ unittest）

実行方法:
  python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_script(module_name: str, rel_path: str):
    script_path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


VD = load_script("_test_validate_deck", "scripts/validate-deck.py")
EP = load_script("_test_export_pptx", "scripts/export-pptx.py")
VC = load_script("_test_visual_check", "scripts/visual-check.py")


class TestValidateDeck(unittest.TestCase):
    def test_ai_look_check_warns_on_ai_backgrounds_effects_and_labels(self) -> None:
        """13 項目目: AI っぽい背景グラデ・多色/紫グラデ・グラデ文字・ネオン発光・過剰ブラー・内部ラベル・小文字を警告する。"""
        bad_css = (
            ".slide { background: linear-gradient(135deg, #0f172a, #1e1b4b); }"
            ".bar { background: linear-gradient(90deg, #38bdf8, #10b981); }"
            ".hero { background: linear-gradient(90deg, rgba(168, 85, 247, 0.5), #000); }"
            ".t { background-clip: text; }"
            ".card { box-shadow: 0 0 28px rgba(56, 189, 248, 0.6); backdrop-filter: blur(20px); }"
            ".s { font-size: 13px; }"
        )
        bad_html = (
            "<p>cobalt-blueprint / architect / arch-grid</p>"
            "<p>25 / LINE TREND TRACE</p>"
            "<p>FLUORITE ICE // 1920x1080</p>"
        )
        result = VD.check_ai_look(bad_html, bad_css)
        self.assertEqual(result.check_id, 13)
        self.assertEqual(result.status, "WARN")
        for keyword in (
            "スライド／ステージ背景にグラデーション",
            "グラデーション文字",
            "紫〜マゼンタ系",
            "2 色以上の色相遷移",
            "色付きネオン発光",
            "過剰なグラスモーフィズム",
            "テーマ名",
            "未満の文字",
        ):
            self.assertTrue(any(keyword in part for part in result.detail.split("；")), keyword)

    def test_ai_look_check_allows_solid_dark_themes_and_ignores_comments(self) -> None:
        """単色の深色テーマ（濃紺・深臙脂等）・スポット光・通常技術語・コメント内記述は誤検知しない。"""
        good_css = (
            '[data-theme="cobalt-blueprint"] { --slide-bg: #060b14; --surface: #0b1424; --spot-rgb: 150, 200, 255; }'
            '[data-theme="burgundy-salon"] { --slide-bg: #0d0608; --surface: #170c10; --beam-accent: #e8c488; }'
            ".slide { background: var(--slide-bg); }"
            ".spot-beam { background: radial-gradient(circle, rgba(150, 200, 255, 0.24), transparent 70%); }"
            ".card { box-shadow: 0 0 0 3px var(--beam-accent), 0 24px 48px rgba(0, 0, 0, 0.72); font-size: 24px; }"
            ".deck-controls { backdrop-filter: blur(18px); font-size: 12px; }"
            "/* background-clip: text や linear-gradient(#7c3aed, #000) は禁止 */"
        )
        good_html = (
            "<!-- <span class='kicker'>25 / LINE TREND TRACE</span> -->"
            "<p>第 4 四半期の成果</p><span>ci-cd / review</span>"
        )
        self.assertEqual(VD.check_ai_look(good_html, good_css).status, "PASS")

    def test_ai_look_check_respects_canvas_override_and_inline_styles(self) -> None:
        """同一セレクタの上書きは有効値で判定し，個別スライドのグラデ背景やインライン style は見逃さない。"""
        overridden_css = (
            ".slide { background: linear-gradient(135deg, #0a1020, #101030); }"
            ".slide { background: var(--slide-bg); }"
        )
        self.assertEqual(VD.check_ai_look("", overridden_css).status, "PASS")

        per_slide_grad = (
            ".slide.arch-hero { background: radial-gradient(circle at 20% 20%, rgba(56, 189, 248, 0.3), transparent), "
            "radial-gradient(circle at 80% 80%, rgba(168, 85, 247, 0.3), transparent); }"
            ".slide.arch-closing { background: #08090a; }"
        )
        self.assertEqual(VD.check_ai_look("", per_slide_grad).status, "WARN")

        inline_bad = '<section class="slide" style="background: linear-gradient(90deg, #111, #223)"><p style="font-size: 11px">x</p></section>'
        res_inline = VD.check_ai_look(inline_bad, "")
        self.assertEqual(res_inline.status, "WARN")
        self.assertIn("スライド／ステージ背景にグラデーション", res_inline.detail)
        self.assertIn("未満の文字", res_inline.detail)

    def test_archetype_catalog_completeness(self) -> None:
        self.assertEqual(len(VD.ARCH_FAMILY), 38)
        self.assertTrue(set(VD.ARCH_FAMILY.values()).issubset({"words", "structure", "things"}))
        for expected in (
            "arch-cover-editorial",
            "arch-unit-surge",
            "arch-tile-tally",
            "arch-scale-crowd",
            "arch-dual-units",
            "arch-equation-bar",
            "arch-stack-pierce",
        ):
            self.assertIn(expected, VD.ARCH_FAMILY)

    def test_spot_step_expression_parsing(self) -> None:
        ok, nums = VD.parse_spot_step_expression("1, 3-5, 7+")
        self.assertTrue(ok)
        self.assertEqual(sorted(nums), [1, 3, 4, 5, 7])

        ok_rev, nums_rev = VD.parse_spot_step_expression("5-3")
        self.assertTrue(ok_rev)
        self.assertEqual(sorted(nums_rev), [3, 4, 5])

        ok_bad, _ = VD.parse_spot_step_expression("abc")
        self.assertFalse(ok_bad)

    def test_negated_css_function_detection(self) -> None:
        for bad in ("margin: -var(--x);", "top: -clamp(1px, 2vw, 3px);", "left: -min(10px, 20px);"):
            self.assertIsNotNone(VD.CSS_NEGATED_FUNC_RE.search(bad), bad)
        for good in ("margin: calc(-1 * var(--x));", "margin: calc(-1 * clamp(1px, 2vw, 3px));"):
            self.assertIsNone(VD.CSS_NEGATED_FUNC_RE.search(good), good)

    def test_no_personal_paths_in_docs_and_scripts(self) -> None:
        import re
        personal_path_re = re.compile(r"/Users/[A-Za-z0-9_-]+/|/home/[A-Za-z0-9_-]+/")
        targets = [
            ROOT / "README.md",
            ROOT / "SKILL.md",
            ROOT / "CONTRIBUTING.md",
            ROOT / "LICENSE",
            *sorted((ROOT / "references").glob("*.md")),
            *sorted((ROOT / "scripts").glob("*.py")),
        ]
        for path in targets:
            txt = path.read_text(encoding="utf-8")
            self.assertIsNone(personal_path_re.search(txt), f"Personal path leaked in {path}")


class TestExportPptxHelpers(unittest.TestCase):
    def test_parse_slide_selection(self) -> None:
        self.assertEqual(EP.parse_slide_selection(None, 5), [0, 1, 2, 3, 4])
        self.assertEqual(EP.parse_slide_selection("1, 3-5", 6), [0, 2, 3, 4])
        self.assertEqual(EP.parse_slide_selection("4-2", 6), [1, 2, 3])
        with self.assertRaises(ValueError):
            EP.parse_slide_selection("invalid", 5)

    def test_color_and_coordinate_conversion(self) -> None:
        self.assertEqual(EP.parse_css_rgba("rgba(255, 210, 63, 0.5)"), (255, 210, 63, 0.5))
        # 50% white over pure black -> (128, 128, 128)
        self.assertEqual(EP.composite_rgb((255, 255, 255, 1.0), (0, 0, 0), extra_opacity=0.5), (128, 128, 128))
        self.assertEqual(EP.px_to_pt(1920.0), 960.0)
        self.assertEqual(EP.px_to_pt(48.0), 24.0)

    def test_build_capture_plan_step_expansion(self) -> None:
        slides_meta = [
            {"index": 0, "title": "Cover", "spotMode": "auto", "maxStep": 0, "hasOverview": False, "notes": ""},
            {"index": 1, "title": "Steps", "spotMode": "manual", "maxStep": 3, "hasOverview": True, "notes": "memo"},
        ]
        final_plan = EP.build_capture_plan(slides_meta, [0, 1], expand_steps=False)
        self.assertEqual(len(final_plan), 2)

        step_plan = EP.build_capture_plan(slides_meta, [0, 1], expand_steps=True)
        # Slide 0 (auto -> 1 frame) + Slide 1 (3 steps + 1 overview = 4 frames) = 5 frames total
        self.assertEqual(len(step_plan), 5)
        self.assertEqual([p["step"] for p in step_plan[1:]], [1, 2, 3, None])


class TestVisualCheckNegativeDetection(unittest.TestCase):
    def test_detects_overflow_ring_collision_overlap_and_numeric_wrap(self) -> None:
        try:
            chrome_bin = EP.find_chrome_binary()
        except FileNotFoundError:
            self.skipTest("Chrome / Chromium が未導入の環境のため視覚異常系テストをスキップ")

        bad_html = """<!DOCTYPE html>
<html lang="ja"><head><meta charset="UTF-8"><style>
body{margin:0;background:#08090a;color:#fff;font-family:sans-serif}
.deck-viewport{position:fixed;inset:0}.deck-stage{position:absolute;width:1920px;height:1080px}
.slide{position:absolute;inset:0;width:1920px;height:1080px}
.clip-box{position:absolute;left:120px;top:120px;width:180px;height:50px;overflow:hidden;border:1px solid #fff;font-size:28px;white-space:nowrap}
.ring-wrap{position:absolute;left:500px;top:120px;width:200px;height:200px}
.ring-val{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:74px;font-weight:700;white-space:nowrap}
.ov-a{position:absolute;left:900px;top:200px;font-size:40px}
.ov-b{position:absolute;left:920px;top:208px;font-size:40px}
.wrap-num{position:absolute;left:120px;top:420px;width:70px;font-size:42px}
</style></head><body>
<div class="deck-viewport"><main class="deck-stage" id="deckStage">
<section class="slide active visible">
  <div class="clip-box">はみ出してしまう長すぎるラベルテキスト</div>
  <div class="ring-wrap">
    <svg viewBox="0 0 200 200" width="200" height="200"><circle cx="100" cy="100" r="80" fill="none" stroke="#fff" stroke-width="14"/></svg>
    <div class="ring-val">99.94%</div>
  </div>
  <div class="ov-a">重なる見出しテキスト</div>
  <div class="ov-b">ぶつかる別テキスト</div>
  <div class="wrap-num">月 4.8 万件</div>
</section>
</main></div></body></html>"""

        with tempfile.TemporaryDirectory(prefix="fluorite-vc-test-") as tmp:
            html_path = Path(tmp) / "bad.html"
            html_path.write_text(bad_html, encoding="utf-8")
            report = VC.check_deck_visual(html_path, chrome_path=chrome_bin)

        self.assertFalse(report["passed"])
        codes = {iss["code"] for iss in report["details"][0]["issues"]}
        for expected_code in ("OVERFLOW_X", "BOX_ESCAPE", "RING_COLLISION", "TEXT_OVERLAP", "NUMERIC_WRAP"):
            self.assertIn(expected_code, codes, f"Missing expected visual check code: {expected_code}")


if __name__ == "__main__":
    unittest.main()
