#!/usr/bin/env python3
"""Validate fluorite-slides HTML decks against invariants and spotlight contracts.

Uses Python 3 standard library only (zero external dependencies).

Usage:
    python3 scripts/validate-deck.py <path-to-deck.html> [<path-to-deck2.html> ...]
    python3 scripts/validate-deck.py --sync-check templates/deck-template.html examples/*.html
    python3 scripts/validate-deck.py --sync-fix   templates/deck-template.html examples/*.html

--sync-check / --sync-fix は，テンプレートとデモに埋め込んだ「正本の完全コピー」
（references/viewport-base.css と templates/spotlight-controller.js）が正本と一致するかを確認／書き戻す。
正本を直したら，必ず --sync-fix でコピーを更新すること。

Exit codes:
    0: All files passed (PASS or WARN only)
    1: One or more files failed (FAIL) or could not be read
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import colorsys
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from typing import Dict, List, Optional, Set, Tuple


# 必須: 編集トグル（ホットゾーンは #editHotzone でも .edit-hotzone でもよい）
REQUIRED_CONTROLLER_IDS: Tuple[str, ...] = ("editToggle",)
# 任意: 手動ステップ送り型で使う操作バー。時間差演出型（1キー1枚）のデッキには無くてよい
OPTIONAL_CONTROLLER_IDS: Tuple[str, ...] = (
    "slideCounter",
    "stepCounter",
    "progressFill",
)

GENERIC_PURPLE_HEXES: Tuple[str, ...] = (
    "#7c3aed",
    "#a855f7",
    "#8b5cf6",
    "#9333ea",
    "#6366f1",
    "#6d28d9",
    "#7e22ce",
    "#c084fc",
    "#667eea",
    "#764ba2",
)

SPOT_TOKEN_RE = re.compile(r"^(\d+)(?:(\+)|-(\d+))?$")
CSS_NEGATED_FUNC_RE = re.compile(
    r"(?<![a-zA-Z0-9_-])-(clamp|min|max|var)\s*\(",
    re.IGNORECASE,
)
SLIDE_SELECTOR_RE = re.compile(r"(?:^|[\s,>+~])\.slide(?![a-zA-Z0-9_-])")
DISPLAY_NONE_RE = re.compile(r"(?:^|;)\s*display\s*:\s*none\b", re.IGNORECASE)
MEDIA_PRINT_RE = re.compile(r"@media\b[^{]*\bprint\b", re.IGNORECASE)
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion\b", re.IGNORECASE)
EMBEDDED_FONT_RE = re.compile(r"@font-face\s*\{[^}]*url\(\s*['\"]?data:", re.IGNORECASE)
# スライド自身に付く .is-active（.slide.is-active / .arch-xxx.is-active）だけを対象にする。部品の .is-active は対象外
IS_ACTIVE_SELECTOR_RE = re.compile(r"\.(?:slide|arch-[a-zA-Z0-9_-]+)\.is-active(?![a-zA-Z0-9_-])")
HOTZONE_TIMER_RE = re.compile(r"setTimeout\s*\([^;]*?\b400\b|hotzoneHideDelayMs\s*:\s*400", re.IGNORECASE | re.DOTALL)
GRADIENT_BLOCK_RE = re.compile(
    r"(?:linear|radial|conic)-gradient\s*\([^;{}]*\)",
    re.IGNORECASE,
)


@dataclass
class CheckResult:
    check_id: int
    name: str
    status: str  # "PASS" | "WARN" | "FAIL"
    detail: str


@dataclass
class SlideInfo:
    index: int
    arch: Optional[str] = None  # section の class にある arch-xxx（アーキタイプ名）。無ければ None
    spot_steps: List[Tuple[str, Optional[str]]] = field(default_factory=list)
    # Each entry: (tag_summary, data_spot_step value or None if .spot-item lacked attribute)


class DeckHTMLParser(HTMLParser):
    """Lightweight stdlib HTML parser extracting structure, CSS, scripts, and spotlight data."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: Set[str] = set()
        self.classes: Set[str] = set()
        self.style_blocks: List[str] = []
        self.inline_styles: List[str] = []
        self.external_scripts: List[str] = []
        self.external_stylesheets: List[str] = []
        self.local_media: List[str] = []
        self.script_blocks: List[str] = []
        self.slides: List[SlideInfo] = []
        self.orphan_spot_items: List[Tuple[str, Optional[str]]] = []

        self._in_style = False
        self._in_script = False
        self._current_script_chunks: List[str] = []
        self._current_style_chunks: List[str] = []
        self._slide_depth = 0
        self._current_slide: Optional[SlideInfo] = None

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag_lower = tag.lower()
        attr_map: Dict[str, Optional[str]] = {k.lower(): v for k, v in attrs}

        elem_id = (attr_map.get("id") or "").strip()
        if elem_id:
            self.ids.add(elem_id)

        raw_class = attr_map.get("class") or ""
        class_tokens = [c for c in raw_class.split() if c]
        self.classes.update(class_tokens)

        inline_style = attr_map.get("style")
        if inline_style:
            self.inline_styles.append(inline_style)

        if tag_lower == "style":
            self._in_style = True
            self._current_style_chunks = []

        if tag_lower == "link":
            href = (attr_map.get("href") or "").strip()
            rel = (attr_map.get("rel") or "").lower()
            if "stylesheet" in rel and re.match(r"^(?:https?:)?//", href, re.IGNORECASE):
                self.external_stylesheets.append(href)

        if tag_lower in ("img", "video", "source", "audio"):
            media_src = (attr_map.get("src") or "").strip()
            if media_src and not re.match(r"^(?:data:|#)", media_src, re.IGNORECASE):
                self.local_media.append(media_src)

        if tag_lower == "script":
            self._in_script = True
            self._current_script_chunks = []
            src = (attr_map.get("src") or "").strip()
            if src and re.match(r"^(?:https?:)?//", src, re.IGNORECASE):
                self.external_scripts.append(src)

        if tag_lower == "section":
            if "slide" in class_tokens and self._slide_depth == 0:
                slide = SlideInfo(index=len(self.slides) + 1)
                slide.arch = next((c for c in class_tokens if c.startswith("arch-")), None)
                self.slides.append(slide)
                self._current_slide = slide
                self._slide_depth = 1
            elif self._slide_depth > 0:
                self._slide_depth += 1

        has_spot_class = "spot-item" in class_tokens
        has_spot_attr = "data-spot-step" in attr_map
        if has_spot_class or has_spot_attr:
            step_val = attr_map.get("data-spot-step")
            tag_label = f"<{tag_lower}" + (f' id="{elem_id}"' if elem_id else "") + ">"
            if self._current_slide is not None:
                self._current_slide.spot_steps.append((tag_label, step_val))
            else:
                self.orphan_spot_items.append((tag_label, step_val))

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if tag_lower == "style" and self._in_style:
            self._in_style = False
            self.style_blocks.append("".join(self._current_style_chunks))
            self._current_style_chunks = []

        if tag_lower == "script" and self._in_script:
            self._in_script = False
            self.script_blocks.append("".join(self._current_script_chunks))
            self._current_script_chunks = []

        if tag_lower == "section" and self._slide_depth > 0:
            self._slide_depth -= 1
            if self._slide_depth == 0:
                self._current_slide = None

    def handle_data(self, data: str) -> None:
        if self._in_style:
            self._current_style_chunks.append(data)
        if self._in_script:
            self._current_script_chunks.append(data)


def strip_css_comments(css: str) -> str:
    """Remove /* ... */ comments from CSS."""
    return re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)


def extract_css_rules_outside_print(css: str) -> List[Tuple[str, str]]:
    """Parse top-level and nested CSS rules while skipping @media print blocks.

    Returns a list of (selector_text, declaration_body) tuples for style rules.
    """
    cleaned = strip_css_comments(css)
    rules: List[Tuple[str, str]] = []

    def _walk(src: str, skip_print: bool = True) -> None:
        i = 0
        n = len(src)
        while i < n:
            while i < n and src[i].isspace():
                i += 1
            if i >= n:
                break

            start = i
            while i < n and src[i] not in "{;":
                i += 1
            if i >= n:
                break

            if src[i] == ";":
                i += 1
                continue

            header = src[start:i].strip()
            # Find matching closing brace
            depth = 1
            body_start = i + 1
            i += 1
            while i < n and depth > 0:
                ch = src[i]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                i += 1
            body = src[body_start : i - 1]

            if header.startswith("@"):
                if skip_print and MEDIA_PRINT_RE.match(header):
                    continue
                if re.match(r"^@(?:media|supports|layer|container)\b", header, re.IGNORECASE):
                    _walk(body, skip_print=skip_print)
                # Skip @keyframes, @font-face, @page, etc.
            else:
                rules.append((header, body))

    _walk(cleaned, skip_print=True)
    return rules


def check_fixed_stage(parser: DeckHTMLParser, raw_html: str, all_css: str) -> CheckResult:
    """Check 1: 1920x1080 fixed-stage structure."""
    missing: List[str] = []
    if "deck-viewport" not in parser.classes:
        missing.append(".deck-viewport")
    if "deck-stage" not in parser.classes:
        missing.append(".deck-stage")
    if "deckStage" not in parser.ids:
        missing.append("#deckStage")

    has_1920 = bool(re.search(r"\b1920(?:px)?\b", all_css) or re.search(r"\b1920\b", raw_html))
    has_1080 = bool(re.search(r"\b1080(?:px)?\b", all_css) or re.search(r"\b1080\b", raw_html))
    if not has_1920:
        missing.append("1920")
    if not has_1080:
        missing.append("1080")

    if missing:
        return CheckResult(
            1,
            "1920x1080固定ステージ構造",
            "FAIL",
            f"必須要素または寸法指定が不足: {', '.join(missing)}",
        )
    return CheckResult(
        1,
        "1920x1080固定ステージ構造",
        "PASS",
        ".deck-viewport / .deck-stage / #deckStage / 1920x1080 を確認",
    )


def check_slides_exist(parser: DeckHTMLParser) -> CheckResult:
    """Check 2: Existence and count of section.slide."""
    count = len(parser.slides)
    if count == 0:
        return CheckResult(2, "section.slide 存在確認", "FAIL", "section.slide が0枚です")
    return CheckResult(2, "section.slide 存在確認", "PASS", f"section.slide を {count} 枚検出")


def check_no_display_none_on_slide(all_css: str) -> CheckResult:
    """Check 3: Ensure .slide rules outside @media print do not use display: none."""
    rules = extract_css_rules_outside_print(all_css)
    offending: List[str] = []

    for selector, body in rules:
        selectors = [s.strip() for s in selector.split(",") if s.strip()]
        matched_slide = [s for s in selectors if SLIDE_SELECTOR_RE.search(s)]
        if matched_slide and DISPLAY_NONE_RE.search(body):
            offending.append(", ".join(matched_slide))

    if offending:
        return CheckResult(
            3,
            ".slide の display: none 禁止",
            "FAIL",
            f"@media print 外の .slide ルールで display: none を検出: {' / '.join(offending)}",
        )
    return CheckResult(
        3,
        ".slide の display: none 禁止",
        "PASS",
        "@media print 外の .slide 切替に display: none の使用なし",
    )


def parse_spot_step_expression(expr: str) -> Tuple[bool, List[int]]:
    """Parse data-spot-step expression (integer, comma-separated, N+, or N-M).

    Returns (is_valid, list_of_step_numbers).
    """
    stripped = expr.strip()
    if not stripped:
        return False, []

    tokens = [t.strip() for t in stripped.split(",")]
    steps: List[int] = []
    for token in tokens:
        if not token:
            return False, []
        match = SPOT_TOKEN_RE.match(token)
        if not match:
            return False, []
        start = int(match.group(1))
        end_str = match.group(3)
        if end_str is not None:
            end = int(end_str)
            lo, hi = min(start, end), max(start, end)
            steps.extend(range(lo, hi + 1))
        else:
            steps.append(start)
    return True, steps


def check_spotlight_contract(parser: DeckHTMLParser) -> CheckResult:
    """Check 4: .spot-item + data-spot-step syntax and per-slide gap warning."""
    syntax_errors: List[str] = []
    warnings: List[str] = []
    total_items = 0
    spotlight_slides = 0

    for slide in parser.slides:
        if not slide.spot_steps:
            continue
        spotlight_slides += 1
        slide_step_numbers: Set[int] = set()

        for tag_label, step_val in slide.spot_steps:
            total_items += 1
            if step_val is None:
                warnings.append(f"Slide {slide.index} {tag_label}: .spot-item に data-spot-step が未指定")
                continue
            valid, parsed_steps = parse_spot_step_expression(step_val)
            if not valid:
                syntax_errors.append(
                    f"Slide {slide.index} {tag_label}: 不正な data-spot-step='{step_val}'"
                )
            else:
                slide_step_numbers.update(parsed_steps)

        if slide_step_numbers:
            start = 0 if 0 in slide_step_numbers else 1
            max_step = max(slide_step_numbers)
            expected = set(range(start, max_step + 1))
            missing = sorted(expected - slide_step_numbers)
            if missing:
                missing_str = ", ".join(str(m) for m in missing)
                warnings.append(f"Slide {slide.index}: ステップ欠番あり (欠番: {missing_str})")

    for tag_label, step_val in parser.orphan_spot_items:
        total_items += 1
        if step_val is not None:
            valid, _ = parse_spot_step_expression(step_val)
            if not valid:
                syntax_errors.append(
                    f"スライド外 {tag_label}: 不正な data-spot-step='{step_val}'"
                )
        warnings.append(f"スライド外 {tag_label}: section.slide の外にスポットライト要素を検出")

    if syntax_errors:
        return CheckResult(
            4,
            "スポットライト契約 (.spot-item / data-spot-step)",
            "FAIL",
            "; ".join(syntax_errors),
        )
    if warnings:
        return CheckResult(
            4,
            "スポットライト契約 (.spot-item / data-spot-step)",
            "WARN",
            "; ".join(warnings),
        )
    if total_items == 0:
        return CheckResult(
            4,
            "スポットライト契約 (.spot-item / data-spot-step)",
            "PASS",
            "スポットライト要素なし（構文エラーなし）",
        )
    return CheckResult(
        4,
        "スポットライト契約 (.spot-item / data-spot-step)",
        "PASS",
        f"{spotlight_slides} スライド / {total_items} 要素の構文・連番を確認",
    )


def check_required_controllers(parser: DeckHTMLParser) -> CheckResult:
    """Check 5: 編集トグルとホットゾーンが必須。カウンター類（手動ステップ送り型の操作バー）は任意。"""
    missing = [f"#{cid}" for cid in REQUIRED_CONTROLLER_IDS if cid not in parser.ids]
    has_hotzone = "editHotzone" in parser.ids or "edit-hotzone" in parser.classes
    if not has_hotzone:
        missing.append("#editHotzone（または .edit-hotzone）")
    if missing:
        return CheckResult(
            5,
            "必須コントローラー要素",
            "FAIL",
            f"不足している要素: {', '.join(missing)}",
        )
    absent = [f"#{cid}" for cid in OPTIONAL_CONTROLLER_IDS if cid not in parser.ids]
    if absent:
        return CheckResult(
            5,
            "必須コントローラー要素",
            "PASS",
            "編集トグル・ホットゾーンを確認（任意の操作バー要素なし: "
            + ", ".join(absent)
            + "。時間差演出型・1キー1枚のデッキなら問題なし）",
        )
    return CheckResult(
        5,
        "必須コントローラー要素",
        "PASS",
        "編集トグル・ホットゾーン・#slideCounter・#stepCounter・#progressFill をすべて確認",
    )


def check_print_and_reduced_motion(all_css: str) -> CheckResult:
    """Check 6: @media print and prefers-reduced-motion exist."""
    cleaned = strip_css_comments(all_css)
    missing: List[str] = []
    if not MEDIA_PRINT_RE.search(cleaned):
        missing.append("@media print")
    if not REDUCED_MOTION_RE.search(cleaned):
        missing.append("prefers-reduced-motion")

    if missing:
        return CheckResult(
            6,
            "@media print / prefers-reduced-motion",
            "FAIL",
            f"未定義のメディアクエリ: {', '.join(missing)}",
        )
    return CheckResult(
        6,
        "@media print / prefers-reduced-motion",
        "PASS",
        "@media print と prefers-reduced-motion の両方を確認",
    )


def check_no_negated_css_functions(all_css: str, inline_styles: List[str]) -> CheckResult:
    """Check 7: No direct negation of CSS math functions (-clamp(, -min(, -max().)"""
    cleaned = strip_css_comments(all_css) + "\n" + "\n".join(inline_styles)
    matches = sorted({f"-{m.group(1).lower()}(" for m in CSS_NEGATED_FUNC_RE.finditer(cleaned)})
    if matches:
        return CheckResult(
            7,
            "CSS関数の直接マイナス否定禁止",
            "FAIL",
            f"無効なCSS構文を検出: {', '.join(matches)}（calc(-1 * ...) を使用してください）",
        )
    return CheckResult(
        7,
        "CSS関数の直接マイナス否定禁止",
        "PASS",
        "-clamp( / -min( / -max( / -var( の直接使用なし",
    )


def check_no_external_scripts(parser: DeckHTMLParser, all_css: str) -> CheckResult:
    """Check 8: 単一HTML完結（外部JS=FAIL，外部CSS/書体・外部素材=WARN）。"""
    name = "単一HTML完結（外部依存なし）"
    if parser.external_scripts:
        return CheckResult(8, name, "FAIL", f"外部スクリプトを検出: {', '.join(parser.external_scripts)}")
    notes: List[str] = []
    embedded_font = bool(EMBEDDED_FONT_RE.search(all_css))
    if parser.external_stylesheets and not embedded_font:
        notes.append(
            "外部スタイルシート（Webフォント等）を参照: " + ", ".join(parser.external_stylesheets[:2])
            + " ※ネットのない会場で書体が崩れる。使う文字をサブセット化して base64 の @font-face で埋め込むこと"
        )
    if parser.local_media:
        notes.append(
            "外部ファイル参照の素材: " + ", ".join(parser.local_media[:3])
            + "（動画は同梱ファイルが前提なので意図どおりなら可。画像は data URI での埋め込みを推奨）"
        )
    if notes:
        return CheckResult(8, name, "WARN", " / ".join(notes))
    if parser.external_stylesheets:
        return CheckResult(8, name, "PASS", "外部 <script> なし。Webフォントのリンクは予備のみ（書体は base64 で埋め込み済み）")
    return CheckResult(8, name, "PASS", "外部 <script>・外部CSS・外部素材なし（単一HTML完結）")


def check_generic_purple_gradient(all_css: str, inline_styles: List[str]) -> CheckResult:
    """Check 9: Style warning for overuse of generic AI purple gradients."""
    cleaned = (strip_css_comments(all_css) + "\n" + "\n".join(inline_styles)).lower()
    color_counts: Dict[str, int] = {}
    for hx in GENERIC_PURPLE_HEXES:
        cnt = len(re.findall(re.escape(hx) + r"(?![0-9a-f])", cleaned))
        if cnt > 0:
            color_counts[hx] = cnt

    total_purple_hits = sum(color_counts.values())
    purple_in_gradient = False
    for grad_match in GRADIENT_BLOCK_RE.finditer(cleaned):
        grad_text = grad_match.group(0)
        if any(hx in grad_text for hx in GENERIC_PURPLE_HEXES):
            purple_in_gradient = True
            break

    if purple_in_gradient or total_purple_hits >= 3:
        found = ", ".join(f"{k}({v}回)" for k, v in color_counts.items())
        reason = "グラデーション内で検出" if purple_in_gradient else f"計{total_purple_hits}回使用"
        return CheckResult(
            9,
            "汎用AI紫グラデーション警告",
            "WARN",
            f"汎用AI系の紫カラーを検出 ({reason}): {found}",
        )
    return CheckResult(
        9,
        "汎用AI紫グラデーション警告",
        "PASS",
        "汎用AI紫グラデーションの多用なし",
    )


def check_hotzone_timer(parser: DeckHTMLParser) -> CheckResult:
    """Check 10: 編集ホットゾーンを JS の 400ms タイマーで制御している（CSS の ~ や :hover だけに頼らない）。"""
    name = "JS 400ms ホットゾーン"
    scripts = "\n".join(parser.script_blocks)
    if "mouseenter" in scripts and HOTZONE_TIMER_RE.search(scripts):
        return CheckResult(10, name, "PASS", "mouseenter/mouseleave と 400ms タイマーを確認")
    return CheckResult(10, name, "WARN", "400ms の setTimeout と mouseenter によるホットゾーン制御が見つからない（不変条件 4）")


def check_active_alias(parser: DeckHTMLParser, all_css: str) -> CheckResult:
    """Check 11: CSS が .is-active を条件にしているなら，JS が実際に付与している。"""
    name = ".is-active の付与整合"
    if not IS_ACTIVE_SELECTOR_RE.search(all_css):
        return CheckResult(11, name, "PASS", "CSS は .is-active に依存していない（.visible で発火）")
    scripts = "\n".join(parser.script_blocks)
    if "is-active" in scripts:
        return CheckResult(11, name, "PASS", "CSS の .is-active を JS が付与していることを確認")
    return CheckResult(11, name, "FAIL", "CSS は .is-active で演出を発火させるが JS が付与しない（表紙・統合・積層・結びの演出が始まらない）。.visible に統一するか，正本のコントローラーを使う")


# アーキタイプの系統（slide-archetypes.md / -2.md / -3.md / numeric-visuals-and-pierce.md の全 38 種）。同じ系統が続くとデッキが単調になる
ARCH_FAMILY: Dict[str, str] = {
    **{k: "words" for k in (
        "arch-cover", "arch-closing", "arch-statement", "arch-quote", "arch-divider",
        "arch-cover-editorial", "arch-cover-data",
    )},
    **{k: "structure" for k in (
        "arch-toc", "arch-3col", "arch-melt", "arch-kpi", "arch-roadmap",
        "arch-matrix", "arch-flow", "arch-chart", "arch-wall", "arch-faq",
        "arch-linechart", "arch-quadrant", "arch-funnel", "arch-vtimeline",
        "arch-unit-surge", "arch-tile-tally", "arch-equation-bar",
    )},
    **{k: "things" for k in (
        "arch-gather", "arch-stack", "arch-demo", "arch-gallery", "arch-code",
        "arch-orbit", "arch-team",
        "arch-donut", "arch-tree", "arch-compare-curtain", "arch-devices",
        "arch-scale-crowd", "arch-dual-units", "arch-stack-pierce",
    )},
}
MAX_SAME_FAMILY_RUN = 3  # 同じ系統がこれより長く続いたら警告
MIN_DISTINCT_ARCH = 4    # 6 枚以上のデッキで，使っている型の種類がこれ未満なら警告
MIN_SLIDES_FOR_VARIETY = 6


def check_archetype_rhythm(parser: DeckHTMLParser) -> CheckResult:
    """Check 12: 構図のリズム。同じ型の連続・同じ系統の長い連続・型の種類の少なさを警告する（アーキタイプを使っていないデッキは対象外）。"""
    name = "構図のリズム"
    archs = [(sl.index, sl.arch) for sl in parser.slides if sl.arch]
    if not archs:
        return CheckResult(12, name, "PASS", "arch-* を使っていないため対象外")

    problems: List[str] = []
    for (i1, a1), (i2, a2) in zip(archs, archs[1:]):
        if a1 == a2 and i2 == i1 + 1:
            problems.append(f"{i1}→{i2} 枚目が同じ型（{a1}）")

    run_start, run_family, run_len = 0, None, 0
    for idx, (slide_no, arch) in enumerate(archs):
        family = ARCH_FAMILY.get(arch)
        if family is not None and family == run_family:
            run_len += 1
        else:
            run_start, run_family, run_len = slide_no, family, 1
        if run_family is not None and run_len == MAX_SAME_FAMILY_RUN + 1:
            problems.append(f"{run_start} 枚目から同じ系統（{run_family}）が 4 枚以上続く")

    distinct = {a for _, a in archs}
    if len(parser.slides) >= MIN_SLIDES_FOR_VARIETY and len(distinct) < MIN_DISTINCT_ARCH:
        problems.append(f"{len(parser.slides)} 枚中，使っている型は {len(distinct)} 種類だけ")

    if problems:
        return CheckResult(12, name, "WARN", "；".join(problems) + "（言葉・構造・物の系統を交互に挟む。spotlight-presets.md §3）")
    return CheckResult(12, name, "PASS", f"{len(archs)} 枚・{len(distinct)} 種類の型で，連続や偏りなし")


# --- 13 項目目: AI っぽさ（背景グラデ・多色グラデ・ネオン発光・内部ラベル・小さい文字） ---
MIN_BODY_FONT_PX = 16           # スライド本文の文字サイズの下限
MAX_REPORTED_SAMPLES = 3        # 警告に例として挙げる件数
CHROME_SELECTOR_RE = re.compile(
    r"deck-controls|edit-|nav-btn|agenda|hotzone|counter|progress|\.no\b|speaker|print",
    re.IGNORECASE,
)
OPTICAL_BEAM_SELECTOR_RE = re.compile(
    r"(?:^|[\s,>+~])\.(?:spot-beam|light-(?:dawn|noon|horizon|pool|calm)|lg-[a-z0-9_-]+|ax|src|ring|fl|bar18)(?![a-zA-Z0-9_-])",
    re.IGNORECASE,
)
CANVAS_TARGET_RE = re.compile(
    r"^(?:html|body|section\.slide(?:\.[a-zA-Z0-9_-]+)*|\.deck-viewport|\.deck-stage|\.slide(?:\.[a-zA-Z0-9_-]+)*)$",
    re.IGNORECASE,
)
ATTR_SUFFIX_RE = re.compile(r"\[[^\]]*\]")
PSEUDO_SUFFIX_RE = re.compile(r"::?[a-zA-Z-]+(?:\([^)]*\))?")
GRADIENT_START_RE = re.compile(r"(?:repeating-)?(linear|radial|conic)-gradient\s*\(", re.IGNORECASE)
DROP_SHADOW_START_RE = re.compile(r"drop-shadow\s*\(", re.IGNORECASE)
BACKDROP_BLUR_RE = re.compile(
    r"(?:-webkit-)?backdrop-filter\s*:[^;{}]*?blur\(\s*(\d+(?:\.\d+)?)px\s*\)",
    re.IGNORECASE,
)
GRADIENT_TEXT_RE = re.compile(
    r"(?:-webkit-)?background-clip\s*:\s*text|-webkit-text-fill-color\s*:\s*transparent",
    re.IGNORECASE,
)
HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")
RGB_FUNC_RE = re.compile(
    r"rgba?\(\s*([0-9.]+%?)\s*[,\s]\s*([0-9.]+%?)\s*[,\s]\s*([0-9.]+%?)(?:\s*[,/]\s*([0-9.]+%?))?\s*\)",
    re.IGNORECASE,
)
HSL_FUNC_RE = re.compile(
    r"hsla?\(\s*([0-9.]+)(?:deg)?\s*[,\s]\s*([0-9.]+)%\s*[,\s]\s*([0-9.]+)%(?:\s*[,/]\s*([0-9.]+%?))?\s*\)",
    re.IGNORECASE,
)
VAR_FUNC_RE = re.compile(r"var\([^)]*\)", re.IGNORECASE)
FUNC_CALL_RE = re.compile(r"[a-zA-Z_-]+\([^()]*\)")
MICRO_DOT_RADIAL_RE = re.compile(r"\b(?:0?\.\d+|[12](?:\.\d+)?)px\b", re.IGNORECASE)
NEON_ACCENT_VAR_RE = re.compile(r"--(?:beam-accent|glow-gold)\b")
INLINE_STYLE_ATTR_RE = re.compile(r"""\bstyle\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
CANVAS_TAG_RE = re.compile(r"<(body|main|section|div)\b([^>]*)>", re.IGNORECASE)
CLASS_ATTR_RE = re.compile(r"""\bclass\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
SCRIPT_STYLE_RE = re.compile(r"<(script|style)\b.*?</\1>", re.IGNORECASE | re.DOTALL)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)

KNOWN_INTERNAL_TOKENS: Set[str] = {
    # 16 themes
    "fluorite-ice", "amber-stage", "emerald-optical", "crimson-keynote", "monochrome-editorial",
    "noir-editorial", "cyan-terminal", "copper-forge", "moss-observatory", "silver-fog",
    "cobalt-blueprint", "burgundy-salon", "slate-instrument", "deep-teal-lab",
    "sumi-gold-craft", "graphite-mono-bold",
    # 5 surfaces
    "optical", "architect", "instrument", "editorial", "monolith",
    # 7 backdrops
    "void", "dot-matrix", "arch-grid", "scanlines", "editorial-columns", "radial-rings", "diagonal-hatch",
    # 6 spot styles
    "circle", "frame", "band", "column", "reticle", "spotlight-cone",
    # 7 transitions
    "fade", "glide", "lift", "zoom", "wipe", "iris", "focus",
}
SLASH_TOKEN_LABEL_RE = re.compile(
    r">\s*([a-z][a-z0-9-]*(?:\s*/\s*[a-z0-9][a-z0-9-]*)+)\s*<"
)
DOUBLE_SLASH_META_RE = re.compile(
    r">\s*([A-Z][A-Z0-9 -]{2,}\s*//\s*(?:1920[^\s<]*|BEFORE|AFTER|STEP\b[^<]*|THEME\b[^<]*|SLIDE\b[^<]*))\s*<"
)
NUMBERED_CAPS_LABEL_RE = re.compile(r">\s*(\d{1,2}(?:-[A-Z]+)? / [A-Z][A-Za-z0-9&; \-]{3,})\s*<")

VIOLET_HUE_RANGE = (250.0, 330.0)     # 紫〜マゼンタの色相（度）
VIOLET_MIN_SATURATION = 0.50
VIOLET_MIN_VALUE = 0.25
VIOLET_MIN_ALPHA = 0.15
MULTIHUE_MIN_SATURATION = 0.40
MULTIHUE_MIN_VALUE = 0.25
MULTIHUE_MIN_ALPHA = 0.20
MULTIHUE_MIN_DELTA_DEG = 35.0
NEON_BLUR_MIN_PX = 14.0
NEON_MIN_SATURATION = 0.45
NEON_MIN_VALUE = 0.30
NEON_MIN_ALPHA = 0.25
MAX_GLASS_BLUR_PX = 16.0


def _parse_alpha(raw: Optional[str]) -> float:
    if not raw:
        return 1.0
    s = raw.strip()
    if s.endswith("%"):
        return max(0.0, min(1.0, float(s[:-1]) / 100.0))
    return max(0.0, min(1.0, float(s)))


def _parse_rgb_channel(raw: str) -> float:
    s = raw.strip()
    if s.endswith("%"):
        return max(0.0, min(1.0, float(s[:-1]) / 100.0))
    return max(0.0, min(1.0, float(s) / 255.0))


def hex_to_hsva(raw: str) -> Tuple[float, float, float, float]:
    """#rgb / #rgba / #rrggbb / #rrggbbaa を (色相[度], 彩度, 明度, 不透明度) へ変換する。"""
    if len(raw) == 3:
        digits, alpha = "".join(c * 2 for c in raw), 1.0
    elif len(raw) == 4:
        digits = "".join(c * 2 for c in raw[:3])
        alpha = int(raw[3] * 2, 16) / 255.0
    elif len(raw) == 6:
        digits, alpha = raw, 1.0
    else:
        digits, alpha = raw[:6], int(raw[6:8], 16) / 255.0
    r, g, b = (int(digits[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360.0, s, v, alpha


def parse_css_colors(text: str) -> List[Tuple[float, float, float, float]]:
    """CSS 値文字列からリテラル色（hex / rgb / rgba / hsl / hsla）を (H, S, V, A) で抽出する。"""
    colors: List[Tuple[float, float, float, float]] = []
    for m in HEX_COLOR_RE.finditer(text):
        colors.append(hex_to_hsva(m.group(1)))
    for m in RGB_FUNC_RE.finditer(text):
        r = _parse_rgb_channel(m.group(1))
        g = _parse_rgb_channel(m.group(2))
        b = _parse_rgb_channel(m.group(3))
        a = _parse_alpha(m.group(4))
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        colors.append((h * 360.0, s, v, a))
    for m in HSL_FUNC_RE.finditer(text):
        h_deg = float(m.group(1)) % 360.0
        s_hsl = max(0.0, min(1.0, float(m.group(2)) / 100.0))
        l_hsl = max(0.0, min(1.0, float(m.group(3)) / 100.0))
        a = _parse_alpha(m.group(4))
        r, g, b = colorsys.hls_to_rgb(h_deg / 360.0, l_hsl, s_hsl)
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        colors.append((h * 360.0, s, v, a))
    return colors


def _extract_balanced_parens(text: str, open_paren_idx: int) -> Tuple[str, int]:
    """open_paren_idx ('(') から対応する ')' までの内部文字列と終端インデックスを返す。"""
    depth = 1
    i = open_paren_idx + 1
    n = len(text)
    quote: Optional[str] = None
    while i < n and depth > 0:
        ch = text[i]
        if quote:
            if ch == quote and (i == 0 or text[i - 1] != "\\"):
                quote = None
        else:
            if ch in ("'", '"'):
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
        i += 1
    return text[open_paren_idx + 1 : i - 1], i


def extract_gradients(css_text: str) -> List[Tuple[str, str]]:
    """ネストした括弧（rgba / color-mix / var 等）を考慮して CSS グラデーションを抽出する。"""
    found: List[Tuple[str, str]] = []
    pos = 0
    while True:
        m = GRADIENT_START_RE.search(css_text, pos)
        if not m:
            break
        inner, end = _extract_balanced_parens(css_text, m.end() - 1)
        found.append((m.group(1).lower(), inner))
        pos = end
    return found


def parse_css_declarations(body: str) -> List[Tuple[str, str]]:
    """宣言ブロック（末尾セミコロン省略可）を (property_lower, value) のリストへ分解する。"""
    decls: List[Tuple[str, str]] = []
    parts: List[str] = []
    buf: List[str] = []
    depth = 0
    quote: Optional[str] = None
    for idx, ch in enumerate(body):
        if quote:
            buf.append(ch)
            if ch == quote and (idx == 0 or body[idx - 1] != "\\"):
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
        elif ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == ";" and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf))
    for part in parts:
        if ":" not in part:
            continue
        prop, val = part.split(":", 1)
        prop_clean = prop.strip().lower()
        val_clean = val.strip()
        if prop_clean and val_clean:
            decls.append((prop_clean, val_clean))
    return decls


def split_top_level_commas(value: str) -> List[str]:
    """括弧外のカンマで CSS 値リスト（box-shadow 層など）を分割する。"""
    items: List[str] = []
    buf: List[str] = []
    depth = 0
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            items.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        items.append(tail)
    return items


def _strip_nested_funcs(text: str) -> str:
    prev = text
    while True:
        nxt = FUNC_CALL_RE.sub(" ", prev)
        if nxt == prev:
            return nxt
        prev = nxt


def _has_neon_shadow_layer(layer: str) -> bool:
    """単一の box-shadow / drop-shadow 層が有彩色ネオン発光か判定する。"""
    no_funcs = _strip_nested_funcs(layer)
    lengths = re.findall(r"(?<![a-zA-Z0-9_-])-?(?:\d+(?:\.\d+)?px|0\b)", no_funcs)
    if len(lengths) < 3:
        return False
    blur_token = lengths[2]
    blur_px = 0.0 if blur_token == "0" else float(blur_token[:-2])
    if blur_px < NEON_BLUR_MIN_PX:
        return False
    if NEON_ACCENT_VAR_RE.search(layer):
        return True
    for _h, s, v, a in parse_css_colors(VAR_FUNC_RE.sub("", layer)):
        if s >= NEON_MIN_SATURATION and v >= NEON_MIN_VALUE and a >= NEON_MIN_ALPHA:
            return True
    return False


def _is_ai_canvas_gradient_value(bg_val: str) -> bool:
    """スライド／ステージ背景の background / background-image 値が AI っぽいグラデ背景か判定する。"""
    grads = extract_gradients(bg_val)
    if not grads:
        return False
    if len(grads) >= 2:
        return True
    kind, args = grads[0]
    if kind in ("linear", "conic"):
        return True
    # 単一の radial-gradient: 極薄の無彩色マイクロドット（1〜2px）だけは除外し、面塗り・色ウォッシュを検知
    colors = parse_css_colors(VAR_FUNC_RE.sub("", args))
    is_micro_dot = bool(MICRO_DOT_RADIAL_RE.search(args)) and "/" in bg_val
    has_chromatic = any(s >= 0.35 and v >= 0.20 and a >= 0.20 for _h, s, v, a in colors)
    has_strong_wash = any(a >= 0.30 for _h, _s, _v, a in colors)
    if has_chromatic or has_strong_wash:
        return True
    return not is_micro_dot


def _classify_gradient(args: str) -> Tuple[bool, bool]:
    """グラデーション引数から (紫〜マゼンタ系か, 2色以上の色相遷移か) を返す。"""
    colors = parse_css_colors(VAR_FUNC_RE.sub("", args))
    is_violet = any(
        VIOLET_HUE_RANGE[0] <= h <= VIOLET_HUE_RANGE[1]
        and s >= VIOLET_MIN_SATURATION
        and v >= VIOLET_MIN_VALUE
        and a >= VIOLET_MIN_ALPHA
        for h, s, v, a in colors
    )
    chromatic_hues = [
        h
        for h, s, v, a in colors
        if s >= MULTIHUE_MIN_SATURATION and v >= MULTIHUE_MIN_VALUE and a >= MULTIHUE_MIN_ALPHA
    ]
    is_multihue = False
    for i, h1 in enumerate(chromatic_hues):
        for h2 in chromatic_hues[i + 1 :]:
            diff = abs(h1 - h2)
            if min(diff, 360.0 - diff) >= MULTIHUE_MIN_DELTA_DEG:
                is_multihue = True
                break
        if is_multihue:
            break
    return is_violet, is_multihue


def _is_internal_slash_label(text: str) -> bool:
    tokens = [t.strip().lower() for t in text.split("/") if t.strip()]
    if len(tokens) < 2:
        return False
    if any(t in KNOWN_INTERNAL_TOKENS or t.startswith("arch-") for t in tokens):
        return True
    return len(tokens) >= 3 and sum(1 for t in tokens if "-" in t) >= 2


def _is_canvas_selector(part: str) -> bool:
    """セレクタ片がステージ／スライド背景自身（子要素や [data-backdrop] 定義を除く）を指すか判定する。"""
    if not part or "[data-backdrop" in part:
        return False
    tail = re.split(r"[\s>+~]+", part.strip())[-1]
    cleaned = PSEUDO_SUFFIX_RE.sub("", ATTR_SUFFIX_RE.sub("", tail)).strip()
    return bool(cleaned and CANVAS_TARGET_RE.match(cleaned))


def check_ai_look(
    raw_html: str,
    all_css: str,
    inline_styles: Optional[List[str]] = None,
) -> CheckResult:
    """Check 13: AI っぽい背景グラデ・多色グラデ・グラデ文字・ネオン発光・過剰ブラー・内部ラベル・小さい文字を警告する（常に WARN どまり）。"""
    name = "AI っぽさ（背景グラデ・演出・ラベル・文字）"
    problems: List[str] = []
    rules = extract_css_rules_outside_print(all_css)

    visible_html = HTML_COMMENT_RE.sub("", SCRIPT_STYLE_RE.sub("", raw_html))
    if inline_styles is None:
        inline_styles = [m.group(1) or m.group(2) or "" for m in INLINE_STYLE_ATTR_RE.finditer(visible_html)]

    # 1. スライド／ステージ背景のグラデーション（オーロラ・メッシュ含む。同一セレクタの後ろの上書きを反映）
    canvas_bg_effective: Dict[str, Dict[str, str]] = {}
    for selector, body in rules:
        decls = parse_css_declarations(body)
        bg_decls = [(p, v) for p, v in decls if p in ("background", "background-image")]
        if not bg_decls:
            continue
        for raw_part in selector.split(","):
            part = re.sub(r"\s+", " ", raw_part.strip())
            if not _is_canvas_selector(part):
                continue
            slot = canvas_bg_effective.setdefault(part, {})
            for prop, val in bg_decls:
                if prop == "background":
                    slot["background"] = val
                    slot.pop("background-image", None)
                else:
                    slot["background-image"] = val

    canvas_grad_hits: List[str] = []
    for sel, props in canvas_bg_effective.items():
        for val in props.values():
            if _is_ai_canvas_gradient_value(val):
                canvas_grad_hits.append(sel[:30])
                break
    for m in CANVAS_TAG_RE.finditer(visible_html):
        tag_name = m.group(1).lower()
        attrs = m.group(2)
        cls_m = CLASS_ATTR_RE.search(attrs)
        cls_tokens = set((cls_m.group(1) or cls_m.group(2) or "").split()) if cls_m else set()
        if tag_name == "body" or (cls_tokens & {"slide", "deck-stage", "deck-viewport"}):
            st_m = INLINE_STYLE_ATTR_RE.search(attrs)
            if st_m:
                st_val = st_m.group(1) or st_m.group(2) or ""
                for prop, val in parse_css_declarations(st_val):
                    if prop in ("background", "background-image") and _is_ai_canvas_gradient_value(val):
                        canvas_grad_hits.append(f"<{tag_name} style>")
                        break
    if canvas_grad_hits:
        sample = ", ".join(canvas_grad_hits[:MAX_REPORTED_SAMPLES])
        suffix = " ほか" if len(canvas_grad_hits) > MAX_REPORTED_SAMPLES else ""
        problems.append(f"スライド／ステージ背景にグラデーション（オーロラ・メッシュ含む）がある（{sample}{suffix}）")

    # 2. グラデーション文字・多色グラデーション・紫系グラデーション・色付きネオン発光・過剰グラスモーフィズム
    has_grad_text = False
    has_violet_grad = False
    has_multihue_grad = False
    neon_hits: List[str] = []
    glass_hits: List[str] = []
    small: List[str] = []

    for selector, body in rules:
        if "[data-backdrop" in selector:
            continue
        is_chrome = bool(CHROME_SELECTOR_RE.search(selector))
        is_optical_beam = bool(OPTICAL_BEAM_SELECTOR_RE.search(selector))
        short_sel = selector.strip().splitlines()[-1][:28]

        if GRADIENT_TEXT_RE.search(body):
            has_grad_text = True

        if not is_chrome:
            for _kind, args in extract_gradients(body):
                v_hit, m_hit = _classify_gradient(args)
                if v_hit:
                    has_violet_grad = True
                if m_hit:
                    has_multihue_grad = True

            for prop, val in parse_css_declarations(body):
                if prop == "box-shadow" and not is_optical_beam:
                    if any(_has_neon_shadow_layer(layer) for layer in split_top_level_commas(val)):
                        neon_hits.append(short_sel)
                elif prop == "filter" and not is_optical_beam:
                    pos = 0
                    while True:
                        dm = DROP_SHADOW_START_RE.search(val, pos)
                        if not dm:
                            break
                        inner, end = _extract_balanced_parens(val, dm.end() - 1)
                        if _has_neon_shadow_layer(inner):
                            neon_hits.append(short_sel)
                            break
                        pos = end
                elif prop == "font-size":
                    fm = re.match(r"(\d+(?:\.\d+)?)px\b", val)
                    if fm and float(fm.group(1)) < MIN_BODY_FONT_PX:
                        small.append(f"{short_sel} {fm.group(1)}px")

            for bm in BACKDROP_BLUR_RE.finditer(body):
                if float(bm.group(1)) >= MAX_GLASS_BLUR_PX:
                    glass_hits.append(f"{short_sel} blur({bm.group(1)}px)")

    for st in inline_styles:
        if GRADIENT_TEXT_RE.search(st):
            has_grad_text = True
        for _kind, args in extract_gradients(st):
            v_hit, m_hit = _classify_gradient(args)
            if v_hit:
                has_violet_grad = True
            if m_hit:
                has_multihue_grad = True
        for prop, val in parse_css_declarations(st):
            if prop == "box-shadow":
                if any(_has_neon_shadow_layer(layer) for layer in split_top_level_commas(val)):
                    neon_hits.append("inline style")
            elif prop == "filter":
                pos = 0
                while True:
                    dm = DROP_SHADOW_START_RE.search(val, pos)
                    if not dm:
                        break
                    inner, end = _extract_balanced_parens(val, dm.end() - 1)
                    if _has_neon_shadow_layer(inner):
                        neon_hits.append("inline style")
                        break
                    pos = end
            elif prop == "font-size":
                fm = re.match(r"(\d+(?:\.\d+)?)px\b", val)
                if fm and float(fm.group(1)) < MIN_BODY_FONT_PX:
                    small.append(f"inline style {fm.group(1)}px")
        for bm in BACKDROP_BLUR_RE.finditer(st):
            if float(bm.group(1)) >= MAX_GLASS_BLUR_PX:
                glass_hits.append(f"inline style blur({bm.group(1)}px)")

    if has_grad_text:
        problems.append("グラデーション文字（background-clip: text）がある")
    if has_violet_grad:
        problems.append("紫〜マゼンタ系のグラデーションがある")
    if has_multihue_grad:
        problems.append("2 色以上の色相遷移グラデーションがある")
    if neon_hits:
        uniq_neon = list(dict.fromkeys(neon_hits))
        problems.append(f"色付きネオン発光（box-shadow / drop-shadow）がある（{', '.join(uniq_neon[:MAX_REPORTED_SAMPLES])}）")
    if glass_hits:
        uniq_glass = list(dict.fromkeys(glass_hits))
        problems.append(f"過剰なグラスモーフィズム（backdrop-filter: blur >= {int(MAX_GLASS_BLUR_PX)}px）がある（{', '.join(uniq_glass[:MAX_REPORTED_SAMPLES])}）")

    # 3. 画面に出る内部ラベル（コメント除外済み HTML）
    labels: List[str] = []
    for m in SLASH_TOKEN_LABEL_RE.finditer(visible_html):
        if _is_internal_slash_label(m.group(1)):
            labels.append(m.group(1).strip())
    for m in DOUBLE_SLASH_META_RE.finditer(visible_html):
        labels.append(m.group(1).strip())
    for m in NUMBERED_CAPS_LABEL_RE.finditer(visible_html):
        labels.append(m.group(1).strip())
    if labels:
        sample = "、".join(x[:36] for x in labels[:MAX_REPORTED_SAMPLES])
        problems.append(f"画面にテーマ名・型名・番号付き英語見出しが出ている（{len(labels)} 件: {sample}）")

    if small:
        problems.append(f"{MIN_BODY_FONT_PX}px 未満の文字がある（{len(small)} 件: {', '.join(small[:MAX_REPORTED_SAMPLES])}）")

    if problems:
        return CheckResult(
            13,
            name,
            "WARN",
            "；".join(problems) + "（背景は単色の深暗色・多色グラデやネオン発光を避け・画面に出す文字は実際の資料の言葉だけ。SKILL.md Phase 3）",
        )
    return CheckResult(13, name, "PASS", "背景グラデ・多色グラデ・ネオン発光・過剰ブラー・内部ラベル・小さすぎる文字なし")


def validate_file(path: Path) -> Tuple[bool, List[CheckResult]]:
    """Run all 13 checks against a single HTML file."""
    if not path.is_file():
        return False, [
            CheckResult(0, "ファイル読み込み", "FAIL", f"ファイルが見つかりません: {path}")
        ]

    try:
        raw_html = path.read_text(encoding="utf-8")
    except OSError as exc:
        return False, [
            CheckResult(0, "ファイル読み込み", "FAIL", f"読み込みエラー: {exc}")
        ]

    parser = DeckHTMLParser()
    parser.feed(raw_html)
    parser.close()

    all_css = "\n".join(parser.style_blocks)

    results = [
        check_fixed_stage(parser, raw_html, all_css),
        check_slides_exist(parser),
        check_no_display_none_on_slide(all_css),
        check_spotlight_contract(parser),
        check_required_controllers(parser),
        check_print_and_reduced_motion(all_css),
        check_no_negated_css_functions(all_css, parser.inline_styles),
        check_no_external_scripts(parser, all_css),
        check_generic_purple_gradient(all_css, parser.inline_styles),
        check_hotzone_timer(parser),
        check_active_alias(parser, all_css),
        check_archetype_rhythm(parser),
        check_ai_look(raw_html, all_css, parser.inline_styles),
    ]

    passed = all(r.status != "FAIL" for r in results)
    return passed, results


def format_report(path: Path, passed: bool, results: List[CheckResult]) -> str:
    """Format a human-readable validation report for one file."""
    lines = [f"=== {path} ==="]
    for r in results:
        prefix = f"[{r.status:<4}]"
        idx = f"{r.check_id}." if r.check_id > 0 else "-"
        lines.append(f"  {prefix} {idx} {r.name}: {r.detail}")

    pass_cnt = sum(1 for r in results if r.status == "PASS")
    warn_cnt = sum(1 for r in results if r.status == "WARN")
    fail_cnt = sum(1 for r in results if r.status == "FAIL")
    verdict = "PASS" if passed else "FAIL"
    lines.append(f"Result: {verdict} (PASS: {pass_cnt}, WARN: {warn_cnt}, FAIL: {fail_cnt})")
    return "\n".join(lines)


# --- 正本コピーの同期（テンプレート・デモが対象） ---------------------------------

SKILL_ROOT = Path(__file__).resolve().parent.parent
# (名前, 正本のパス, 開始マーカー, 終了マーカー)
EMBEDDED_COPIES: Tuple[Tuple[str, Path, str, str], ...] = (
    ("viewport-base.css", SKILL_ROOT / "references" / "viewport-base.css",
     "▼ references/viewport-base.css の完全コピー", "▲ viewport-base.css ここまで ▲"),
    ("spotlight-controller.js", SKILL_ROOT / "templates" / "spotlight-controller.js",
     "▼ templates/spotlight-controller.js の完全コピー", "▲ spotlight-controller.js ここまで ▲"),
)
EMBED_INDENT = "    "


def indent_block(text: str) -> str:
    """正本を埋め込み用に4スペースずつ字下げする（空行はそのまま）。"""
    return "".join((EMBED_INDENT + line if line.strip() else line) for line in text.splitlines(True))


def sync_embedded_copies(path: Path, fix: bool) -> Tuple[bool, List[str]]:
    """埋め込みコピーが正本と一致するかを確認する。fix=True なら正本の内容で書き戻す。"""
    messages: List[str] = []
    try:
        html = path.read_text(encoding="utf-8")
    except OSError as exc:
        return False, [f"読み込みエラー: {exc}"]

    ok = True
    for name, source_path, start_marker, end_marker in EMBEDDED_COPIES:
        try:
            source = source_path.read_text(encoding="utf-8").rstrip() + "\n"
        except OSError as exc:
            return False, [f"正本を読み込めません: {source_path} ({exc})"]
        start_idx = html.find(start_marker)
        end_idx = html.find(end_marker)
        if start_idx < 0 or end_idx < 0 or end_idx < start_idx:
            messages.append(f"[SKIP] {name}: 埋め込みマーカーなし（このファイルは対象外）")
            continue
        body_start = html.index("\n", start_idx) + 1
        body_end = html.rfind("\n", 0, end_idx) + 1
        current = html[body_start:body_end]
        expected = indent_block(source)
        if current == expected:
            messages.append(f"[SYNC] {name}: 正本と一致")
            continue
        if fix:
            html = html[:body_start] + expected + html[body_end:]
            messages.append(f"[FIXED] {name}: 正本の内容で更新")
        else:
            ok = False
            messages.append(f"[DIFF] {name}: 正本と不一致（--sync-fix で更新）")
    if fix:
        path.write_text(html, encoding="utf-8")
    return ok, messages


def main(argv: Optional[List[str]] = None) -> int:
    arg_parser = argparse.ArgumentParser(
        description="Validate fluorite-slides HTML decks (Python 3 stdlib only)."
    )
    arg_parser.add_argument(
        "files",
        nargs="+",
        type=Path,
        help="Path(s) to HTML slide deck file(s) to validate.",
    )
    sync_group = arg_parser.add_mutually_exclusive_group()
    sync_group.add_argument("--sync-check", action="store_true",
                            help="埋め込んだ正本コピー（CSS・JS）が正本と一致するか確認する。")
    sync_group.add_argument("--sync-fix", action="store_true",
                            help="埋め込んだ正本コピー（CSS・JS）を正本の内容で書き戻す。")
    args = arg_parser.parse_args(argv)

    if args.sync_check or args.sync_fix:
        sync_ok = True
        for file_path in args.files:
            ok, messages = sync_embedded_copies(file_path, fix=args.sync_fix)
            print(f"=== {file_path} ===")
            for message in messages:
                print(f"  {message}")
            sync_ok = sync_ok and ok
        return 0 if sync_ok else 1

    overall_pass = True
    for i, file_path in enumerate(args.files):
        if i > 0:
            print()
        passed, results = validate_file(file_path)
        print(format_report(file_path, passed, results))
        if not passed:
            overall_pass = False

    return 0 if overall_pass else 1


if __name__ == "__main__":
    sys.exit(main())
