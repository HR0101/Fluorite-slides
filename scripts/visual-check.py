#!/usr/bin/env python3
"""
Fluorite Slides — 実レンダリング視覚検証スクリプト (visual-check.py)

Headless Chrome (CDP) で 1920x1080 固定ステージを描画し、静的検証では検出できない
以下のレイアウト崩れ・はみ出し・干渉を自動検査します。

検証項目:
  1. ステージ端はみ出し（1920x1080 の枠外へ文字が出ている）
  2. コンテナ／図形・カード枠からのはみ出し・切り欠き（overflow: hidden の隠れ切れ含む）
  3. ドーナツ／円リング内径への文字干渉（SVG <circle> の内側余白不足）
  4. テキスト同士の重なり・衝突
  5. 数値＋単位の意図しない途中改行（例: "99.4%" や "4.8万件" の 2 行割れ）

必要環境:
  - Python 3.9+（標準ライブラリのみ。コンタクトシート生成 --sheet 使用時のみ Pillow）
  - Google Chrome / Chromium / Microsoft Edge

使用例:
  python3 scripts/visual-check.py examples/fluorite-patterns-showcase.html
  python3 scripts/visual-check.py path/to/deck.html --sheet check-sheet.png
  python3 scripts/visual-check.py path/to/deck.html --strict
"""

from __future__ import annotations

import argparse
import importlib.util
import io
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

# scripts/export-pptx.py の純標準ライブラリ CDP クライアントを再利用
def _load_cdp_module() -> Any:
    export_script = Path(__file__).resolve().parent / "export-pptx.py"
    spec = importlib.util.spec_from_file_location("_fluorite_export_pptx", export_script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"CDP 基盤が見つかりません: {export_script}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_fluorite_export_pptx"] = mod
    spec.loader.exec_module(mod)
    return mod


JS_CHECK_SLIDE_LAYOUT = r"""
((slideIndex) => {
  const slides = Array.from(document.querySelectorAll('section.slide'));
  const slideEl = slides[slideIndex];
  if (!slideEl) return { error: 'Slide not found: ' + slideIndex };

  const issues = [];
  const STAGE_W = 1920;
  const STAGE_H = 1080;

  function isHidden(el) {
    if (!el || el.nodeType !== 1) return true;
    if (el.closest('script, style, noscript, template, .deck-controls, .edit-toggle, .edit-hotzone, .speaker-notes, [data-speaker-notes]')) {
      return true;
    }
    let cur = el;
    while (cur && cur !== slideEl.parentElement) {
      const cs = getComputedStyle(cur);
      if (cs.display === 'none' || cs.visibility === 'hidden') return true;
      if (parseFloat(cs.opacity) < 0.05) return true;
      cur = cur.parentElement;
    }
    return false;
  }

  function has3DTransform(el) {
    let cur = el;
    while (cur && cur !== slideEl) {
      const tr = getComputedStyle(cur).transform;
      if (tr && tr.startsWith('matrix3d(')) return true;
      cur = cur.parentElement;
    }
    return false;
  }

  function shortLabel(el) {
    const cls = typeof el.className === 'string' && el.className.trim()
      ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.')
      : '';
    const txt = (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 28);
    return `<${el.tagName.toLowerCase()}${cls}> "${txt}"`;
  }

  function hasVisualFrame(el) {
    const cs = getComputedStyle(el);
    const bg = cs.backgroundColor;
    const hasBg = bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
    const hasBorder = (parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== 'none')
      || (parseFloat(cs.borderLeftWidth) > 0 && cs.borderLeftStyle !== 'none')
      || (parseFloat(cs.borderRightWidth) > 0 && cs.borderRightStyle !== 'none')
      || (parseFloat(cs.borderBottomWidth) > 0 && cs.borderBottomStyle !== 'none');
    const hasShadow = cs.boxShadow && cs.boxShadow !== 'none';
    return hasBg || hasBorder || hasShadow;
  }

  // 1. テキストノードの描画矩形を収集
  const textLeaves = [];
  const walker = document.createTreeWalker(slideEl, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const raw = (node.nodeValue || '').replace(/\s+/g, ' ').trim();
    if (!raw) continue;
    const parentEl = node.parentElement;
    if (!parentEl || isHidden(parentEl)) continue;
    if (parentEl.closest('svg')) continue; // SVG テキストは別途扱い
    if (has3DTransform(parentEl)) continue; // 3D 傾きモック内部は除外

    const range = document.createRange();
    range.selectNodeContents(node);
    const rects = Array.from(range.getClientRects()).filter((r) => r.width > 1 && r.height > 1);
    if (!rects.length) continue;

    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const r of rects) {
      minX = Math.min(minX, r.left);
      minY = Math.min(minY, r.top);
      maxX = Math.max(maxX, r.right);
      maxY = Math.max(maxY, r.bottom);
    }
    const cs = getComputedStyle(parentEl);
    const fs = parseFloat(cs.fontSize) || 20;

    // 視覚的な行数をカウント
    const lineTops = [];
    for (const r of rects) {
      if (!lineTops.some((t) => Math.abs(t - r.top) < fs * 0.45)) {
        lineTops.push(r.top);
      }
    }

    textLeaves.push({
      el: parentEl,
      text: raw,
      left: minX,
      top: minY,
      right: maxX,
      bottom: maxY,
      width: maxX - minX,
      height: maxY - minY,
      fontSize: fs,
      lines: lineTops.length,
    });
  }

  // Check A: ステージ端はみ出し & セーフエリア違反
  for (const item of textLeaves) {
    if (item.left < -1 || item.top < -1 || item.right > STAGE_W + 1 || item.bottom > STAGE_H + 1) {
      issues.push({
        severity: 'FAIL',
        code: 'STAGE_CLIP',
        message: `ステージ外はみ出し: ${shortLabel(item.el)} (${Math.round(item.left)},${Math.round(item.top)} - ${Math.round(item.right)},${Math.round(item.bottom)})`,
        box: [item.left, item.top, item.right, item.bottom],
      });
    } else if (!item.el.closest('.agenda, .no') && (item.left < 36 || item.right > STAGE_W - 36 || item.bottom > STAGE_H - 18)) {
      issues.push({
        severity: 'WARN',
        code: 'SAFE_MARGIN',
        message: `ステージ端に近すぎる配置: ${shortLabel(item.el)}`,
        box: [item.left, item.top, item.right, item.bottom],
      });
    }
  }

  // Check B: overflow: hidden / clip コンテナ内の文字切れ & 枠外飛び出し
  const checkedScrollEls = new Set();
  for (const item of textLeaves) {
    let cur = item.el;
    while (cur && cur !== slideEl) {
      const cs = getComputedStyle(cur);
      const ovX = cs.overflowX;
      const ovY = cs.overflowY;
      const clipsX = ovX === 'hidden' || ovX === 'clip';
      const clipsY = ovY === 'hidden' || ovY === 'clip';

      if ((clipsX || clipsY) && !checkedScrollEls.has(cur)) {
        checkedScrollEls.add(cur);
        const curRect = cur.getBoundingClientRect();
        if (curRect.width > 4 && curRect.height > 4) {
          if (clipsX && cur.scrollWidth > cur.clientWidth + 4) {
            issues.push({
              severity: 'FAIL',
              code: 'OVERFLOW_X',
              message: `横方向のはみ出し切り欠き (scrollW=${cur.scrollWidth} > clientW=${cur.clientWidth}): ${shortLabel(cur)}`,
              box: [curRect.left, curRect.top, curRect.right, curRect.bottom],
            });
          }
          if (clipsY && cur.scrollHeight > cur.clientHeight + 4) {
            issues.push({
              severity: 'FAIL',
              code: 'OVERFLOW_Y',
              message: `縦方向のはみ出し切り欠き (scrollH=${cur.scrollHeight} > clientH=${cur.clientHeight}): ${shortLabel(cur)}`,
              box: [curRect.left, curRect.top, curRect.right, curRect.bottom],
            });
          }
        }
      }

      // 視覚枠を持つ直近コンテナからのテキストはみ出しチェック
      if (hasVisualFrame(cur)) {
        const box = cur.getBoundingClientRect();
        if (box.width > 12 && box.height > 12) {
          const tol = 3.5;
          if (
            item.left < box.left - tol ||
            item.right > box.right + tol ||
            item.top < box.top - tol ||
            item.bottom > box.bottom + tol
          ) {
            // 親が position: relative で装飾バーだけの場合（例: border-left のみ）は除外
            const hasBg = cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent';
            const hasFullBorder = parseFloat(cs.borderTopWidth) > 0 && parseFloat(cs.borderBottomWidth) > 0 && parseFloat(cs.borderLeftWidth) > 0 && parseFloat(cs.borderRightWidth) > 0;
            const hasBoxShadowBorder = cs.boxShadow && cs.boxShadow !== 'none';
            if (hasBg || hasFullBorder || hasBoxShadowBorder) {
              issues.push({
                severity: 'FAIL',
                code: 'BOX_ESCAPE',
                message: `枠・図形の外へテキストがはみ出し: ${shortLabel(item.el)} が ${shortLabel(cur)} を超過`,
                box: [item.left, item.top, item.right, item.bottom],
              });
            }
          }
        }
        break; // 直近の視覚枠だけチェック
      }
      cur = cur.parentElement;
    }
  }

  // Check C: ドーナツ / 円リング内の文字と円弧ストロークの干渉チェック
  slideEl.querySelectorAll('svg').forEach((svg) => {
    if (isHidden(svg)) return;
    const circles = Array.from(svg.querySelectorAll('circle'));
    if (!circles.length) return;
    const svgRect = svg.getBoundingClientRect();
    if (svgRect.width < 80 || svgRect.height < 80) return;

    const vb = (svg.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
    const vbW = vb.length === 4 && vb[2] > 0 ? vb[2] : svgRect.width;
    const scale = svgRect.width / vbW;

    // もっとも大きなリング円弧を対象にする
    let ring = null;
    for (const c of circles) {
      const cs = getComputedStyle(c);
      if (cs.fill !== 'none') continue;
      const r = parseFloat(c.getAttribute('r') || '0');
      const sw = parseFloat(cs.strokeWidth) || parseFloat(c.getAttribute('stroke-width') || '0');
      if (r >= 40 && sw >= 4) {
        const cx = parseFloat(c.getAttribute('cx') || '0') * scale + svgRect.left;
        const cy = parseFloat(c.getAttribute('cy') || '0') * scale + svgRect.top;
        const innerR = (r - sw / 2) * scale;
        if (!ring || innerR > ring.innerR) {
          ring = { cx, cy, innerR };
        }
      }
    }
    if (!ring) return;

    // このリング中央領域に置かれているテキスト群の和集合矩形が内径に干渉していないか検証
    const insideItems = textLeaves.filter((t) => {
      const tcx = (t.left + t.right) / 2;
      const tcy = (t.top + t.bottom) / 2;
      return Math.hypot(tcx - ring.cx, tcy - ring.cy) < ring.innerR * 0.7;
    });
    if (!insideItems.length) return;

    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const t of insideItems) {
      minX = Math.min(minX, t.left);
      minY = Math.min(minY, t.top);
      maxX = Math.max(maxX, t.right);
      maxY = Math.max(maxY, t.bottom);
    }
    const corners = [
      [minX, minY],
      [maxX, minY],
      [minX, maxY],
      [maxX, maxY],
    ];
    const maxDist = Math.max(...corners.map(([px, py]) => Math.hypot(px - ring.cx, py - ring.cy)));
    // 内径に対して 2px 以上マージンがなければ接触・はみ出しとみなす
    if (maxDist > ring.innerR - 2) {
      const label = insideItems.map((t) => t.text).join('');
      issues.push({
        severity: 'FAIL',
        code: 'RING_COLLISION',
        message: `円リング内径に文字が接触・はみ出し ("${label}": 角距離 ${Math.round(maxDist)}px > 内径 ${Math.round(ring.innerR)}px)`,
        box: [minX, minY, maxX, maxY],
      });
    }
  });

  // Check D: テキスト同士の重なり・衝突チェック
  for (let i = 0; i < textLeaves.length; i++) {
    const a = textLeaves[i];
    for (let j = i + 1; j < textLeaves.length; j++) {
      const b = textLeaves[j];
      if (a.el === b.el || a.el.contains(b.el) || b.el.contains(a.el)) continue;
      // 同一親ブロック内のインライン兄弟（例: <span>94</span><small>%</small>）は除外
      if (a.el.parentElement === b.el.parentElement) {
        const csA = getComputedStyle(a.el);
        const csB = getComputedStyle(b.el);
        if (csA.display.startsWith('inline') && csB.display.startsWith('inline')) continue;
      }
      const iw = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const ih = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (iw > 5 && ih > 5) {
        const interArea = iw * ih;
        const minArea = Math.min(a.width * a.height, b.width * b.height);
        if (minArea > 0 && interArea / minArea > 0.18) {
          issues.push({
            severity: 'FAIL',
            code: 'TEXT_OVERLAP',
            message: `テキスト衝突: ${shortLabel(a.el)} と ${shortLabel(b.el)} が重なっています`,
            box: [
              Math.max(a.left, b.left),
              Math.max(a.top, b.top),
              Math.min(a.right, b.right),
              Math.min(a.bottom, b.bottom),
            ],
          });
        }
      }
    }
  }

  // Check E: 数値＋単位の意図しない 2 行割れチェック
  const NUMERIC_RE = /^[+\-−約月年\s]*\d[\d,.\s〜~-]*[%％件時間分日円万億倍xXhHsSsmMkK]+$/;
  for (const item of textLeaves) {
    const isCount = item.el.hasAttribute('data-count-to') || item.el.closest('[data-count-to]');
    if ((isCount || NUMERIC_RE.test(item.text)) && item.lines > 1) {
      issues.push({
        severity: 'WARN',
        code: 'NUMERIC_WRAP',
        message: `数値塊が ${item.lines} 行に折り返されています (white-space: nowrap 推奨): ${shortLabel(item.el)}`,
        box: [item.left, item.top, item.right, item.bottom],
      });
    }
  }

  const headingEl = slideEl.querySelector('h1, h2, .ce-title, .cd-headline');
  const title = headingEl ? headingEl.textContent.replace(/\s+/g, ' ').trim() : `Slide ${slideIndex + 1}`;

  return {
    slideIndex: slideIndex + 1,
    title,
    textCount: textLeaves.length,
    issues,
  };
})
"""


def build_contact_sheet(
    screenshots: Sequence[Dict[str, Any]],
    sheet_path: Path,
) -> None:
    """全スライドのレビュー用コンタクトシート画像を生成（検出箇所に赤枠を描画）。"""
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise RuntimeError("--sheet 生成には Pillow (`pip install pillow`) が必要です。") from exc

    if not screenshots:
        return

    cols = 2
    rows = math.ceil(len(screenshots) / cols)
    tile_w, tile_h = 800, 450
    gap = 20
    pad = 24
    canvas_w = pad * 2 + cols * tile_w + (cols - 1) * gap
    canvas_h = pad * 2 + rows * tile_h + (rows - 1) * gap

    sheet = Image.new("RGB", (canvas_w, canvas_h), (6, 7, 10))
    draw = ImageDraw.Draw(sheet)

    sx = tile_w / 1920.0
    sy = tile_h / 1080.0

    for idx, entry in enumerate(screenshots):
        col = idx % cols
        row = idx // cols
        ox = pad + col * (tile_w + gap)
        oy = pad + row * (tile_h + gap)

        im = Image.open(io.BytesIO(entry["png"])).convert("RGB")
        resized = im.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet.paste(resized, (ox, oy))

        has_fail = any(i["severity"] == "FAIL" for i in entry["issues"])
        border_color = (239, 68, 68) if has_fail else (46, 54, 68)
        draw.rectangle([ox, oy, ox + tile_w - 1, oy + tile_h - 1], outline=border_color, width=2 if has_fail else 1)

        for iss in entry["issues"]:
            box = iss.get("box")
            if box and len(box) == 4:
                x1 = ox + max(0, int(box[0] * sx))
                y1 = oy + max(0, int(box[1] * sy))
                x2 = ox + min(tile_w - 1, int(box[2] * sx))
                y2 = oy + min(tile_h - 1, int(box[3] * sy))
                color = (239, 68, 68) if iss["severity"] == "FAIL" else (250, 204, 21)
                draw.rectangle([x1, y1, max(x1 + 2, x2), max(y1 + 2, y2)], outline=color, width=2)

    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(sheet_path), optimize=True)


def check_deck_visual(
    input_html: Path,
    *,
    strict: bool = False,
    sheet_path: Optional[Path] = None,
    chrome_path: Optional[str] = None,
) -> Dict[str, Any]:
    """指定 HTML デッキを Headless Chrome で全スライド実寸検証する。"""
    ep = _load_cdp_module()
    html_abs = input_html.resolve()
    if not html_abs.is_file():
        raise FileNotFoundError(f"入力 HTML が見つかりません: {html_abs}")

    chrome_bin = ep.find_chrome_binary(chrome_path)
    results: List[Dict[str, Any]] = []
    screenshots: List[Dict[str, Any]] = []

    with ep.CDPClient(chrome_bin) as cdp:
        cdp.send(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1920, "height": 1080, "deviceScaleFactor": 1, "mobile": False},
        )
        cdp.send("Page.navigate", {"url": html_abs.as_uri()})

        deadline = time.time() + 20.0
        while time.time() < deadline:
            ready = cdp.evaluate(
                "document.readyState === 'complete' && document.querySelectorAll('section.slide').length > 0"
            )
            if ready:
                break
            time.sleep(0.1)
        cdp.evaluate("document.fonts ? document.fonts.ready.then(() => true) : true")
        time.sleep(0.15)

        deck_info = cdp.evaluate(ep.JS_INIT_EXPORT_ENV)
        total = int(deck_info["totalSlides"])
        if total == 0:
            raise RuntimeError("section.slide が 1 枚も見つかりません。")

        for idx in range(total):
            cdp.evaluate(ep.js_activate_state(idx, None))
            time.sleep(0.05)
            report = cdp.evaluate(f"({JS_CHECK_SLIDE_LAYOUT})({idx})")
            results.append(report)
            if sheet_path is not None:
                png_bytes = cdp.capture_png()
                screenshots.append({"png": png_bytes, "issues": report.get("issues", [])})

    if sheet_path is not None and screenshots:
        build_contact_sheet(screenshots, sheet_path)

    fail_count = sum(
        1 for r in results for i in r.get("issues", []) if i["severity"] == "FAIL"
    )
    warn_count = sum(
        1 for r in results for i in r.get("issues", []) if i["severity"] == "WARN"
    )
    passed = (fail_count == 0) and (not strict or warn_count == 0)

    return {
        "file": str(html_abs),
        "slides": len(results),
        "fails": fail_count,
        "warns": warn_count,
        "passed": passed,
        "details": results,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fluorite Slides の実レンダリングはみ出し・重なり・リング干渉を自動検査します。"
    )
    parser.add_argument("files", nargs="+", type=Path, help="検証対象の HTML ファイル")
    parser.add_argument(
        "--strict", action="store_true",
        help="WARN も失敗扱い（終了コード 1）にする",
    )
    parser.add_argument(
        "--sheet", type=Path, default=None,
        help="単一ファイル検証時に全スライド確認用コンタクトシート PNG を出力するパス",
    )
    parser.add_argument("--chrome", type=str, default=None, help="Chrome 実行ファイルの明示パス")
    parser.add_argument("--json", action="store_true", help="結果を JSON で出力する")
    args = parser.parse_args(argv)

    all_passed = True
    reports: List[Dict[str, Any]] = []

    for idx, fpath in enumerate(args.files):
        sheet = args.sheet if (args.sheet and len(args.files) == 1) else None
        try:
            rep = check_deck_visual(
                fpath,
                strict=args.strict,
                sheet_path=sheet,
                chrome_path=args.chrome,
            )
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write(f"[ERROR] {fpath}: {exc}\n")
            return 1

        reports.append(rep)
        if not rep["passed"]:
            all_passed = False

        if not args.json:
            print(f"=== Visual Check: {fpath} ({rep['slides']} slides) ===")
            for slide_r in rep["details"]:
                iss = slide_r.get("issues", [])
                if not iss:
                    print(f"  [PASS] Slide {slide_r['slideIndex']:02d}: {slide_r['title'][:46]} (text={slide_r['textCount']})")
                else:
                    print(f"  [ISSUE] Slide {slide_r['slideIndex']:02d}: {slide_r['title'][:46]}")
                    for item in iss:
                        print(f"      [{item['severity']}] {item['code']}: {item['message']}")
            status = "PASS" if rep["passed"] else "FAIL"
            print(f"Result: {status} (FAIL: {rep['fails']}, WARN: {rep['warns']})")
            if sheet:
                print(f"Contact sheet saved: {sheet}")

    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))

    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
