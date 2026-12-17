#!/usr/bin/env python3
"""
Fluorite Slides — HTML -> PowerPoint (.pptx) ハイブリッド変換スクリプト

1920x1080 固定ステージの Fluorite HTML デッキを Headless Chrome (CDP) で実寸計測し、
python-pptx で 16:9 ワイドスクリーン PowerPoint (.pptx) へ変換します。

モード:
  - hybrid (標準): 背景・光彩・グリッド・カード枠・SVG 図形を高解像度レイヤーとして保持し、
                   HTML テキストを PowerPoint の編集可能テキストボックスとして厳密座標へ配置。
  - image        : 各スライドをテキスト込みで高解像度レンダリングして全面配置（見た目 100% 一致）。

オプション:
  --steps        : スポットライトの各ステップ (Step 1..N + Overview) を連続スライドへ展開。

必要環境:
  - Python 3.9+（標準ライブラリのみ。Playwright / websocket-client 不要）
  - python-pptx (`pip install python-pptx`)
  - Google Chrome / Chromium / Microsoft Edge

使用例:
  python3 scripts/export-pptx.py examples/fluorite-patterns-showcase.html
  python3 scripts/export-pptx.py deck.html -o out.pptx --mode hybrid --steps
  python3 scripts/export-pptx.py deck.html -o out-exact.pptx --mode image --scale 2
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls
    from pptx.util import Inches, Pt
    PPTX_IMPORT_ERROR: Optional[ImportError] = None
except ImportError as exc:  # pragma: no cover
    # visual-check.py がこのファイルの CDP クライアントだけを再利用するため，
    # import 時には終了せず，.pptx を書き出す直前（requirePptx）で初めてエラーにする
    PPTX_IMPORT_ERROR = exc


def requirePptx() -> None:
    """python-pptx が無いとき，.pptx の書き出しだけを止める（CDP クライアントの再利用は妨げない）。"""
    if PPTX_IMPORT_ERROR is not None:
        raise RuntimeError("python-pptx が見つかりません。`pip install python-pptx` を実行してください。")


# 1920x1080 ステージ <-> 16:9 ワイドスクリーン PPTX (13.333333in x 7.5in = 960pt x 540pt)
STAGE_W = 1920.0
STAGE_H = 1080.0
SLIDE_W_IN = 13.333333333333334
SLIDE_H_IN = 7.5
PX_TO_IN = SLIDE_W_IN / STAGE_W   # 1 / 144 inch per px
PX_TO_PT = 72.0 / 144.0           # 0.5 pt per px (exact 2:1 ratio)

WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


# =============================================================================
# 1. 純標準ライブラリ RFC 6455 WebSocket + Chrome DevTools Protocol クライアント
# =============================================================================

class SimpleWebSocket:
    """Chrome DevTools Protocol 専用の軽量 WebSocket クライアント（標準ライブラリ完結）。"""

    def __init__(self, ws_url: str, timeout: float = 30.0) -> None:
        match = re.match(r"^ws://([^/:]+):(\d+)(/.*)$", ws_url)
        if not match:
            raise ValueError(f"未対応の WebSocket URL です: {ws_url}")
        host, port_str, path = match.groups()
        port = int(port_str)

        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        self._buf = bytearray()

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self._sock.sendall(req.encode("ascii"))

        header_bytes = self._read_until(b"\r\n\r\n")
        header_text = header_bytes.decode("latin-1", errors="replace")
        if " 101 " not in header_text.splitlines()[0]:
            self.close()
            raise RuntimeError(f"WebSocket ハンドシェイク失敗: {header_text.splitlines()[0]}")

        expected_accept = base64.b64encode(
            hashlib.sha1((key + WS_GUID).encode("ascii")).digest()
        ).decode("ascii")
        if expected_accept not in header_text:
            self.close()
            raise RuntimeError("WebSocket Sec-WebSocket-Accept 検証失敗")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(max(65536, n - len(self._buf)))
            if not chunk:
                raise ConnectionError("WebSocket 接続が途中で閉じられました")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _read_until(self, marker: bytes) -> bytes:
        while True:
            idx = self._buf.find(marker)
            if idx != -1:
                end = idx + len(marker)
                out = bytes(self._buf[:end])
                del self._buf[:end]
                return out
            chunk = self._sock.recv(4096)
            if not chunk:
                raise ConnectionError("WebSocket ハンドシェイク中に接続が閉じられました")
            self._buf.extend(chunk)

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode("utf-8"))

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        first_byte = 0x80 | (opcode & 0x0F)
        length = len(payload)
        mask_key = os.urandom(4)

        header = bytearray([first_byte])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask_key)

        masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def recv_text(self) -> str:
        fragments: List[bytes] = []
        while True:
            head = self._read_exact(2)
            fin = bool(head[0] & 0x80)
            opcode = head[0] & 0x0F
            masked = bool(head[1] & 0x80)
            length = head[1] & 0x7F

            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]

            mask_key = self._read_exact(4) if masked else None
            payload = self._read_exact(length)
            if mask_key is not None:
                payload = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))

            if opcode == 0x8:  # Close
                raise ConnectionError("Chrome 側が WebSocket を閉じました")
            if opcode == 0x9:  # Ping -> Pong
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:  # Pong
                continue
            if opcode in (0x1, 0x2, 0x0):
                fragments.append(payload)
                if fin:
                    return b"".join(fragments).decode("utf-8")

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass


class CDPClient:
    """Headless Chrome の起動・CDP コマンド実行・安全な終了を管理する。"""

    def __init__(self, chrome_path: str, timeout: float = 30.0) -> None:
        self.chrome_path = chrome_path
        self.timeout = timeout
        self._proc: Optional[subprocess.Popen[bytes]] = None
        self._user_data_dir: Optional[str] = None
        self._ws: Optional[SimpleWebSocket] = None
        self._msg_id = 0

    @staticmethod
    def _find_free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            return int(s.getsockname()[1])

    def __enter__(self) -> "CDPClient":
        port = self._find_free_port()
        self._user_data_dir = tempfile.mkdtemp(prefix="fluorite-cdp-")
        cmd = [
            self.chrome_path,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-extensions",
            "--disable-background-networking",
            "--disable-sync",
            "--metrics-recording-only",
            "--no-first-run",
            "--hide-scrollbars",
            "--mute-audio",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={self._user_data_dir}",
            "--window-size=1920,1080",
            "about:blank",
        ]
        self._proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        ws_url = self._wait_for_page_ws(port, deadline=time.time() + self.timeout)
        self._ws = SimpleWebSocket(ws_url, timeout=self.timeout)
        self.send("Page.enable")
        self.send("Runtime.enable")
        return self

    def _wait_for_page_ws(self, port: int, deadline: float) -> str:
        url = f"http://127.0.0.1:{port}/json/list"
        last_err: Optional[Exception] = None
        while time.time() < deadline:
            if self._proc and self._proc.poll() is not None:
                raise RuntimeError(
                    f"Chrome が起動直後に終了しました (code={self._proc.returncode})"
                )
            try:
                with urllib.request.urlopen(url, timeout=1.5) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return str(t["webSocketDebuggerUrl"])
            except Exception as exc:  # noqa: BLE001
                last_err = exc
            time.sleep(0.1)
        raise TimeoutError(f"Chrome CDP ポート {port} の応答待ちがタイムアウトしました: {last_err}")

    def send(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if self._ws is None:
            raise RuntimeError("CDPClient が未接続です")
        self._msg_id += 1
        req_id = self._msg_id
        payload: Dict[str, Any] = {"id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        self._ws.send_text(json.dumps(payload))

        while True:
            raw = self._ws.recv_text()
            msg = json.loads(raw)
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} エラー: {msg['error']}")
                return msg.get("result", {})

    def evaluate(self, expression: str) -> Any:
        result = self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": True,
            },
        )
        if "exceptionDetails" in result:
            detail = result["exceptionDetails"]
            desc = detail.get("exception", {}).get("description") or detail.get("text")
            raise RuntimeError(f"ページ内 JS 評価エラー: {desc}")
        return result.get("result", {}).get("value")

    def capture_png(self) -> bytes:
        res = self.send(
            "Page.captureScreenshot",
            {
                "format": "png",
                "fromSurface": True,
                "clip": {
                    "x": 0,
                    "y": 0,
                    "width": STAGE_W,
                    "height": STAGE_H,
                    "scale": 1,
                },
            },
        )
        return base64.b64decode(res["data"])

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self._ws is not None:
            self._ws.close()
            self._ws = None
        if self._proc is not None:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=4)
            except Exception:  # noqa: BLE001
                try:
                    self._proc.kill()
                except Exception:  # noqa: BLE001
                    pass
            self._proc = None
        if self._user_data_dir:
            shutil.rmtree(self._user_data_dir, ignore_errors=True)
            self._user_data_dir = None


# =============================================================================
# 2. Chrome 検出・色合成・フォントマッピング・スライド範囲解析ユーティリティ
# =============================================================================

def find_chrome_binary(explicit_path: Optional[str] = None) -> str:
    """OS ごとの一般的な配置先から Chrome / Chromium / Edge バイナリを検出する。"""
    candidates: List[str] = []
    if explicit_path:
        candidates.append(explicit_path)
    env_path = os.environ.get("CHROME_PATH")
    if env_path:
        candidates.append(env_path)

    if sys.platform == "darwin":
        candidates.extend([
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        ])
    elif sys.platform.startswith("linux"):
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(name)
            if found:
                candidates.append(found)
    elif sys.platform == "win32":
        candidates.extend([
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        ])

    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path

    raise FileNotFoundError(
        "Chrome / Chromium バイナリが見つかりません。--chrome または環境変数 CHROME_PATH で指定してください。"
    )


def parse_slide_selection(spec: Optional[str], total_slides: int) -> List[int]:
    """'1,3-5' のような 1 始まりスライド指定を 0 始まりインデックス配列へ変換する。"""
    if not spec or not spec.strip():
        return list(range(total_slides))

    selected: List[int] = []
    seen = set()
    for raw_token in spec.split(","):
        token = raw_token.strip()
        if not token:
            continue
        m_range = re.match(r"^(\d+)\s*-\s*(\d+)$", token)
        if m_range:
            a, b = int(m_range.group(1)), int(m_range.group(2))
            lo, hi = min(a, b), max(a, b)
            for num in range(lo, hi + 1):
                idx = num - 1
                if 0 <= idx < total_slides and idx not in seen:
                    seen.add(idx)
                    selected.append(idx)
            continue
        m_num = re.match(r"^(\d+)$", token)
        if m_num:
            idx = int(m_num.group(1)) - 1
            if 0 <= idx < total_slides and idx not in seen:
                seen.add(idx)
                selected.append(idx)
            continue
        raise ValueError(f"不正なスライド指定です: '{token}'")

    if not selected:
        raise ValueError(f"有効なスライドが 1 枚も選択されませんでした (全 {total_slides} 枚)")
    return selected


def parse_css_rgba(color_str: str) -> Tuple[int, int, int, float]:
    """getComputedStyle() が返す 'rgb(r, g, b)' / 'rgba(r, g, b, a)' を (r, g, b, a) へ変換する。"""
    if not color_str:
        return (247, 248, 248, 1.0)
    m = re.match(
        r"rgba?\(\s*([\d.]+)\s*[,\s]\s*([\d.]+)\s*[,\s]\s*([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)",
        color_str.strip(),
        re.IGNORECASE,
    )
    if not m:
        return (247, 248, 248, 1.0)
    r = max(0, min(255, int(round(float(m.group(1))))))
    g = max(0, min(255, int(round(float(m.group(2))))))
    b = max(0, min(255, int(round(float(m.group(3))))))
    raw_a = m.group(4)
    if raw_a is None:
        a = 1.0
    elif raw_a.endswith("%"):
        a = max(0.0, min(1.0, float(raw_a[:-1]) / 100.0))
    else:
        a = max(0.0, min(1.0, float(raw_a)))
    return (r, g, b, a)


def composite_rgb(
    fg_rgba: Tuple[int, int, int, float],
    bg_rgb: Tuple[int, int, int],
    extra_opacity: float = 1.0,
) -> Tuple[int, int, int]:
    """前景色（アルファ＋継承 opacity 込み）をスライド背景色へアルファ合成した RGB を返す。"""
    r, g, b, a = fg_rgba
    eff_a = max(0.0, min(1.0, a * extra_opacity))
    br, bg, bb = bg_rgb
    out_r = int(round(r * eff_a + br * (1.0 - eff_a)))
    out_g = int(round(g * eff_a + bg * (1.0 - eff_a)))
    out_b = int(round(b * eff_a + bb * (1.0 - eff_a)))
    return (
        max(0, min(255, out_r)),
        max(0, min(255, out_g)),
        max(0, min(255, out_b)),
    )


def resolve_pptx_font_name(font_family_css: str) -> str:
    """CSS font-family 宣言から PowerPoint 用に最も適したフォント名を決定する。"""
    if not font_family_css:
        return "Hiragino Sans" if sys.platform == "darwin" else "Yu Gothic"

    parts = [p.strip().strip("'\"") for p in font_family_css.split(",") if p.strip()]
    lower_all = " ".join(parts).lower()

    is_mono = any(k in lower_all for k in ("mono", "jetbrains", "consolas", "menlo", "courier", "sfmono"))
    is_serif = any(k in lower_all for k in ("mincho", "serif", "georgia", "times", "shippori", "yu mincho"))

    # 環境に依存しにくい具体フォントを優先採用（Web フォント未導入時のフォールバック回避）
    if is_mono:
        for candidate in ("JetBrains Mono", "Menlo", "SF Mono", "Consolas"):
            for p in parts:
                if p.lower() == candidate.lower():
                    return p
        return "Menlo" if sys.platform == "darwin" else "Consolas"

    if is_serif:
        for p in parts:
            pl = p.lower()
            if pl in ("hiragino mincho pron", "yu mincho", "yumincho", "shippori mincho", "noto serif jp"):
                return p
        return "Hiragino Mincho ProN" if sys.platform == "darwin" else "Yu Mincho"

    for p in parts:
        pl = p.lower()
        if pl in ("noto sans jp", "hiragino kaku gothic pron", "hiragino sans", "yu gothic", "meiryo", "inter"):
            return p

    generic = {"sans-serif", "serif", "monospace", "system-ui", "ui-monospace", "ui-sans-serif"}
    for p in parts:
        if p.lower() not in generic:
            return p
    return "Hiragino Sans" if sys.platform == "darwin" else "Yu Gothic"


def px_to_pt(px: float) -> float:
    """1920x1080 ステージ上の CSS px を 16:9 PPTX (960x540pt) の pt へ変換する。"""
    return round(max(1.0, px * PX_TO_PT), 2)


# =============================================================================
# 3. ページ内 DOM 制御・計測用 JavaScript（CDP Runtime.evaluate で実行）
# =============================================================================

JS_INIT_EXPORT_ENV = r"""
(() => {
  // エクスポート専用の固定 1920x1080 オーバーライド CSS を注入
  let styleEl = document.getElementById('__fluorite_pptx_export_css');
  if (!styleEl) {
    styleEl = document.createElement('style');
    styleEl.id = '__fluorite_pptx_export_css';
    styleEl.textContent = `
      html, body {
        width: 1920px !important;
        height: 1080px !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
      }
      .deck-viewport {
        position: fixed !important;
        left: 0 !important;
        top: 0 !important;
        width: 1920px !important;
        height: 1080px !important;
        overflow: hidden !important;
      }
      #deckStage, .deck-stage {
        position: absolute !important;
        left: 0 !important;
        top: 0 !important;
        width: 1920px !important;
        height: 1080px !important;
        transform: none !important;
        transform-origin: 0 0 !important;
      }
      .deck-controls, .edit-toggle, .edit-hotzone {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
      }
      .slide, .slide *, .slide *::before, .slide *::after {
        transition: none !important;
        animation-duration: 0.001s !important;
        animation-delay: 0s !important;
      }
      /* 静止フレームで不自然に途中停止する一過性リップル・レーダーのみ抑止 */
      .slide .radar, .slide .lg-ripple {
        display: none !important;
      }
      /* テキストを背景から消す際、color / currentColor / border を壊さずグリフだけを透明化 */
      [data-pptx-extracted="1"], [data-pptx-extracted="1"] * {
        -webkit-text-fill-color: transparent !important;
        text-shadow: none !important;
      }
      [data-pptx-extracted="1"]::before,
      [data-pptx-extracted="1"]::after {
        -webkit-text-fill-color: initial !important;
      }
    `;
    document.head.appendChild(styleEl);
  }

  // スライドとステップ構成のメタ情報を収集
  const slides = Array.from(document.querySelectorAll('section.slide'));
  const deck = window.fluoriteDeck || null;
  if (deck && typeof deck.stopAutoAdvanceTimer === 'function') {
    deck.stopAutoAdvanceTimer();
  }
  if (deck && typeof deck.cancelCountAnimations === 'function') {
    deck.cancelCountAnimations();
  }

  // Speaker notes マップ (<script type="application/json" id="speaker-notes"> 対応)
  let jsonNotes = [];
  const notesScript = document.getElementById('speaker-notes');
  if (notesScript) {
    try {
      const parsed = JSON.parse(notesScript.textContent || '[]');
      if (Array.isArray(parsed)) jsonNotes = parsed;
    } catch (_) {}
  }

  const meta = slides.map((slideEl, idx) => {
    const spotMode = (slideEl.getAttribute('data-spot-mode') || 'manual').toLowerCase();
    const overviewAttr = slideEl.getAttribute('data-spot-overview');
    let hasOverview = overviewAttr === 'true';
    const items = Array.from(slideEl.querySelectorAll('.spot-item'));
    let maxStep = 0;
    if (deck && deck.slideMetaList && deck.slideMetaList[idx]) {
      maxStep = deck.slideMetaList[idx].maxItemStep || 0;
      hasOverview = Boolean(deck.slideMetaList[idx].hasOverviewStep);
    } else {
      items.forEach((el) => {
        const raw = el.getAttribute('data-spot-step') || '';
        raw.split(',').forEach((tok) => {
          const nums = tok.match(/\d+/g);
          if (nums) nums.forEach((n) => { maxStep = Math.max(maxStep, parseInt(n, 10)); });
        });
      });
    }
    const inlineNote = slideEl.getAttribute('data-notes') || '';
    const asideNoteEl = slideEl.querySelector('.speaker-notes, aside[data-speaker-notes]');
    const asideNote = asideNoteEl ? asideNoteEl.textContent.trim() : '';
    const jsonNote = typeof jsonNotes[idx] === 'string' ? jsonNotes[idx].trim() : '';
    const note = inlineNote || asideNote || jsonNote || '';

    const headingEl = slideEl.querySelector('h1, h2, .ce-title, .cd-headline');
    const title = headingEl ? headingEl.textContent.replace(/\s+/g, ' ').trim() : `Slide ${idx + 1}`;

    return {
      index: idx,
      title,
      spotMode,
      maxStep,
      hasOverview,
      itemCount: items.length,
      notes: note,
    };
  });

  return {
    title: document.title || 'Fluorite Slides',
    totalSlides: slides.length,
    slides: meta,
  };
})()
"""


def js_activate_state(slide_index: int, step: Optional[int]) -> str:
    """指定スライドを 1920x1080 実寸・静止最終状態（または指定ステップ状態）へ切り替える JS。"""
    step_js = "null" if step is None else str(int(step))
    return f"""
(() => {{
  const slideIndex = {int(slide_index)};
  const targetStep = {step_js};
  const slides = Array.from(document.querySelectorAll('section.slide'));
  const slideEl = slides[slideIndex];
  if (!slideEl) throw new Error('Slide not found: ' + slideIndex);

  // 前回の透明化マーカーをリセット
  document.querySelectorAll('[data-pptx-extracted="1"]').forEach((el) => {{
    el.removeAttribute('data-pptx-extracted');
  }});

  const deck = window.fluoriteDeck || null;
  if (deck) {{
    deck.stopAutoAdvanceTimer();
    deck.cancelCountAnimations();
    if (deck.isEditing) deck.setEditMode(false);
    // goToSlide に正確な実寸スケールを使わせる
    deck.currentScale = 1;
    deck.goToSlide(slideIndex, {{
      initialStep: targetStep === null ? 'overview' : targetStep,
      updateHash: false,
    }});
    // goToSlide がセットするステージ変換を即座に実寸 1:1 へ固定し直す
    const stage = document.getElementById('deckStage');
    if (stage) {{
      stage.style.transform = 'none';
      stage.style.transformOrigin = '0 0';
    }}
    deck.currentScale = 1;
  }}

  // 全スライドの可視状態を厳密制御
  slides.forEach((s, i) => {{
    s.classList.remove('is-prev');
    if (i === slideIndex) {{
      s.classList.add('active', 'is-active', 'visible');
      s.style.visibility = 'visible';
      s.style.opacity = '1';
      s.style.zIndex = '5';
      s.style.transform = 'none';
      s.style.clipPath = 'none';
      s.style.filter = 'none';
    }} else {{
      s.classList.remove('active', 'is-active', 'visible', 'is-overview');
      s.style.visibility = 'hidden';
      s.style.opacity = '0';
      s.style.zIndex = '0';
    }}
  }});

  const isOverview = (targetStep === null);
  if (isOverview) {{
    slideEl.classList.add('is-overview');
    slideEl.querySelectorAll('.spot-item').forEach((item) => {{
      item.classList.remove('is-dim', 'is-past');
      item.classList.add('is-lit');
    }});
    if (deck && deck.slideMetaList && deck.slideMetaList[slideIndex]) {{
      // 画面の全体表示と同じ状態（中央の広い光と安全領域）をデッキ自身に作らせる。
      // goToSlide は数値以外の initialStep を使わず 1 つ目の要素へ光を置くため，ここで上書きする
      deck.isOverviewForced = true;
      deck.currentSlideIndex = slideIndex;
      deck.applySpotlightState(deck.slideMetaList[slideIndex], deck.currentStep, {{ instantBeam: true }});
    }} else {{
      const beam = slideEl.querySelector(':scope > .spot-beam');
      if (beam) {{
        beam.style.setProperty('--bo', '0.35');
      }}
    }}
  }} else if (deck && deck.slideMetaList && deck.slideMetaList[slideIndex]) {{
    slideEl.classList.remove('is-overview');
    deck.isOverviewForced = false;
    deck.currentSlideIndex = slideIndex;
    deck.currentStep = targetStep;
    deck.applySpotlightState(deck.slideMetaList[slideIndex], targetStep);
    deck.refreshCurrentBeamPosition();
  }}

  // カウントアップ要素を最終値へ確定（未点灯ステップでも自然な最終値を保持）
  slideEl.querySelectorAll('[data-count-to]').forEach((el) => {{
    const toVal = parseFloat(el.getAttribute('data-count-to'));
    if (!Number.isFinite(toVal)) return;
    const rawTo = el.getAttribute('data-count-to') || '';
    const decAttr = el.getAttribute('data-count-decimals');
    const decimals = decAttr !== null ? parseInt(decAttr, 10) : (rawTo.includes('.') ? rawTo.split('.')[1].length : 0);
    const sep = el.getAttribute('data-count-sep') || '';
    const prefix = el.getAttribute('data-count-prefix') || '';
    const suffix = el.getAttribute('data-count-suffix') || '';
    const fixed = toVal.toFixed(Math.max(0, decimals));
    const parts = fixed.split('.');
    if (sep) {{
      parts[0] = parts[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, sep);
    }}
    el.textContent = prefix + parts.join('.') + suffix;
    el.removeAttribute('data-count-animating');
  }});

  // リビール・SVG トレース・ドーナツリング・軸線を確定状態へ固定
  slideEl.querySelectorAll('.r, .r-mask, .r-wipe, .r-focus, .r-track, .r-scale, .r-slide-x, .lit').forEach((el) => {{
    el.style.opacity = '1';
    el.style.transform = 'none';
    el.style.clipPath = 'none';
    el.style.filter = 'none';
  }});
  slideEl.querySelectorAll('.trace, .tr-path').forEach((el) => {{
    el.style.strokeDashoffset = '0';
  }});
  slideEl.querySelectorAll('.trace-area').forEach((el) => {{
    el.style.opacity = '1';
    el.style.clipPath = 'none';
  }});
  slideEl.querySelectorAll('.ring-fill').forEach((el) => {{
    const card = el.closest('.spot-item');
    const shouldFill = isOverview || !card || card.classList.contains('is-lit') || card.classList.contains('is-past');
    if (shouldFill) {{
      const pVal = getComputedStyle(el).getPropertyValue('--p').trim() || '0.75';
      const p = parseFloat(pVal);
      if (Number.isFinite(p)) {{
        el.style.strokeDashoffset = String(Math.max(0, 1 - p));
      }}
    }}
  }});
  slideEl.querySelectorAll('.ce-axis, .fn-bar, .cc-slit, .vt-rail').forEach((el) => {{
    el.style.transform = 'none';
  }});

  // レイアウト再計算を強制
  void slideEl.offsetHeight;
  return true;
}})()
"""


def js_extract_and_hide_text(slide_index: int, include_chrome: bool) -> str:
    """
    アクティブスライド内の全 HTML テキストブロックを厳密計測し、
    抽出した要素のテキストグリフだけ背景レイヤーから透明化する JS。
    """
    include_chrome_js = "true" if include_chrome else "false"
    return f"""
(() => {{
  const slideIndex = {int(slide_index)};
  const includeChrome = {include_chrome_js};
  const slides = Array.from(document.querySelectorAll('section.slide'));
  const slideEl = slides[slideIndex];
  if (!slideEl) return {{ slideBg: 'rgb(8, 9, 10)', items: [] }};

  const slideBg = getComputedStyle(slideEl).backgroundColor || 'rgb(8, 9, 10)';

  const INLINE_TAGS = new Set([
    'SPAN', 'B', 'STRONG', 'EM', 'I', 'SMALL', 'CODE', 'MARK',
    'A', 'BR', 'SUB', 'SUP', 'ABBR', 'TIME', 'U', 'S', 'DEL', 'INS', 'CITE', 'Q'
  ]);

  function isExcluded(el) {{
    if (!el || el.nodeType !== 1) return true;
    if (el.closest('svg, script, style, noscript, template')) return true;
    if (!includeChrome && el.closest('.agenda, .no')) return true;
    if (el.closest('.deck-controls, .edit-toggle, .edit-hotzone, .speaker-notes, [data-speaker-notes]')) return true;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return true;
    return false;
  }}

  function getEffectiveOpacity(el) {{
    let op = 1;
    let cur = el;
    while (cur && cur !== slideEl.parentElement) {{
      const v = parseFloat(getComputedStyle(cur).opacity);
      if (Number.isFinite(v)) op *= v;
      cur = cur.parentElement;
    }}
    return Math.max(0, Math.min(1, op));
  }}

  function hasVisualBox(el) {{
    const cs = getComputedStyle(el);
    const bg = cs.backgroundColor;
    const hasBg = bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
    const hasBorder = (parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== 'none')
      || (parseFloat(cs.borderBottomWidth) > 0 && cs.borderBottomStyle !== 'none')
      || (parseFloat(cs.borderLeftWidth) > 0 && cs.borderLeftStyle !== 'none')
      || (parseFloat(cs.borderRightWidth) > 0 && cs.borderRightStyle !== 'none');
    const hasShadow = cs.boxShadow && cs.boxShadow !== 'none';
    const isPositioned = cs.position === 'absolute' || cs.position === 'fixed';
    return hasBg || hasBorder || hasShadow || isPositioned;
  }}

  // この要素を「1 つの編集可能テキストボックス」としてまとめられるか判定
  function isTextContainer(el) {{
    if (isExcluded(el)) return false;
    if (el === slideEl) return false;
    if (el.tagName === 'BR') return false;

    let hasText = false;
    const walk = (node) => {{
      for (const child of node.childNodes) {{
        if (child.nodeType === 3) {{
          if (child.nodeValue && child.nodeValue.trim().length > 0) {{
            hasText = true;
          }}
        }} else if (child.nodeType === 1) {{
          if (isExcluded(child)) continue;
          const tag = child.tagName;
          const cs = getComputedStyle(child);
          if (tag === 'BR') continue;
          // インライン要素かつ独自ボックス装飾を持たないものだけ子ランとして包含する
          if (!INLINE_TAGS.has(tag)) return false;
          if (!cs.display.startsWith('inline')) return false;
          if (hasVisualBox(child)) return false;
          if (!walk(child)) return false;
        }}
      }}
      return true;
    }};

    const allInline = walk(el);
    return allInline && hasText;
  }}

  // 最上位のテキストコンテナ要素だけを収集（子ランを二重抽出しない）
  const containers = [];
  function collect(el) {{
    if (isExcluded(el)) return;
    if (isTextContainer(el)) {{
      containers.push(el);
      return;
    }}
    for (const child of el.children) {{
      collect(child);
    }}
  }}
  collect(slideEl);

  function applyTextTransform(str, transform) {{
    if (!transform || transform === 'none') return str;
    if (transform === 'uppercase') return str.toUpperCase();
    if (transform === 'lowercase') return str.toLowerCase();
    if (transform === 'capitalize') {{
      return str.replace(/(^|\\s)(\\S)/g, (_, s, c) => s + c.toUpperCase());
    }}
    return str;
  }}

  function extractParagraphs(containerEl) {{
    const paragraphs = [[]];
    function walkRuns(node) {{
      for (const child of node.childNodes) {{
        if (child.nodeType === 3) {{
          const raw = child.nodeValue || '';
          const cleaned = raw.replace(/[\\r\\n\\t]+/g, ' ').replace(/ {{2,}}/g, ' ');
          if (!cleaned) continue;
          const parentEl = child.parentElement || containerEl;
          const cs = getComputedStyle(parentEl);
          const text = applyTextTransform(cleaned, cs.textTransform);
          const fw = parseInt(cs.fontWeight, 10);
          const bold = Number.isFinite(fw) ? fw >= 600 : (cs.fontWeight === 'bold' || cs.fontWeight === 'bolder');
          const italic = cs.fontStyle === 'italic' || cs.fontStyle === 'oblique';
          const ls = parseFloat(cs.letterSpacing);
          paragraphs[paragraphs.length - 1].push({{
            text,
            fontFamily: cs.fontFamily,
            fontSize: parseFloat(cs.fontSize) || 24,
            bold,
            italic,
            color: cs.color,
            opacity: getEffectiveOpacity(parentEl),
            letterSpacing: Number.isFinite(ls) ? ls : 0,
          }});
        }} else if (child.nodeType === 1) {{
          if (isExcluded(child)) continue;
          if (child.tagName === 'BR') {{
            paragraphs.push([]);
          }} else {{
            walkRuns(child);
          }}
        }}
      }}
    }}
    walkRuns(containerEl);

    // 各行の先頭・末尾の余分な空白を整理
    return paragraphs
      .map((runs) => {{
        const trimmed = runs.slice();
        while (trimmed.length && !trimmed[0].text.trim()) trimmed.shift();
        while (trimmed.length && !trimmed[trimmed.length - 1].text.trim()) trimmed.pop();
        if (trimmed.length) {{
          trimmed[0] = Object.assign({{}}, trimmed[0], {{ text: trimmed[0].text.replace(/^ +/, '') }});
          const last = trimmed.length - 1;
          trimmed[last] = Object.assign({{}}, trimmed[last], {{ text: trimmed[last].text.replace(/ +$/, '') }});
        }}
        return trimmed.filter((r) => r.text.length > 0);
      }})
      .filter((runs) => runs.length > 0);
  }}

  const items = [];
  for (const el of containers) {{
    const effOpacity = getEffectiveOpacity(el);
    if (effOpacity < 0.02) continue;

    const cs = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    if (rect.width < 1 || rect.height < 1) continue;

    // パディング・枠線を除いた実テキスト領域を計算
    const padL = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.borderLeftWidth) || 0);
    const padR = (parseFloat(cs.paddingRight) || 0) + (parseFloat(cs.borderRightWidth) || 0);
    const padT = (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.borderTopWidth) || 0);
    const padB = (parseFloat(cs.paddingBottom) || 0) + (parseFloat(cs.borderBottomWidth) || 0);

    let x = rect.left + padL;
    let y = rect.top + padT;
    let w = Math.max(4, rect.width - padL - padR);
    let h = Math.max(4, rect.height - padT - padB);

    // Range からテキストの実際の描画外接矩形と行数を取得
    const range = document.createRange();
    range.selectNodeContents(el);
    const rangeRects = Array.from(range.getClientRects()).filter((r) => r.width > 0.5 && r.height > 0.5);
    const rangeBox = range.getBoundingClientRect();

    // 行数を推定（垂直位置が fontSize * 0.45 以上離れた矩形を別行とみなす）
    const baseFontSize = parseFloat(cs.fontSize) || 24;
    const lineTops = [];
    for (const rr of rangeRects) {{
      if (!lineTops.some((t) => Math.abs(t - rr.top) < baseFontSize * 0.45)) {{
        lineTops.push(rr.top);
      }}
    }}
    const visualLineCount = Math.max(1, lineTops.length);

    // flex/grid の中央揃えコンテナ（.fn-bar b や .dn-center b 等）は Range の実位置を使うと垂直ズレが出ない
    if (rangeBox.width > 0 && rangeBox.height > 0) {{
      const isFlexCenter = cs.display.includes('flex') || cs.display.includes('grid');
      if (isFlexCenter || cs.display === 'inline' || cs.display === 'inline-block') {{
        x = rangeBox.left;
        y = rangeBox.top;
        w = Math.max(w, rangeBox.width);
        h = Math.max(rangeBox.height, baseFontSize * 1.15);
      }} else {{
        // ブロック要素でもテキストが垂直中央に来るケース（例: height 固定のボタン）は rangeBox.top を採用
        if (Math.abs(rangeBox.top - y) > baseFontSize * 0.35 && rangeBox.height < h) {{
          y = rangeBox.top;
          h = Math.max(rangeBox.height, baseFontSize * 1.15);
        }}
      }}
    }}

    // ステージ外の完全見切れ要素は除外
    if (x + w < 0 || y + h < 0 || x > 1920 || y > 1080) continue;

    const paragraphs = extractParagraphs(el);
    if (!paragraphs.length) continue;

    let align = cs.textAlign || 'left';
    if (align === 'start') align = 'left';
    if (align === 'end') align = 'right';
    if (!['left', 'center', 'right', 'justify'].includes(align)) align = 'left';

    const lhPx = parseFloat(cs.lineHeight);
    const lineHeightRatio = Number.isFinite(lhPx) && baseFontSize > 0
      ? Math.max(0.9, Math.min(2.4, lhPx / baseFontSize))
      : 1.3;

    items.push({{
      x,
      y,
      w,
      h,
      align,
      baseFontSize,
      lineHeightRatio,
      visualLineCount,
      paragraphs,
    }});

    // 背景キャプチャ時に文字グリフだけを消去するマークを付与
    el.setAttribute('data-pptx-extracted', '1');
  }}

  void slideEl.offsetHeight;
  return {{ slideBg, items }};
}})()
"""


# =============================================================================
# 4. PowerPoint (.pptx) 生成ビルダー
# =============================================================================

# python-pptx が無い環境でも CDP クライアントとして import できるよう，無いときは空にする
ALIGN_MAP = {} if PPTX_IMPORT_ERROR is not None else {
    "left": PP_ALIGN.LEFT,
    "center": PP_ALIGN.CENTER,
    "right": PP_ALIGN.RIGHT,
    "justify": PP_ALIGN.JUSTIFY,
}


def apply_fade_transition(slide: Any, duration_ms: int = 450) -> None:
    """スライドへ控えめなフェード切替トランジションを付与する（OOXML）。"""
    speed = "fast" if duration_ms <= 350 else ("med" if duration_ms <= 650 else "slow")
    transition_xml = (
        f'<p:transition {nsdecls("p")} spd="{speed}">'
        f'<p:fade/>'
        f'</p:transition>'
    )
    slide._element.append(parse_xml(transition_xml))


def add_editable_text_boxes(
    slide: Any,
    text_items: Sequence[Dict[str, Any]],
    slide_bg_rgb: Tuple[int, int, int],
) -> int:
    """抽出済み DOM テキスト要素群を PowerPoint ネイティブの編集可能テキストボックスへ変換配置する。"""
    count = 0
    for item in text_items:
        x = float(item["x"])
        y = float(item["y"])
        w = float(item["w"])
        h = float(item["h"])
        align = str(item.get("align", "left"))
        base_fs = float(item.get("baseFontSize", 24.0))
        lh_ratio = float(item.get("lineHeightRatio", 1.3))
        visual_lines = int(item.get("visualLineCount", 1))
        paragraphs = item.get("paragraphs", [])
        if not paragraphs:
            continue

        # フォントメトリクス差による意図しない 1 文字折り返しを防ぐ安全な幅ゆとり
        pad_extra = max(8.0, base_fs * (0.45 if visual_lines == 1 else 0.25))
        if align == "center":
            box_x = x - pad_extra * 0.5
            box_w = w + pad_extra
        elif align == "right":
            box_x = x - pad_extra
            box_w = w + pad_extra
        else:
            box_x = x
            box_w = w + pad_extra

        # ステージ端に収まるよう軽くクランプ
        box_x = max(0.0, min(STAGE_W - 8.0, box_x))
        box_w = max(8.0, min(STAGE_W - box_x, box_w))
        box_y = max(0.0, min(STAGE_H - 8.0, y - base_fs * 0.06))
        box_h = max(base_fs * 1.15, h + base_fs * 0.25)

        tx_box = slide.shapes.add_textbox(
            Inches(box_x * PX_TO_IN),
            Inches(box_y * PX_TO_IN),
            Inches(box_w * PX_TO_IN),
            Inches(box_h * PX_TO_IN),
        )
        tf = tx_box.text_frame
        tf.word_wrap = True
        tf.margin_left = 0
        tf.margin_right = 0
        tf.margin_top = 0
        tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.TOP

        pp_align = ALIGN_MAP.get(align, PP_ALIGN.LEFT)

        for p_idx, runs in enumerate(paragraphs):
            p = tf.paragraphs[0] if p_idx == 0 else tf.add_paragraph()
            p.alignment = pp_align
            p.space_before = Pt(0)
            p.space_after = Pt(0)
            if visual_lines > 1 or len(paragraphs) > 1:
                p.line_spacing = round(lh_ratio, 2)

            for r_spec in runs:
                run = p.add_run()
                run.text = str(r_spec["text"])
                fs_px = float(r_spec.get("fontSize", base_fs))
                run.font.size = Pt(px_to_pt(fs_px))
                run.font.name = resolve_pptx_font_name(str(r_spec.get("fontFamily", "")))
                run.font.bold = bool(r_spec.get("bold", False))
                run.font.italic = bool(r_spec.get("italic", False))

                fg_rgba = parse_css_rgba(str(r_spec.get("color", "")))
                eff_op = float(r_spec.get("opacity", 1.0))
                cr, cg, cb = composite_rgb(fg_rgba, slide_bg_rgb, extra_opacity=eff_op)
                run.font.color.rgb = RGBColor(cr, cg, cb)

                # letter-spacing (OOXML spc = 1/100 pt 単位)
                ls_px = float(r_spec.get("letterSpacing", 0.0))
                if abs(ls_px) >= 0.3:
                    spc_hundredths = int(round(ls_px * PX_TO_PT * 100))
                    spc_hundredths = max(-400, min(2000, spc_hundredths))
                    run._r.get_or_add_rPr().set("spc", str(spc_hundredths))

        count += 1
    return count


def build_capture_plan(
    slides_meta: Sequence[Dict[str, Any]],
    selected_indices: Sequence[int],
    expand_steps: bool,
) -> List[Dict[str, Any]]:
    """キャプチャ対象（スライドインデックス × ステップ）の一覧を生成する。"""
    plan: List[Dict[str, Any]] = []
    for idx in selected_indices:
        meta = slides_meta[idx]
        max_step = int(meta.get("maxStep", 0))
        spot_mode = str(meta.get("spotMode", "manual"))
        has_overview = bool(meta.get("hasOverview", True))

        if expand_steps and max_step > 0 and spot_mode != "auto":
            for st in range(1, max_step + 1):
                plan.append({
                    "slide_index": idx,
                    "step": st,
                    "step_total": max_step,
                    "label": f"Slide {idx + 1} (Step {st}/{max_step})",
                    "title": meta["title"],
                    "notes": meta.get("notes", ""),
                })
            if has_overview:
                plan.append({
                    "slide_index": idx,
                    "step": None,
                    "step_total": max_step,
                    "label": f"Slide {idx + 1} (Overview)",
                    "title": meta["title"],
                    "notes": meta.get("notes", ""),
                })
        else:
            plan.append({
                "slide_index": idx,
                "step": None,
                "step_total": max_step,
                "label": f"Slide {idx + 1}",
                "title": meta["title"],
                "notes": meta.get("notes", ""),
            })
    return plan


def export_html_to_pptx(
    input_html: Path,
    output_pptx: Path,
    *,
    mode: str = "hybrid",
    expand_steps: bool = False,
    scale: float = 2.0,
    slides_spec: Optional[str] = None,
    chrome_path: Optional[str] = None,
    editable_chrome: bool = False,
    transitions: bool = True,
    verbose: bool = True,
) -> Dict[str, Any]:
    """Fluorite HTML デッキを PowerPoint (.pptx) へ変換して保存し、結果サマリーを返す。"""
    requirePptx()
    html_abs = input_html.resolve()
    if not html_abs.is_file():
        raise FileNotFoundError(f"入力 HTML が見つかりません: {html_abs}")

    chrome_bin = find_chrome_binary(chrome_path)
    file_url = html_abs.as_uri()

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank_layout = prs.slide_layouts[6]

    total_text_boxes = 0
    exported_slides = 0

    with CDPClient(chrome_bin) as cdp:
        cdp.send(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": int(STAGE_W),
                "height": int(STAGE_H),
                "deviceScaleFactor": float(scale),
                "mobile": False,
            },
        )
        cdp.send("Page.navigate", {"url": file_url})

        # ページ読み込み・フォント・SpotlightDeckController 初期化を待機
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

        deck_info = cdp.evaluate(JS_INIT_EXPORT_ENV)
        total_html_slides = int(deck_info["totalSlides"])
        if total_html_slides == 0:
            raise RuntimeError("section.slide が 1 枚も見つかりません。")

        selected_indices = parse_slide_selection(slides_spec, total_html_slides)
        plan = build_capture_plan(deck_info["slides"], selected_indices, expand_steps)

        if verbose:
            print(
                f"[export-pptx] {html_abs.name} -> {output_pptx} "
                f"(mode={mode}, steps={'on' if expand_steps else 'off'}, "
                f"scale={scale:g}x, frames={len(plan)})"
            )

        for entry in plan:
            s_idx = int(entry["slide_index"])
            step = entry["step"]

            cdp.evaluate(js_activate_state(s_idx, step))
            time.sleep(0.06)

            text_items: List[Dict[str, Any]] = []
            slide_bg_rgb = (8, 9, 10)

            if mode == "hybrid":
                extracted = cdp.evaluate(js_extract_and_hide_text(s_idx, include_chrome=editable_chrome))
                r, g, b, _ = parse_css_rgba(str(extracted.get("slideBg", "rgb(8, 9, 10)")))
                slide_bg_rgb = (r, g, b)
                text_items = list(extracted.get("items", []))
                time.sleep(0.04)

            png_bytes = cdp.capture_png()

            slide = prs.slides.add_slide(blank_layout)
            slide.shapes.add_picture(
                io.BytesIO(png_bytes),
                Inches(0),
                Inches(0),
                width=Inches(SLIDE_W_IN),
                height=Inches(SLIDE_H_IN),
            )

            box_count = 0
            if mode == "hybrid" and text_items:
                box_count = add_editable_text_boxes(slide, text_items, slide_bg_rgb)
                total_text_boxes += box_count

            if transitions:
                apply_fade_transition(slide, duration_ms=400)

            # スピーカーノート反映
            note_lines: List[str] = []
            if entry["notes"]:
                note_lines.append(entry["notes"])
            if expand_steps and step is not None:
                note_lines.append(f"[{entry['label']}]")
            if note_lines:
                notes_slide = slide.notes_slide
                notes_slide.notes_text_frame.text = "\n\n".join(note_lines)

            exported_slides += 1
            if verbose:
                extra = f", text_boxes={box_count}" if mode == "hybrid" else ""
                print(f"  [{exported_slides:02d}/{len(plan):02d}] {entry['label']}: {entry['title'][:42]}{extra}")

    output_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_pptx))

    summary = {
        "input": str(html_abs),
        "output": str(output_pptx.resolve()),
        "mode": mode,
        "expand_steps": expand_steps,
        "slides_exported": exported_slides,
        "text_boxes": total_text_boxes,
        "size_bytes": output_pptx.stat().st_size,
    }
    if verbose:
        mb = summary["size_bytes"] / (1024 * 1024)
        print(
            f"[DONE] {output_pptx} ({exported_slides} 枚, 編集可能テキスト {total_text_boxes} 件, {mb:.2f} MB)"
        )
    return summary


# =============================================================================
# 5. CLI エントリポイント
# =============================================================================

def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fluorite Slides HTML デッキを PowerPoint (.pptx) へ変換します。",
    )
    parser.add_argument("input_html", type=Path, help="変換元の Fluorite HTML ファイル")
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="出力 .pptx パス（省略時は入力と同じディレクトリに同名 .pptx を生成）",
    )
    parser.add_argument(
        "--mode", choices=("hybrid", "image"), default="hybrid",
        help="hybrid: 背景画像 + 編集可能テキストボックス（標準） / image: 見た目完全一致の画像スライド",
    )
    parser.add_argument(
        "--steps", action="store_true",
        help="スポットライトの各ステップを連続スライドへ展開して書き出す",
    )
    parser.add_argument(
        "--scale", type=float, default=2.0,
        help="背景レンダリング倍率（既定 2.0 = 3840x2160 高精細。ファイル軽量化したいときは 1.0〜1.5）",
    )
    parser.add_argument(
        "--slides", type=str, default=None,
        help="出力するスライド番号の指定（1始まり。例: '1,3-5'）",
    )
    parser.add_argument(
        "--editable-chrome", action="store_true",
        help="上部の常設アジェンダバー (.agenda) とページ番号 (.no) も編集可能テキスト化する",
    )
    parser.add_argument(
        "--no-transitions", action="store_true",
        help="スライド間のフェード切替トランジションを付けない",
    )
    parser.add_argument(
        "--chrome", type=str, default=None,
        help="Chrome / Chromium 実行ファイルの明示パス",
    )
    parser.add_argument(
        "--quiet", action="store_true",
        help="進捗ログを抑制する",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    if args.scale <= 0 or args.scale > 4:
        sys.stderr.write("[ERROR] --scale は 0 より大きく 4 以下を指定してください。\n")
        return 1
    output_path = args.output or args.input_html.with_suffix(".pptx")
    try:
        export_html_to_pptx(
            args.input_html,
            output_path,
            mode=args.mode,
            expand_steps=args.steps,
            scale=args.scale,
            slides_spec=args.slides,
            chrome_path=args.chrome,
            editable_chrome=args.editable_chrome,
            transitions=not args.no_transitions,
            verbose=not args.quiet,
        )
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(f"[ERROR] {exc}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
