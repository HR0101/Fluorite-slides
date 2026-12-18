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
    def test_ai_look_check_warns_on_tint_gradient_text_and_labels(self) -> None:
        """13 項目目: 色味のある背景・グラデーション文字・内部ラベル・小さい文字を警告し，無彩色の黒は通す。"""
        bad_css = (
            '[data-theme="cobalt"] { --slide-bg: #060b14; --spot-rgb: 150, 200, 255; }'
            ".t { background-clip: text; } .s { font-size: 13px; }"
        )
        bad_html = "<p>cobalt-blueprint / architect / arch-grid</p><p>25 / LINE TREND TRACE</p>"
        result = VD.check_ai_look(bad_html, bad_css)
        self.assertEqual(result.check_id, 13)
        self.assertEqual(result.status, "WARN")
        for keyword in ("色味", "グラデーション文字", "テーマ名", "未満の文字"):
            self.assertTrue(any(keyword in part for part in result.detail.split("；")), keyword)

        good_css = '[data-theme="ice"] { --slide-bg: #08090a; --surface: #101112; --spot-rgb: 240, 242, 245; } .t { font-size: 24px; }'
        self.assertEqual(VD.check_ai_look("<p>第 4 四半期の成果</p>", good_css).status, "PASS")

    def test_ai_look_check_uses_last_default_background(self) -> None:
        """:root の旧値を後続の .slide が無彩色に上書きしているデッキは，有効値で判定して通す。"""
        css = ":root { --slide-bg: #070d1f; } .slide { --slide-bg: #08090a; }"
        self.assertEqual(VD.check_ai_look("", css).status, "PASS")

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
