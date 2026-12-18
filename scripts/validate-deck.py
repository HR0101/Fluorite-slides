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


# --- 13 項目目: AI っぽさ（色味・グラデーション文字・内部ラベル・小さい文字） ---
MAX_BG_SATURATION = 0.45        # 背景・面のトークンの彩度（HSV）の上限．暗い色は HLS の彩度が高く出るので HSV で測る
MAX_SPOT_SATURATION = 0.35      # スポットの光の彩度の上限
MIN_BODY_FONT_PX = 16           # スライド本文の文字サイズの下限（お手本の最小は 21px）
MAX_REPORTED_SAMPLES = 3        # 警告に例として挙げる件数
BG_TOKEN_NAMES = ("--slide-bg", "--bg-void", "--surface")
# テーマ・既定値を宣言するセレクタだけ（:root / html / [data-theme="…"]）．子孫を含むセレクタは対象外
THEME_SCOPE_PART_RE = re.compile(r"^(?::root|html)?(?:\[data-theme=[^\]]+\])?$")
CHROME_SELECTOR_RE = re.compile(r"deck-controls|edit-|nav-btn|agenda|hotzone|counter|progress|\.no\b|speaker|print", re.IGNORECASE)
DEFAULT_SLIDE_SELECTOR_RE = re.compile(r"(?:^|[\s,>])\.slide(?:\.[a-zA-Z0-9_-]+)*$")
HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
GRADIENT_TEXT_RE = re.compile(r"(?:-webkit-)?background-clip\s*:\s*text|-webkit-text-fill-color\s*:\s*transparent", re.IGNORECASE)
# 画面に出る内部ラベル: 「cobalt-blueprint / architect / arch-grid」や「25 / LINE TREND TRACE」
INTERNAL_KEBAB_LABEL_RE = re.compile(r">\s*[a-z][a-z0-9]*(?:-[a-z0-9]+)+ / [a-z0-9][a-z0-9\- ]*(?: / [a-z0-9\-]+)*\s*<")
NUMBERED_CAPS_LABEL_RE = re.compile(r">\s*\d{1,2}(?:-[A-Z]+)? / [A-Z][A-Za-z0-9&; \-]{3,}\s*<")
SCRIPT_STYLE_RE = re.compile(r"<(script|style)\b.*?</\1>", re.IGNORECASE | re.DOTALL)
VIOLET_HUE_RANGE = (250.0, 330.0)  # 紫〜マゼンタの色相（度）
VIOLET_MIN_SATURATION = 0.5


def hex_to_hsv(raw: str) -> Tuple[float, float, float]:
    """#rgb / #rrggbb を (色相[度], 彩度, 明度) へ変換する。"""
    digits = raw if len(raw) == 6 else "".join(c * 2 for c in raw)
    r, g, b = (int(digits[i : i + 2], 16) / 255 for i in (0, 2, 4))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360.0, s, v


def is_theme_scope(selector: str) -> bool:
    """セレクタが :root / html / [data-theme="…"]（カンマ区切り可）だけで構成されているか。"""
    parts = [p.strip() for p in selector.split(",")]
    return all(p and THEME_SCOPE_PART_RE.match(p) for p in parts)


def check_ai_look(raw_html: str, all_css: str) -> CheckResult:
    """Check 13: 背景の色味・紫系グラデーション・グラデーション文字・内部ラベル・小さい文字を警告する（常に WARN どまり）。"""
    name = "AI っぽさ（色味・ラベル・文字）"
    problems: List[str] = []
    rules = extract_css_rules_outside_print(all_css)

    # 背景・面のトークン: [data-theme] は定義ごとに確認し，:root / html / .slide は後に書かれた値が有効なので最後の宣言で判定する
    tinted: List[str] = []
    last_default: Dict[str, Tuple[str, str]] = {}
    for selector, body in rules:
        sel = selector.strip()
        is_theme_block = "[data-theme" in sel and is_theme_scope(sel)
        if not (is_theme_block or is_theme_scope(sel) or DEFAULT_SLIDE_SELECTOR_RE.search(sel)):
            continue
        for token in BG_TOKEN_NAMES:
            for m in re.finditer(r"(%s)\s*:\s*([^;]+);" % re.escape(token), body):
                hm = HEX_COLOR_RE.search(m.group(2))
                if not hm:
                    continue
                if is_theme_block:
                    if hex_to_hsv(hm.group(1))[1] > MAX_BG_SATURATION:
                        tinted.append(f"{sel[:30]} {token}")
                else:
                    last_default[token] = (sel, hm.group(1))
        sm = re.search(r"--spot-rgb\s*:\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", body)
        if sm and (is_theme_block or is_theme_scope(sel)):
            r, g, b = (int(v) / 255 for v in sm.groups())
            if colorsys.rgb_to_hsv(r, g, b)[1] > MAX_SPOT_SATURATION:
                tinted.append(f"{sel[:30]} --spot-rgb")
    for token, (sel, hexc) in last_default.items():
        if hex_to_hsv(hexc)[1] > MAX_BG_SATURATION:
            tinted.append(f"{sel[:30]} {token}")
    if tinted:
        problems.append(f"背景・面・光に色味がある（{', '.join(tinted[:MAX_REPORTED_SAMPLES])}{' ほか' if len(tinted) > MAX_REPORTED_SAMPLES else ''}）")

    if GRADIENT_TEXT_RE.search(all_css):
        problems.append("グラデーション文字（background-clip: text）がある")

    for gm in GRADIENT_BLOCK_RE.finditer(all_css):
        hit = False
        for hm in HEX_COLOR_RE.finditer(gm.group(0)):
            h, sat, _v = hex_to_hsv(hm.group(1))
            if VIOLET_HUE_RANGE[0] <= h <= VIOLET_HUE_RANGE[1] and sat >= VIOLET_MIN_SATURATION:
                hit = True
        if hit:
            problems.append("紫〜マゼンタ系のグラデーションがある")
            break

    visible = SCRIPT_STYLE_RE.sub("", raw_html)
    labels = INTERNAL_KEBAB_LABEL_RE.findall(visible) + NUMBERED_CAPS_LABEL_RE.findall(visible)
    if labels:
        sample = "、".join(x.strip("> <")[:36] for x in labels[:MAX_REPORTED_SAMPLES])
        problems.append(f"画面にテーマ名・型名・番号付き英語見出しが出ている（{len(labels)} 件: {sample}）")

    small: List[str] = []
    for selector, body in rules:
        if CHROME_SELECTOR_RE.search(selector):
            continue
        for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", body):
            if float(m.group(1)) < MIN_BODY_FONT_PX:
                small.append(f"{selector.strip().splitlines()[-1][:28]} {m.group(1)}px")
    if small:
        problems.append(f"{MIN_BODY_FONT_PX}px 未満の文字がある（{len(small)} 件: {', '.join(small[:MAX_REPORTED_SAMPLES])}）")

    if problems:
        return CheckResult(13, name, "WARN", "；".join(problems) + "（無彩色の黒・光は白・強調色は 1 色・画面に出す文字は実際の資料の言葉だけ。SKILL.md Phase 3）")
    return CheckResult(13, name, "PASS", "背景は無彩色，内部ラベル・グラデーション文字・小さすぎる文字なし")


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
        check_ai_look(raw_html, all_css),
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
