# Fluorite-slides アーキタイプカタログ 3（23〜32 の 10 種）

`slide-archetypes.md`（1〜10）と `slide-archetypes-2.md`（11〜22）に続く、**表紙バリエーション・データ可視化・戦略フレーム・ビジュアル比較**を補完する 10 種類（計 32 種）のカタログです。

すべての型が `viewport-base.css` のサーフェス造形トークン（`--radius-card`, `--surface`, `--surface-border`, `--beam-accent`, `--spot-rgb`）と新しいビーム形状（`data-spot-style`）・リビール（`.r-mask`, `.r-focus`, `.r-track`, `.r-wipe`）・数値カウントアップ（`data-count-to`）に対応しており、16 テーマ・5 造形系統のどれに組み合わせても破綻しません。

| 系統 | 型（23〜32） | 構図の特徴 |
| :--- | :--- | :--- |
| 言葉で見せる（+2） | 23 エディトリアル表紙 / 24 数値表紙 | 3 フレーム表紙（1）以外の表紙バリエーション。雑誌分割・巨大数値主役 |
| 構造で見せる（+4） | 25 折れ線推移 / 26 2×2象限 / 27 ファネル / 28 縦タイムライン | 時系列曲線・空間マッピング・段階絞り込み・縦年表 |
| 物で見せる（+4） | 29 構成比リング / 30 因果ツリー / 31 光学スプリット比較 / 32 マルチデバイス | 計器リング・分岐ダイアグラム・光スリット対比・複数端末モックアップ |

> **使い方**: 見出し（`.slide-head`）を持つ型（25〜32）を使うときは、下の「共通 CSS」を **1 回だけ** 先に貼ります。時間差演出型へ変換する手順は `spotlight-engine.md` §7 と同じです。

---

## 共通 CSS（25〜32 の見出し付き型を使うとき 1 回だけ）

```css
:is(.arch-linechart, .arch-quadrant, .arch-funnel, .arch-vtimeline, .arch-donut, .arch-tree, .arch-compare-curtain, .arch-devices) .slide-head {
  position: absolute;
  left: 120px;
  top: 88px;
  z-index: 2;
}
:is(.arch-linechart, .arch-quadrant, .arch-funnel, .arch-vtimeline, .arch-donut, .arch-tree, .arch-compare-curtain, .arch-devices) .kicker {
  display: block;
  font-family: var(--font-mono);
  font-size: 17px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 12px;
}
:is(.arch-linechart, .arch-quadrant, .arch-funnel, .arch-vtimeline, .arch-donut, .arch-tree, .arch-compare-curtain, .arch-devices) .slide-head h2 {
  font-size: 50px;
  margin: 0;
  color: var(--ink);
}
```

---

## 23. Editorial Split Cover / エディトリアル非対称表紙（言葉系統）

### 用途
中央揃えの収束表紙（1）とは異なる、**左 62% に巨大タイポ＋細い垂直光線、右 38% にメタ情報と発表要旨**を配した雑誌・建築展覧会・正式報告向けの表紙です。`noir-editorial` / `burgundy-salon` / `silver-fog` / `cobalt-blueprint` / `sumi-gold-craft` と抜群に相性が良い設計です。

### 推奨設定
- `data-spot-mode="auto"` / `data-spot-start="1"`（`.spot-item` なしの時間差演出型）
- 光の文法: 斜光（`.light-dawn`）＋垂直光軸（`.ce-axis`）＋プリズム光（`.lg-prism`）

### HTML 構造
```html
<section class="slide arch-cover-editorial"
  data-chapter="00"
  data-chapter-label="COVER"
  data-spot-mode="auto"
  data-no="false">

  <div class="light-dawn" style="--d: 0.3s" aria-hidden="true"></div>
  <div class="ce-axis" aria-hidden="true"></div>

  <div class="ce-left">
    <p class="ce-kicker r-track" style="--d: 0.2s; --track-end: 0.24em">DESIGN ARCHITECTURE / 2026</p>
    <h1 class="ce-title r-mask" style="--d: 0.35s">
      構造を研ぎ澄まし、<br>意思決定の速度を<br>変える。
    </h1>
    <div class="ce-rule r-wipe" style="--d: 0.65s" aria-hidden="true"></div>
  </div>

  <aside class="ce-right">
    <div class="ce-issue r" style="--d: 0.45s">VOL. 04</div>
    <p class="ce-summary r" style="--d: 0.6s">
      プラットフォーム再設計に伴うアーキテクチャ方針と、先行導入 6 か月間の検証結果を報告します。
    </p>
    <dl class="ce-meta r" style="--d: 0.78s">
      <div><dt>PRESENTER</dt><dd>設計基盤チーム</dd></div>
      <div><dt>DATE</dt><dd>2026.12.17</dd></div>
      <div><dt>SCOPE</dt><dd>全社共通基盤 / 3 領域</dd></div>
    </dl>
  </aside>
</section>
```

### 専用 CSS スニペット
```css
.arch-cover-editorial .ce-axis {
  position: absolute;
  left: 1180px;
  top: 110px;
  bottom: 110px;
  width: 1px;
  background: linear-gradient(180deg, transparent 0%, rgba(var(--spot-rgb), 0.45) 20%, rgba(var(--spot-rgb), 0.16) 80%, transparent 100%);
  transform: scaleY(0);
  transform-origin: top center;
  transition: transform 1.2s var(--ease-expo) 0.2s;
}
.arch-cover-editorial.is-active .ce-axis {
  transform: scaleY(1);
}
.arch-cover-editorial .ce-left {
  position: absolute;
  left: 120px;
  top: 200px;
  width: 980px;
}
.arch-cover-editorial .ce-kicker {
  font-family: var(--font-mono);
  font-size: 18px;
  letter-spacing: 0.24em;
  color: var(--beam-accent);
  margin: 0 0 36px;
}
.arch-cover-editorial .ce-title {
  font-family: var(--font-display);
  font-size: 92px;
  line-height: 1.18;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ink);
  margin: 0 0 52px;
}
.arch-cover-editorial .ce-rule {
  width: 240px;
  height: 2px;
  background: linear-gradient(90deg, var(--beam-accent), transparent);
}
.arch-cover-editorial .ce-right {
  position: absolute;
  left: 1244px;
  right: 120px;
  top: 200px;
  bottom: 130px;
  display: flex;
  flex-direction: column;
}
.arch-cover-editorial .ce-issue {
  font-family: var(--font-mono);
  font-size: 20px;
  letter-spacing: 0.22em;
  color: var(--mute);
  margin-bottom: 44px;
}
.arch-cover-editorial .ce-summary {
  font-size: 26px;
  line-height: 1.75;
  color: var(--mute);
  margin: 0;
}
.arch-cover-editorial .ce-meta {
  margin: auto 0 0;
  padding-top: 32px;
  border-top: 1px solid var(--hair);
  display: flex;
  flex-direction: column;
  gap: 18px;
}
.arch-cover-editorial .ce-meta > div {
  display: grid;
  grid-template-columns: 140px 1fr;
  align-items: baseline;
  gap: 16px;
}
.arch-cover-editorial .ce-meta dt {
  font-family: var(--font-mono);
  font-size: 15px;
  letter-spacing: 0.16em;
  color: var(--mute);
}
.arch-cover-editorial .ce-meta dd {
  margin: 0;
  font-size: 22px;
  color: var(--ink);
}
```

### デザイン上のコツ
- タイトルは **3 行以内**。明朝体（`noir-editorial`, `burgundy-salon`, `sumi-gold-craft`）や細ゴシック（`silver-fog`）を合わせると、画面全体が建築展ポスターのような佇まいになります。
- 右ペインのメタ情報は 3 項目まで。4 項目以上詰め込むと左の余白バランスが崩れます。

---

## 24. Metric Hero Cover / 巨大数値＆計器表紙（言葉系統）

### 用途
「94% 削減」「3.4x 高速化」など、**発表最大の定量インパクトを 1 枚目からド正面に刻む**ピッチ・成果報告・KPI レビュー向け表紙です。`data-count-to` によるカウントアップと背景光が連動し、最初の 2 秒で聴衆の関心を引きつけます。

### 推奨設定
- `data-spot-mode="auto"` / `data-no="false"`
- 光の文法: 点光（`.light-pool`）＋プリズム光（`.lg-prism`）＋数値カウントアップ（`data-count-to`）

### HTML 構造
```html
<section class="slide arch-cover-data"
  data-chapter="00"
  data-chapter-label="COVER"
  data-spot-mode="auto"
  data-no="false">

  <div class="light-noon" style="--d: 0.2s" aria-hidden="true"></div>

  <div class="cd-hero">
    <p class="cd-tag r-track" style="--d: 0.15s; --track-end: 0.2em">Q4 IMPACT SUMMARY</p>
    <div class="cd-big">
      <span class="cd-val" data-count-to="94" data-count-duration="1100" data-count-delay="220">94</span><em class="cd-unit">%</em>
    </div>
    <h1 class="cd-headline r-mask" style="--d: 0.45s">手作業による月次転記を削減</h1>
    <p class="cd-sub r" style="--d: 0.65s">次世代データ統合基盤 — 運用 6 か月の定量成果と次期展開</p>
  </div>

  <footer class="cd-strip r" style="--d: 0.85s">
    <div class="cd-stat"><b><span data-count-to="340" data-count-delay="500">340</span>h</b><span>月間創出工数</span></div>
    <div class="cd-stat"><b><span data-count-to="1.2" data-count-decimals="1" data-count-delay="620">1.2</span>s</b><span>平均処理応答</span></div>
    <div class="cd-stat"><b><span data-count-to="0" data-count-delay="740">0</span>件</b><span>重大インシデント</span></div>
  </footer>
</section>
```

### 専用 CSS スニペット
```css
.arch-cover-data .cd-hero {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 144px;
}
.arch-cover-data .cd-tag {
  font-family: var(--font-mono);
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin: 0 0 36px;
}
.arch-cover-data .cd-big {
  display: flex;
  align-items: baseline;
  gap: 16px;
  margin-bottom: 24px;
}
.arch-cover-data .cd-val {
  font-family: var(--font-display);
  font-size: 240px;
  line-height: 1.06;
  font-weight: 900;
  letter-spacing: -0.05em;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
  text-shadow: 0 0 72px rgba(var(--spot-rgb), 0.34);
}
.arch-cover-data .cd-unit {
  font-style: normal;
  font-family: var(--font-display);
  font-size: 108px;
  font-weight: 700;
  color: var(--beam-accent);
}
.arch-cover-data .cd-headline {
  font-size: 64px;
  line-height: 1.2;
  font-weight: 700;
  color: var(--ink);
  margin: 0 0 20px;
}
.arch-cover-data .cd-sub {
  font-size: 26px;
  color: var(--mute);
  margin: 0;
}
.arch-cover-data .cd-strip {
  position: absolute;
  left: 120px;
  right: 120px;
  bottom: 96px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 36px;
  padding-top: 32px;
  border-top: 1px solid var(--hair);
}
.arch-cover-data .cd-stat {
  display: flex;
  align-items: baseline;
  gap: 20px;
}
.arch-cover-data .cd-stat b {
  font-family: var(--font-display);
  font-size: 46px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}
.arch-cover-data .cd-stat > span {
  font-size: 20px;
  color: var(--mute);
}
```

### デザイン上のコツ
- 主役数値は **3〜4 桁以内**（`94%`, `3.4x`, `-82%`）。長い金額や桁数が多い場合は補助ストリップに回します。
- `data-theme="graphite-mono-bold"` や `slate-instrument` と `data-backdrop="dot-matrix"` を組み合わせると圧倒的な計器感が出ます。

---

## 25. Line / Area Trend Trace / 折れ線・エリア推移（構造系統）

### 用途
時系列の成長・改善・レスポンス低下などを、**SVG `.trace` で光跡を描画しながら見せる**折れ線・エリアグラフ型です。転換点となる 3 つのデータポイントと右側の解説カードを順次スポットライトで照らします。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"`
- `data-spot-style="reticle"` または `"frame"`
- 光の文法: 走査光（SVG `.trace`）＋照準光（`reticle`）

### HTML 構造
```html
<section class="slide arch-linechart"
  data-chapter="02"
  data-chapter-label="TREND"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="reticle">

  <div class="light-pool" aria-hidden="true"></div>

  <header class="slide-head r-mask">
    <span class="kicker">02 / LATENCY TREND</span>
    <h2>切替後 3 か月で、p95 応答時間は 78% 短縮</h2>
  </header>

  <div class="lc-stage">
    <svg class="lc-svg" viewBox="0 0 1080 540" role="img" aria-label="4月から10月までのp95応答時間推移。820msから180msへ短縮">
      <defs>
        <linearGradient id="lcGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="var(--beam-accent)" stop-opacity="0.28" />
          <stop offset="100%" stop-color="var(--beam-accent)" stop-opacity="0" />
        </linearGradient>
      </defs>
      <!-- 横グリッド線 -->
      <g class="lc-grid">
        <line x1="80" y1="70" x2="1040" y2="70" />
        <line x1="80" y1="190" x2="1040" y2="190" />
        <line x1="80" y1="310" x2="1040" y2="310" />
        <line x1="80" y1="430" x2="1040" y2="430" />
      </g>
      <g class="lc-ylabels">
        <text x="64" y="76">900ms</text>
        <text x="64" y="196">600ms</text>
        <text x="64" y="316">300ms</text>
        <text x="64" y="436">0ms</text>
      </g>
      <g class="lc-xlabels">
        <text x="120" y="484">4月</text>
        <text x="340" y="484">6月</text>
        <text x="560" y="484">7月</text>
        <text x="780" y="484">9月</text>
        <text x="1000" y="484">10月</text>
      </g>
      <!-- 比較用の旧基準線（破線） -->
      <line class="lc-base" x1="80" y1="102" x2="1040" y2="102" />
      <!-- 面と折れ線トレース -->
      <path class="trace-area" d="M 120 102 L 340 124 L 560 226 L 780 326 L 1000 358 L 1000 430 L 120 430 Z" fill="url(#lcGrad)" />
      <path class="trace" pathLength="1" d="M 120 102 L 340 124 L 560 226 L 780 326 L 1000 358" style="--d: 0.25s; --dur: 1.35s" />
      <!-- 転換点マーカー -->
      <circle class="lc-dot" cx="120" cy="102" r="7" />
      <circle class="lc-dot" cx="560" cy="226" r="8" />
      <circle class="lc-dot is-end" cx="1000" cy="358" r="10" />
    </svg>
  </div>

  <aside class="lc-notes">
    <div class="lc-card surface-card spot-item" data-spot-step="1" data-spot-radius="380">
      <span class="lc-step">04月 / 導入前</span>
      <div class="lc-num"><span data-count-to="820">820</span><small>ms</small></div>
      <p>同期バッチ集中によるキュー滞留が常態化</p>
    </div>
    <div class="lc-card surface-card spot-item" data-spot-step="2" data-spot-radius="380">
      <span class="lc-step">07月 / キャッシュ分離</span>
      <div class="lc-num"><span data-count-to="490">490</span><small>ms</small></div>
      <p>読取経路の非同期化でピーク遅延を半減</p>
    </div>
    <div class="lc-card surface-card spot-item" data-spot-step="3" data-spot-radius="380">
      <span class="lc-step">10月 / 現在地</span>
      <div class="lc-num is-accent"><span data-count-from="820" data-count-to="180">180</span><small>ms</small></div>
      <p>目標 SLA（250ms）を 3 か月連続で下回る</p>
    </div>
  </aside>
</section>
```

### 専用 CSS スニペット
```css
.arch-linechart .lc-stage {
  position: absolute;
  left: 120px;
  top: 280px;
  width: 1120px;
  height: 620px;
  padding: 28px 24px 16px;
  border-radius: var(--radius-card);
  background: var(--surface);
  box-shadow: 0 0 0 1px var(--surface-border);
}
.arch-linechart .lc-svg {
  width: 100%;
  height: 100%;
  overflow: visible;
}
.arch-linechart .lc-grid line {
  stroke: var(--hair);
  stroke-width: 1;
}
.arch-linechart .lc-base {
  stroke: rgba(var(--spot-rgb), 0.25);
  stroke-width: 1.5;
  stroke-dasharray: 6 6;
}
.arch-linechart .lc-ylabels text,
.arch-linechart .lc-xlabels text {
  fill: var(--mute);
  font-family: var(--font-mono);
  font-size: 16px;
  font-variant-numeric: tabular-nums;
}
.arch-linechart .lc-ylabels text { text-anchor: end; }
.arch-linechart .lc-xlabels text { text-anchor: middle; }
.arch-linechart .lc-dot {
  fill: var(--slide-bg);
  stroke: var(--ink);
  stroke-width: 3;
}
.arch-linechart .lc-dot.is-end {
  fill: var(--beam-accent);
  stroke: var(--ink);
  stroke-width: 3;
}
.arch-linechart .lc-notes {
  position: absolute;
  left: 1296px;
  right: 120px;
  top: 280px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.arch-linechart .lc-card {
  padding: 26px 30px;
}
.arch-linechart .lc-step {
  display: block;
  font-family: var(--font-mono);
  font-size: 15px;
  letter-spacing: 0.14em;
  color: var(--mute);
  margin-bottom: 8px;
}
.arch-linechart .lc-num {
  font-family: var(--font-display);
  font-size: 54px;
  line-height: 1;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
  margin-bottom: 10px;
}
.arch-linechart .lc-num.is-accent {
  color: var(--beam-accent);
}
.arch-linechart .lc-num small {
  font-size: 22px;
  font-weight: 400;
  margin-left: 6px;
  color: var(--mute);
}
.arch-linechart .lc-card p {
  font-size: 20px;
  line-height: 1.5;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 縦軸は必ず 0 を明記し、改善前基準線を破線 1 本で添えると、変化幅の誠実さと説得力が上がります。
- `.trace` / `.trace-area` は `motion-choreography.md` §4-7 の CSS を組み合わせて使います。

---

## 26. 2×2 Positioning Quadrant / 2×2 象限マップ（構造系統）

### 用途
競合ポジショニング、施策の優先度マトリクス（効果 × 工数）、技術選定マップに使う 2×2 座標図です。右上の最適領域に淡い光溜まりを置き、候補群を順次スポットライトで照らします。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"`
- `data-spot-style="reticle"`
- 光の文法: 照準光（`reticle`）＋同心スキャン（`.radar`）

### HTML 構造
```html
<section class="slide arch-quadrant"
  data-chapter="03"
  data-chapter-label="POSITION"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="reticle">

  <header class="slide-head r-mask">
    <span class="kicker">03 / STRATEGIC MAP</span>
    <h2>高自動化 × 低運用負荷の空白領域を取る</h2>
  </header>

  <div class="qd-board">
    <div class="qd-sweet" aria-hidden="true"><span>TARGET ZONE</span></div>
    <div class="qd-axis-x" aria-hidden="true"></div>
    <div class="qd-axis-y" aria-hidden="true"></div>

    <span class="qd-lbl qd-top">運用負荷が低い ↑</span>
    <span class="qd-lbl qd-bottom">運用負荷が高い ↓</span>
    <span class="qd-lbl qd-left">← 個別最適化</span>
    <span class="qd-lbl qd-right">全社標準化 →</span>

    <div class="qd-pin spot-item" data-spot-step="1" data-spot-radius="260" style="left: 24%; top: 72%">
      <i></i><span>従来ツール群</span>
    </div>
    <div class="qd-pin spot-item" data-spot-step="2" data-spot-radius="260" style="left: 34%; top: 32%">
      <i></i><span>部門独自スクリプト</span>
    </div>
    <div class="qd-pin spot-item" data-spot-step="2" data-spot-radius="260" style="left: 72%; top: 68%">
      <i></i><span>汎用 ERP 連携</span>
    </div>
    <div class="qd-pin is-hero spot-item" data-spot-step="3" data-spot-radius="300" style="left: 72%; top: 24%">
      <i></i><span>新統合基盤（本案）</span>
    </div>
  </div>

  <aside class="qd-legend">
    <div class="qd-note surface-card spot-item" data-spot-step="1" data-spot-radius="360">
      <h4>STEP 1 / 現状の停滞域</h4>
      <p>手作業と個別台帳が重なり、拡張のたびに負荷が線形増加。</p>
    </div>
    <div class="qd-note surface-card spot-item" data-spot-step="2" data-spot-radius="360">
      <h4>STEP 2 / 部分解の限界</h4>
      <p>速度か標準化のどちらか一方しか満たせず、横展開で破綻。</p>
    </div>
    <div class="qd-note surface-card spot-item" data-spot-step="3" data-spot-radius="360">
      <h4>STEP 3 / 本案の到達点</h4>
      <p>宣言的テンプレートと自動監査で、低負荷と標準化を両立。</p>
    </div>
  </aside>
</section>
```

### 専用 CSS スニペット
```css
.arch-quadrant .qd-board {
  position: absolute;
  left: 120px;
  top: 268px;
  width: 1080px;
  height: 680px;
  border-radius: var(--radius-card);
  background: var(--surface);
  box-shadow: 0 0 0 1px var(--surface-border);
  overflow: hidden;
}
.arch-quadrant .qd-sweet {
  position: absolute;
  right: 0;
  top: 0;
  width: 50%;
  height: 50%;
  background: radial-gradient(ellipse at 72% 28%, rgba(var(--spot-rgb), 0.14) 0%, transparent 72%);
  padding: 20px 26px;
  text-align: right;
}
.arch-quadrant .qd-sweet span {
  font-family: var(--font-mono);
  font-size: 14px;
  letter-spacing: 0.18em;
  color: var(--beam-accent);
  opacity: 0.85;
}
.arch-quadrant .qd-axis-x {
  position: absolute;
  left: 44px;
  right: 44px;
  top: 50%;
  height: 1px;
  background: var(--hair);
}
.arch-quadrant .qd-axis-y {
  position: absolute;
  top: 44px;
  bottom: 44px;
  left: 50%;
  width: 1px;
  background: var(--hair);
}
.arch-quadrant .qd-lbl {
  position: absolute;
  font-family: var(--font-mono);
  font-size: 16px;
  letter-spacing: 0.08em;
  color: var(--mute);
}
.arch-quadrant .qd-top    { left: 50%; top: 18px; transform: translateX(-50%); }
.arch-quadrant .qd-bottom { left: 50%; bottom: 18px; transform: translateX(-50%); }
.arch-quadrant .qd-left   { left: 22px; top: calc(50% - 34px); }
.arch-quadrant .qd-right  { right: 22px; top: calc(50% - 34px); }

.arch-quadrant .qd-pin {
  position: absolute;
  transform: translate(-50%, -50%);
  display: inline-flex;
  align-items: center;
  gap: 14px;
  padding: 12px 22px;
  border-radius: var(--radius-pill);
  background: var(--slide-bg);
  box-shadow: 0 0 0 1px rgba(var(--spot-rgb), 0.24);
  white-space: nowrap;
}
.arch-quadrant .qd-pin i {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--ink);
}
.arch-quadrant .qd-pin span {
  font-size: 21px;
  font-weight: 600;
  color: var(--ink);
}
.arch-quadrant .qd-pin.is-hero {
  box-shadow: 0 0 0 1.5px var(--beam-accent), 0 0 32px color-mix(in srgb, var(--beam-accent) 34%, transparent);
}
.arch-quadrant .qd-pin.is-hero i {
  width: 14px;
  height: 14px;
  background: var(--beam-accent);
  box-shadow: 0 0 16px var(--beam-accent);
}
.arch-quadrant .qd-legend {
  position: absolute;
  left: 1256px;
  right: 120px;
  top: 268px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.arch-quadrant .qd-note {
  padding: 28px 30px;
}
.arch-quadrant .qd-note h4 {
  font-family: var(--font-mono);
  font-size: 17px;
  letter-spacing: 0.1em;
  color: var(--beam-accent);
  margin: 0 0 10px;
}
.arch-quadrant .qd-note p {
  font-size: 22px;
  line-height: 1.55;
  color: var(--ink);
  margin: 0;
}
```

### デザイン上のコツ
- プロット点は **4〜6 個まで**。同じステップ番号を 2 つのピンに付けると、コントローラーが自動で両方を包む和集合ビームを照射します。
- 軸ラベルは必ず「何が右上（望ましい方向）なのか」を一目でわかる対義語にします。
- 長めの日本語ラベルを右端付近へ置く場合は、`left: 72%` 以下に収めると `.qd-board` の右端で文字が切れません。

---

## 27. Conversion Funnel / ファネル・段階絞り込み（構造系統）

### 用途
獲得ファネル、審査・フィルタリング工程、候補の絞り込みプロセスを、**幅が段階的に狭まる光バーと歩留まり率**で上から下へ順次照らす型です。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"`
- `data-spot-style="band"`
- 光の文法: 走査帯（`data-spot-style="band"`）＋水平ワイプ（`.r-wipe`）

### HTML 構造
```html
<section class="slide arch-funnel"
  data-chapter="04"
  data-chapter-label="FUNNEL"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="band">

  <header class="slide-head r-mask">
    <span class="kicker">04 / CONVERSION FUNNEL</span>
    <h2>4 段階の絞り込みで、定着率は 3.2 倍へ改善</h2>
  </header>

  <ol class="fn-list">
    <li class="fn-row spot-item" data-spot-step="1" data-spot-radius="620" style="--w: 100%">
      <span class="fn-stage">01 / 認知・登録</span>
      <div class="fn-bar-wrap"><div class="fn-bar"><b><span data-count-to="4800" data-count-sep=",">4,800</span></b></div></div>
      <span class="fn-rate">100%</span>
      <p class="fn-desc">全社ポータルからの自然流入</p>
    </li>
    <li class="fn-row spot-item" data-spot-step="2" data-spot-radius="620" style="--w: 72%">
      <span class="fn-stage">02 / 初回実行</span>
      <div class="fn-bar-wrap"><div class="fn-bar"><b><span data-count-to="3456" data-count-sep=",">3,456</span></b></div></div>
      <span class="fn-rate">72%</span>
      <p class="fn-desc">テンプレート選択のみで 3 分完了</p>
    </li>
    <li class="fn-row spot-item" data-spot-step="3" data-spot-radius="620" style="--w: 48%">
      <span class="fn-stage">03 / 週次定着</span>
      <div class="fn-bar-wrap"><div class="fn-bar"><b><span data-count-to="2304" data-count-sep=",">2,304</span></b></div></div>
      <span class="fn-rate">48%</span>
      <p class="fn-desc">定例通知の自動連携で離脱を防止</p>
    </li>
    <li class="fn-row is-final spot-item" data-spot-step="4" data-spot-radius="620" style="--w: 31%">
      <span class="fn-stage">04 / 部門標準化</span>
      <div class="fn-bar-wrap"><div class="fn-bar"><b><span data-count-to="1488" data-count-sep=",">1,488</span></b></div></div>
      <span class="fn-rate">31%</span>
      <p class="fn-desc">旧比 3.2 倍のチームが標準運用へ移行</p>
    </li>
  </ol>
</section>
```

### 専用 CSS スニペット
```css
.arch-funnel .fn-list {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 290px;
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 28px;
}
.arch-funnel .fn-row {
  display: grid;
  grid-template-columns: 240px 760px 120px 1fr;
  align-items: center;
  gap: 32px;
  height: 132px;
  padding: 0 24px;
  border-radius: var(--radius-card);
}
.arch-funnel .fn-stage {
  font-size: 24px;
  font-weight: 600;
  color: var(--ink);
}
.arch-funnel .fn-bar-wrap {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 76px;
}
.arch-funnel .fn-bar {
  width: var(--w);
  height: 100%;
  border-radius: var(--radius-sm);
  background: linear-gradient(90deg, rgba(var(--spot-rgb), 0.14), rgba(var(--spot-rgb), 0.28), rgba(var(--spot-rgb), 0.14));
  box-shadow: 0 0 0 1px rgba(var(--spot-rgb), 0.24);
  display: flex;
  align-items: center;
  justify-content: center;
  transform: scaleX(0.25);
  transition: transform 0.9s var(--ease-expo), box-shadow 0.55s var(--ease-expo);
}
.arch-funnel.is-active .fn-bar {
  transform: scaleX(1);
}
.arch-funnel .fn-row.is-lit .fn-bar {
  box-shadow: var(--edge-light);
}
.arch-funnel .fn-row.is-final .fn-bar {
  background: linear-gradient(90deg, color-mix(in srgb, var(--beam-accent) 26%, transparent), color-mix(in srgb, var(--beam-accent) 52%, transparent), color-mix(in srgb, var(--beam-accent) 26%, transparent));
  box-shadow: 0 0 0 1px color-mix(in srgb, var(--beam-accent) 70%, transparent);
}
.arch-funnel .fn-bar b {
  font-family: var(--font-display);
  font-size: 34px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}
.arch-funnel .fn-rate {
  font-family: var(--font-mono);
  font-size: 34px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--mute);
  text-align: right;
}
.arch-funnel .fn-row.is-final .fn-rate {
  color: var(--beam-accent);
}
.arch-funnel .fn-desc {
  font-size: 22px;
  line-height: 1.5;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 段階数は **4〜5 段まで**。最下段（`.is-final`）または最大のボトルネック段の **1 段だけ**に `--beam-accent` を当てます。
- `data-spot-style="band"` を合わせると、水平の光帯が上から下へ降りていく気持ち良いリズムになります。

---

## 28. Vertical Chronicle / 縦タイムライン・沿革（構造系統）

### 用途
プロジェクトの歩み、障害発生から復旧までの分単位タイムライン、歴史・沿革を**縦に伸びる光のレールに沿って上から下へ**照らす型です。横ロードマップ（8）と使い分けることで時系列スライドの連続感を消せます。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"`
- `data-spot-style="spotlight-cone"` または `"band"`
- 光の文法: 円錐スポット（`spotlight-cone`）＋縦光レール伸長

### HTML 構造
```html
<section class="slide arch-vtimeline"
  data-chapter="05"
  data-chapter-label="HISTORY"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="spotlight-cone">

  <header class="slide-head r-mask">
    <span class="kicker">05 / INCIDENT CHRONICLE</span>
    <h2>検知から完全復旧まで、わずか 14 分で収束</h2>
  </header>

  <div class="vt-wrap">
    <div class="vt-rail" aria-hidden="true"></div>

    <div class="vt-item spot-item" data-spot-step="1" data-spot-radius="540">
      <time class="vt-time">09:12</time>
      <span class="vt-node" aria-hidden="true"></span>
      <div class="vt-body">
        <h3>異常レイテンシ自動検知</h3>
        <p>閾値超過から 18 秒で一次アラートと影響範囲を自動通知。</p>
      </div>
    </div>

    <div class="vt-item spot-item" data-spot-step="2" data-spot-radius="540">
      <time class="vt-time">09:15</time>
      <span class="vt-node" aria-hidden="true"></span>
      <div class="vt-body">
        <h3>原因デプロイの特定</h3>
        <p>監査ログの差分比較により、該当マイクロサービスを即座に特定。</p>
      </div>
    </div>

    <div class="vt-item spot-item" data-spot-step="3" data-spot-radius="540">
      <time class="vt-time">09:20</time>
      <span class="vt-node" aria-hidden="true"></span>
      <div class="vt-body">
        <h3>ワンクリック・ロールバック実行</h3>
        <p>無停止カナリア切戻しにより、エラー率を 2 分以内に正常化。</p>
      </div>
    </div>

    <div class="vt-item is-resolved spot-item" data-spot-step="4" data-spot-radius="540">
      <time class="vt-time">09:26</time>
      <span class="vt-node" aria-hidden="true"></span>
      <div class="vt-body">
        <h3>全指標の正常復帰を確認</h3>
        <p>SLO 影響ゼロを確認し、事後検証チケットを自動起票して収束。</p>
      </div>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-vtimeline .vt-wrap {
  position: absolute;
  left: 160px;
  right: 160px;
  top: 280px;
  bottom: 100px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.arch-vtimeline .vt-rail {
  position: absolute;
  left: 224px;
  top: 24px;
  bottom: 24px;
  width: 2px;
  background: linear-gradient(180deg, rgba(var(--spot-rgb), 0.55), var(--hair) 80%, transparent);
  transform: scaleY(0);
  transform-origin: top center;
  transition: transform 1.2s var(--ease-expo) 0.2s;
}
.arch-vtimeline.is-active .vt-rail {
  transform: scaleY(1);
}
.arch-vtimeline .vt-item {
  position: relative;
  display: grid;
  grid-template-columns: 180px 88px 1fr;
  align-items: center;
  padding: 22px 28px 22px 0;
  border-radius: var(--radius-card);
}
.arch-vtimeline .vt-time {
  font-family: var(--font-mono);
  font-size: 32px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--mute);
  text-align: right;
  padding-right: 12px;
}
.arch-vtimeline .vt-item.is-lit .vt-time {
  color: var(--beam-accent);
}
.arch-vtimeline .vt-node {
  justify-self: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--slide-bg);
  box-shadow: 0 0 0 2px rgba(var(--spot-rgb), 0.45);
  transition: transform 0.5s var(--ease-expo), box-shadow 0.5s var(--ease-expo), background 0.5s ease;
}
.arch-vtimeline .vt-item.is-lit .vt-node,
.arch-vtimeline .vt-item.is-past .vt-node {
  background: var(--ink);
  box-shadow: 0 0 0 4px rgba(var(--spot-rgb), 0.22), 0 0 24px rgba(var(--spot-rgb), 0.65);
}
.arch-vtimeline .vt-item.is-resolved.is-lit .vt-node {
  background: var(--beam-accent);
  box-shadow: 0 0 0 5px color-mix(in srgb, var(--beam-accent) 26%, transparent), 0 0 28px var(--beam-accent);
}
.arch-vtimeline .vt-body {
  padding-left: 16px;
}
.arch-vtimeline .vt-body h3 {
  font-size: 34px;
  margin: 0 0 8px;
  color: var(--ink);
}
.arch-vtimeline .vt-body p {
  font-size: 23px;
  line-height: 1.55;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 節目は **4 件（最大 5 件）**に収め、時刻や年号は同じ桁幅（`09:12`, `2024 Q1`）に揃えて右寄せします。

---

## 29. Donut & Gauge Rings / 構成比リング計器（物系統）

### 用途
達成率・カバレッジ・コスト構成比を **3 連の光学リングゲージ（SVG `.ring-fill`）＋数値カウントアップ**で見せる型です。3 カラムの箱並び（3）から視覚的にガラッとリズムを切り替えられます。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"`
- `data-spot-style="frame"` または `"circle"`
- 光の文法: 波紋光（`.lg-ripple`）＋リング充填（`.ring-fill`）

### HTML 構造
```html
<section class="slide arch-donut"
  data-chapter="06"
  data-chapter-label="COVERAGE"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="frame">

  <div class="light-pool" aria-hidden="true"></div>

  <header class="slide-head r-mask">
    <span class="kicker">06 / SYSTEM HEALTH</span>
    <h2>3 領域すべてで目標カバレッジを突破</h2>
  </header>

  <div class="dn-grid">
    <article class="dn-card surface-card spot-item" data-spot-step="1" data-spot-radius="420">
      <div class="dn-ring">
        <svg viewBox="0 0 240 240" width="240" height="240" aria-hidden="true">
          <circle class="ring-track" cx="120" cy="120" r="96" />
          <circle class="ring-fill" pathLength="1" cx="120" cy="120" r="96" style="--p: 0.94; --d: 0.15s" />
        </svg>
        <div class="dn-center"><b><span data-count-to="94">94</span><small>%</small></b></div>
      </div>
      <h3>自動テスト網羅率</h3>
      <p>重要業務パス 142 本の回帰検証を常時自動化</p>
    </article>

    <article class="dn-card surface-card spot-item" data-spot-step="2" data-spot-radius="420">
      <div class="dn-ring">
        <div class="lg-ripple dn-rip" style="--d: 0.4s" aria-hidden="true"></div>
        <svg viewBox="0 0 240 240" width="240" height="240" aria-hidden="true">
          <circle class="ring-track" cx="120" cy="120" r="96" />
          <circle class="ring-fill is-accent" pathLength="1" cx="120" cy="120" r="96" style="--p: 0.88; --d: 0.15s" />
        </svg>
        <div class="dn-center is-accent"><b><span data-count-to="88">88</span><small>%</small></b></div>
      </div>
      <h3>即時承認比率</h3>
      <p>ポリシー自動判定により人手レビュー待機を圧縮</p>
    </article>

    <article class="dn-card surface-card spot-item" data-spot-step="3" data-spot-radius="420">
      <div class="dn-ring">
        <svg viewBox="0 0 240 240" width="240" height="240" aria-hidden="true">
          <circle class="ring-track" cx="120" cy="120" r="96" />
          <circle class="ring-fill" pathLength="1" cx="120" cy="120" r="96" style="--p: 0.99; --d: 0.15s" />
        </svg>
        <div class="dn-center"><b><span data-count-to="99.4" data-count-decimals="1">99.4</span><small>%</small></b></div>
      </div>
      <h3>監査ログ整合率</h3>
      <p>改ざん検証付きストレージへ欠損なく記録</p>
    </article>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-donut .dn-grid {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 290px;
  bottom: 120px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 48px;
}
.arch-donut .dn-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 52px 40px 44px;
}
.arch-donut .dn-ring {
  position: relative;
  width: 240px;
  height: 240px;
  margin-bottom: 40px;
}
.arch-donut .dn-rip {
  inset: 14px;
}
.arch-donut .dn-ring .ring-track {
  fill: none;
  stroke: rgba(var(--spot-rgb), 0.14);
  stroke-width: 12;
}
.arch-donut .dn-ring .ring-fill {
  fill: none;
  stroke: var(--ink);
  stroke-width: 12;
  stroke-linecap: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  transform: rotate(-90deg);
  transform-origin: center;
  transition: stroke-dashoffset 1.15s var(--ease-expo) var(--d, 0.15s);
}
.arch-donut .dn-ring .ring-fill.is-accent {
  stroke: var(--beam-accent);
  filter: drop-shadow(0 0 14px color-mix(in srgb, var(--beam-accent) 45%, transparent));
}
.arch-donut .dn-card.is-lit .ring-fill,
.arch-donut .dn-card.is-past .ring-fill,
.arch-donut.is-overview .ring-fill {
  stroke-dashoffset: calc(1 - var(--p, 0.75));
}
.arch-donut .dn-center {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}
.arch-donut .dn-center b {
  font-family: var(--font-display);
  font-size: 52px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}
.arch-donut .dn-center.is-accent b {
  color: var(--beam-accent);
}
.arch-donut .dn-center small {
  font-size: 22px;
  font-weight: 500;
  margin-left: 4px;
  color: var(--mute);
}
.arch-donut .dn-card h3 {
  font-size: 32px;
  margin: 0 0 14px;
  color: var(--ink);
}
.arch-donut .dn-card p {
  font-size: 22px;
  line-height: 1.6;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 3 つのリングのうち **主役 1 つだけ**を `.is-accent`（`--beam-accent`）にし、残りは白光（`--ink`）で揃えると品格が保てます。
- ステップ点灯と同時にリング弧の充填と `data-count-to` カウントアップが同期して動きます。

---

## 30. Causal / Logic Tree / 因果・課題分解ツリー（物系統）

### 用途
「根本課題 → 3 つの原因 → 具体的な打ち手」や「親目標 → 子施策」の分解構造を、**左から右へ伸びる SVG 曲線（`.trace`）と階層ノード**で順次照射するダイアグラム型です。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"`
- `data-spot-style="frame"` または `"reticle"`
- 光の文法: SVG トレース（`.trace`）＋枠追従光（`frame`）

### HTML 構造
```html
<section class="slide arch-tree"
  data-chapter="07"
  data-chapter-label="LOGIC"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="frame">

  <header class="slide-head r-mask">
    <span class="kicker">07 / ROOT CAUSE TREE</span>
    <h2>リードタイム遅延を 3 つの構造要因へ分解する</h2>
  </header>

  <div class="tr-stage">
    <!-- 左→中→右をつなぐ SVG ベジェ接続線 -->
    <svg class="tr-links" viewBox="0 0 1680 620" aria-hidden="true">
      <path class="tr-path" pathLength="1" d="M 380 310 C 490 310, 490 105, 600 105" />
      <path class="tr-path" pathLength="1" d="M 380 310 C 490 310, 490 310, 600 310" />
      <path class="tr-path" pathLength="1" d="M 380 310 C 490 310, 490 515, 600 515" />
      <path class="tr-path is-hi" pathLength="1" d="M 1040 105 L 1160 105" />
      <path class="tr-path is-hi" pathLength="1" d="M 1040 310 L 1160 310" />
      <path class="tr-path is-hi" pathLength="1" d="M 1040 515 L 1160 515" />
    </svg>

    <!-- 根本ノード -->
    <div class="tr-root surface-card spot-item" data-spot-step="1" data-spot-radius="420">
      <span class="tr-tag">ROOT ISSUE</span>
      <h3>承認完了まで<br>平均 5.4 日</h3>
      <p>現場の着手遅れと手戻りが累積</p>
    </div>

    <!-- 中間：原因 3 つ -->
    <div class="tr-col tr-mid">
      <div class="tr-node surface-card spot-item" data-spot-step="2" data-spot-radius="440">
        <span class="tr-tag">CAUSE 01</span>
        <h4>書式の不統一</h4>
        <p>部門ごとに必須項目が異なり差戻し多発</p>
      </div>
      <div class="tr-node surface-card spot-item" data-spot-step="3" data-spot-radius="440">
        <span class="tr-tag">CAUSE 02</span>
        <h4>承認者の滞留</h4>
        <p>確認依頼がメールに埋もれ平均 42 時間待機</p>
      </div>
      <div class="tr-node surface-card spot-item" data-spot-step="4" data-spot-radius="440">
        <span class="tr-tag">CAUSE 03</span>
        <h4>転記の手作業</h4>
        <p>承認後に 3 システムへ手動で再入力</p>
      </div>
    </div>

    <!-- 右端：打ち手 3 つ（対応原因と同一ステップで同時点灯） -->
    <div class="tr-col tr-leaf">
      <div class="tr-act surface-card spot-item" data-spot-step="2" data-spot-radius="440">
        <b>スキーマ自動検証</b><span>提出前に欠損を即時補完</span>
      </div>
      <div class="tr-act surface-card spot-item" data-spot-step="3" data-spot-radius="440">
        <b>ルール自動承認</b><span>定型 88% を人手不要へ</span>
      </div>
      <div class="tr-act surface-card spot-item" data-spot-step="4" data-spot-radius="440">
        <b>イベント即時同期</b><span>API 連携で転記作業ゼロ</span>
      </div>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-tree .tr-stage {
  position: absolute;
  left: 120px;
  top: 290px;
  width: 1680px;
  height: 620px;
}
.arch-tree .tr-links {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.arch-tree .tr-path {
  fill: none;
  stroke: rgba(var(--spot-rgb), 0.34);
  stroke-width: 2;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  transition: stroke-dashoffset 1.1s var(--ease-expo) 0.25s;
}
.arch-tree .tr-path.is-hi {
  stroke: color-mix(in srgb, var(--beam-accent) 65%, transparent);
  transition-delay: 0.55s;
}
.arch-tree.is-active .tr-path {
  stroke-dashoffset: 0;
}
.arch-tree .tr-root {
  position: absolute;
  left: 0;
  top: 170px;
  width: 380px;
  height: 280px;
  padding: 36px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.arch-tree .tr-root h3 {
  font-size: 38px;
  line-height: 1.25;
  margin: 0 0 14px;
  color: var(--ink);
}
.arch-tree .tr-root p {
  font-size: 20px;
  line-height: 1.5;
  color: var(--mute);
  margin: 0;
}
.arch-tree .tr-tag {
  display: block;
  font-family: var(--font-mono);
  font-size: 14px;
  letter-spacing: 0.16em;
  color: var(--beam-accent);
  margin-bottom: 10px;
}
.arch-tree .tr-col {
  position: absolute;
  top: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.arch-tree .tr-mid {
  left: 600px;
  width: 440px;
}
.arch-tree .tr-leaf {
  left: 1160px;
  width: 520px;
}
.arch-tree .tr-node {
  height: 184px;
  padding: 26px 30px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.arch-tree .tr-node h4 {
  font-size: 28px;
  margin: 0 0 8px;
  color: var(--ink);
}
.arch-tree .tr-node p {
  font-size: 20px;
  line-height: 1.48;
  color: var(--mute);
  margin: 0;
}
.arch-tree .tr-act {
  height: 184px;
  padding: 28px 34px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 10px;
  border-left: 3px solid var(--beam-accent);
}
.arch-tree .tr-act b {
  font-size: 28px;
  color: var(--ink);
}
.arch-tree .tr-act span {
  font-size: 21px;
  color: var(--mute);
}
```

### デザイン上のコツ
- 中間の原因ノードと右側の打ち手ノードに**同じ `data-spot-step`** を割り当てると、原因→打ち手の因果ペアを 1 つの和集合フレームで同時に照らせます。
- 枝数は **3 本**が 1920×1080 ステージの黄金比です。

---

## 31. Optical Split Curtain / Before-After 光スリット比較（物系統）

### 用途
UI 刷新、ワークフロー改善、アーキテクチャ移行の Before / After を、**1 つの大きなステージ内で中央の垂直光スリットを境に対比する**ビジュアル比較型です。メルト比較（5）が数値と時間バー中心なのに対し、こちらは画面構造・体験の違いを見せます。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-start="1"` / `data-spot-overview="true"`
- `data-spot-style="frame"` または `"band"`
- 光の文法: 光スリット＋プリズム光（`.lg-prism`）

### HTML 構造
```html
<section class="slide arch-compare-curtain"
  data-chapter="08"
  data-chapter-label="EVOLUTION"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-overview="true"
  data-spot-style="frame">

  <header class="slide-head r-mask">
    <span class="kicker">08 / EXPERIENCE SHIFT</span>
    <h2>6 画面の往復から、1 画面の完結フローへ</h2>
  </header>

  <div class="cc-frame lg-prism">
    <!-- 左：BEFORE -->
    <div class="cc-pane cc-before spot-item" data-spot-step="1" data-spot-radius="620">
      <span class="cc-badge">BEFORE / 旧運用</span>
      <h3>分断された 6 ツール</h3>
      <ul class="cc-list">
        <li>申請・承認・台帳が別画面で二重入力が発生</li>
        <li>差戻し履歴がチャットに散逸し追跡不可</li>
        <li>1 件あたり平均 28 分の確認コスト</li>
      </ul>
      <div class="cc-meter"><span>手順数</span><b>14 ステップ</b></div>
    </div>

    <!-- 中央：垂直光スリット -->
    <div class="cc-slit" aria-hidden="true"><span>VS</span></div>

    <!-- 右：AFTER -->
    <div class="cc-pane cc-after spot-item" data-spot-step="2" data-spot-radius="620">
      <span class="cc-badge is-accent">AFTER / 新基盤</span>
      <h3>単一コンソール完結</h3>
      <ul class="cc-list">
        <li>入力と同時に自動チェックと差分ハイライト</li>
        <li>承認証跡と同期結果を同一タイムラインで閲覧</li>
        <li>1 件あたり平均 2.4 分で完了（−91%）</li>
      </ul>
      <div class="cc-meter is-accent"><span>手順数</span><b><span data-count-from="14" data-count-to="3">3</span> ステップ</b></div>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-compare-curtain .cc-frame {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 284px;
  bottom: 112px;
  display: grid;
  grid-template-columns: 1fr 2px 1fr;
  border-radius: var(--radius-card);
  background: var(--surface);
  box-shadow: 0 0 0 1px var(--surface-border);
  overflow: hidden;
}
.arch-compare-curtain .cc-slit {
  position: relative;
  background: linear-gradient(180deg, transparent 0%, var(--beam-accent) 22%, var(--ink) 50%, var(--beam-accent) 78%, transparent 100%);
  box-shadow: 0 0 28px 4px color-mix(in srgb, var(--beam-accent) 45%, transparent);
  transform: scaleY(0);
  transition: transform 0.9s var(--ease-expo) 0.2s;
}
.arch-compare-curtain.is-active .cc-slit {
  transform: scaleY(1);
}
.arch-compare-curtain .cc-slit span {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  padding: 10px 14px;
  border-radius: var(--radius-pill);
  background: var(--slide-bg);
  border: 1px solid var(--beam-accent);
  font-family: var(--font-mono);
  font-size: 14px;
  letter-spacing: 0.14em;
  color: var(--beam-accent);
}
.arch-compare-curtain .cc-pane {
  padding: 56px 64px;
  display: flex;
  flex-direction: column;
}
.arch-compare-curtain .cc-after {
  background: radial-gradient(120% 80% at 50% 0%, rgba(var(--spot-rgb), 0.10) 0%, transparent 65%);
}
.arch-compare-curtain .cc-badge {
  align-self: flex-start;
  font-family: var(--font-mono);
  font-size: 15px;
  letter-spacing: 0.18em;
  padding: 6px 14px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--hair);
  color: var(--mute);
  margin-bottom: 28px;
}
.arch-compare-curtain .cc-badge.is-accent {
  border-color: color-mix(in srgb, var(--beam-accent) 60%, transparent);
  color: var(--beam-accent);
}
.arch-compare-curtain .cc-pane h3 {
  font-size: 42px;
  margin: 0 0 32px;
  color: var(--ink);
}
.arch-compare-curtain .cc-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 22px;
}
.arch-compare-curtain .cc-list li {
  position: relative;
  padding-left: 26px;
  font-size: 24px;
  line-height: 1.55;
  color: var(--mute);
}
.arch-compare-curtain .cc-after .cc-list li {
  color: var(--ink);
}
.arch-compare-curtain .cc-list li::before {
  content: "";
  position: absolute;
  left: 0;
  top: 15px;
  width: 10px;
  height: 2px;
  background: var(--hair);
}
.arch-compare-curtain .cc-after .cc-list li::before {
  background: var(--beam-accent);
}
.arch-compare-curtain .cc-meter {
  margin-top: auto;
  padding-top: 28px;
  border-top: 1px solid var(--hair);
  display: flex;
  align-items: baseline;
  justify-content: space-between;
}
.arch-compare-curtain .cc-meter > span {
  font-size: 20px;
  color: var(--mute);
}
.arch-compare-curtain .cc-meter b {
  font-family: var(--font-display);
  font-size: 46px;
  font-variant-numeric: tabular-nums;
  color: var(--mute);
}
.arch-compare-curtain .cc-meter.is-accent b {
  color: var(--beam-accent);
}
```

### デザイン上のコツ
- 左右の箇条書きは**必ず同じ項目数（3 行）**に揃え、対応関係が一目で対比できるようにします。

---

## 32. Multi-Device Showcase / マルチデバイス紹介（物系統）

### 用途
デスクトップ Web アプリとモバイル端末（または通知・現場用ビュー）を**重なり合う 2 台の光学エッジライトフレーム**で配置し、右側の 3 コールアウトと連動照射するプロダクト紹介型です。デモ枠（9）のバリエーションとして機能します。

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"`
- `data-spot-style="frame"`
- 光の文法: 縁光（`.lg-rim`）＋枠追従光（`frame`）

### HTML 構造
```html
<section class="slide arch-devices"
  data-chapter="09"
  data-chapter-label="PRODUCT"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="frame">

  <div class="light-pool" aria-hidden="true"></div>

  <header class="slide-head r-mask">
    <span class="kicker">09 / CROSS-DEVICE</span>
    <h2>デスクの俯瞰と、現場の 1 タップ承認を同期</h2>
  </header>

  <div class="dv-stage">
    <!-- デスクトップ画面フレーム -->
    <div class="dv-desktop lg-rim spot-item" data-spot-step="1,3" data-spot-radius="580">
      <div class="dv-bar" aria-hidden="true"><i></i><i></i><i></i><span>workspace.internal / overview</span></div>
      <div class="dv-screen">
        <div class="dv-mock-grid">
          <div class="dv-mock-kpi"><span>ACTIVE</span><b>48</b></div>
          <div class="dv-mock-kpi"><span>SLA</span><b>99.4%</b></div>
          <div class="dv-mock-kpi"><span>QUEUE</span><b>0</b></div>
        </div>
        <div class="dv-mock-rows">
          <div class="dv-mock-row is-on"><i></i><span>Q4 予算申請 #408</span><em>自動検証済</em></div>
          <div class="dv-mock-row"><i></i><span>権限付与 #409</span><em>承認完了</em></div>
          <div class="dv-mock-row"><i></i><span>基盤更新 #410</span><em>同期完了</em></div>
        </div>
      </div>
    </div>

    <!-- 重なるモバイル端末フレーム -->
    <div class="dv-mobile spot-item" data-spot-step="2,3" data-spot-radius="340">
      <div class="dv-notch" aria-hidden="true"></div>
      <div class="dv-mscreen">
        <span class="dv-mtag">APPROVAL</span>
        <h4>#408 予算申請</h4>
        <p>差分検証パス済み。<br>ワンタップで即時反映。</p>
        <div class="dv-mbtn">承認して同期</div>
      </div>
    </div>
  </div>

  <aside class="dv-notes">
    <div class="dv-note surface-card spot-item" data-spot-step="1" data-spot-radius="360">
      <span>01 / DESKTOP</span>
      <h4>全体状況の即時俯瞰</h4>
      <p>全案件の進行と異常を 1 画面でモニタリング</p>
    </div>
    <div class="dv-note surface-card spot-item" data-spot-step="2" data-spot-radius="360">
      <span>02 / MOBILE</span>
      <h4>外出先からの 3 秒承認</h4>
      <p>要約とリスク判定だけを手元にプッシュ通知</p>
    </div>
    <div class="dv-note surface-card spot-item" data-spot-step="3" data-spot-radius="360">
      <span>03 / REALTIME SYNC</span>
      <h4>状態ズレゼロの双方向同期</h4>
      <p>モバイル承認の瞬間にデスクトップ台帳へ反映</p>
    </div>
  </aside>
</section>
```

### 専用 CSS スニペット
```css
.arch-devices .dv-stage {
  position: absolute;
  left: 120px;
  top: 280px;
  width: 1120px;
  height: 670px;
}
.arch-devices .dv-desktop {
  position: absolute;
  left: 0;
  top: 12px;
  width: 820px;
  height: 580px;
  border-radius: var(--radius-card);
  background: var(--surface);
  box-shadow: var(--edge-light), 0 32px 80px rgba(0, 0, 0, 0.55);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.arch-devices .dv-bar {
  height: 48px;
  padding: 0 22px;
  display: flex;
  align-items: center;
  gap: 8px;
  border-bottom: 1px solid var(--hair);
}
.arch-devices .dv-bar i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: rgba(var(--spot-rgb), 0.25);
}
.arch-devices .dv-bar span {
  margin-left: 14px;
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--mute);
}
.arch-devices .dv-screen {
  flex: 1;
  padding: 36px;
  display: flex;
  flex-direction: column;
  gap: 28px;
}
.arch-devices .dv-mock-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}
.arch-devices .dv-mock-kpi {
  padding: 20px 24px;
  border-radius: var(--radius-sm);
  background: rgba(var(--spot-rgb), 0.04);
  box-shadow: 0 0 0 1px var(--hair);
}
.arch-devices .dv-mock-kpi span {
  display: block;
  font-family: var(--font-mono);
  font-size: 13px;
  letter-spacing: 0.14em;
  color: var(--mute);
  margin-bottom: 8px;
}
.arch-devices .dv-mock-kpi b {
  font-size: 40px;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}
.arch-devices .dv-mock-rows {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.arch-devices .dv-mock-row {
  display: grid;
  grid-template-columns: 12px 1fr auto;
  align-items: center;
  gap: 18px;
  padding: 18px 22px;
  border-radius: var(--radius-sm);
  background: rgba(var(--spot-rgb), 0.03);
  border: 1px solid var(--hair);
  font-size: 20px;
  color: var(--mute);
}
.arch-devices .dv-mock-row.is-on {
  border-color: color-mix(in srgb, var(--beam-accent) 48%, transparent);
  color: var(--ink);
}
.arch-devices .dv-mock-row i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--hair);
}
.arch-devices .dv-mock-row.is-on i {
  background: var(--beam-accent);
}
.arch-devices .dv-mock-row em {
  font-style: normal;
  font-family: var(--font-mono);
  font-size: 16px;
}
.arch-devices .dv-mobile {
  position: absolute;
  right: 0;
  bottom: 0;
  width: 276px;
  height: 510px;
  border-radius: 34px;
  background: var(--slide-bg);
  box-shadow: var(--edge-light), 0 36px 90px rgba(0, 0, 0, 0.78);
  padding: 20px 24px 28px;
  display: flex;
  flex-direction: column;
}
.arch-devices .dv-notch {
  width: 96px;
  height: 14px;
  border-radius: 999px;
  background: rgba(var(--spot-rgb), 0.14);
  margin: 0 auto 36px;
}
.arch-devices .dv-mscreen {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.arch-devices .dv-mtag {
  font-family: var(--font-mono);
  font-size: 13px;
  letter-spacing: 0.18em;
  color: var(--beam-accent);
  margin-bottom: 14px;
}
.arch-devices .dv-mscreen h4 {
  font-size: 28px;
  margin: 0 0 14px;
  color: var(--ink);
}
.arch-devices .dv-mscreen p {
  font-size: 19px;
  line-height: 1.6;
  color: var(--mute);
  margin: 0;
}
.arch-devices .dv-mbtn {
  margin-top: auto;
  padding: 16px;
  border-radius: var(--radius-sm);
  text-align: center;
  font-size: 19px;
  font-weight: 700;
  color: var(--slide-bg);
  background: var(--beam-accent);
}
.arch-devices .dv-notes {
  position: absolute;
  left: 1300px;
  right: 120px;
  top: 292px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.arch-devices .dv-note {
  padding: 26px 30px;
}
.arch-devices .dv-note span {
  display: block;
  font-family: var(--font-mono);
  font-size: 14px;
  letter-spacing: 0.16em;
  color: var(--beam-accent);
  margin-bottom: 8px;
}
.arch-devices .dv-note h4 {
  font-size: 26px;
  margin: 0 0 8px;
  color: var(--ink);
}
.arch-devices .dv-note p {
  font-size: 20px;
  line-height: 1.5;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 実際のスクリーンショット画像がある場合は `.dv-screen` と `.dv-mscreen` の中身を `<img src="data:image/png;base64,..." alt="...">` に差し替えてそのまま使えます。
- Step 3 で `data-spot-step="1,3"`（デスクトップ）と `data-spot-step="2,3"`（モバイル）の両方が点灯し、双方向同期を視覚的に示せます。

---

## クイック選択ガイド（23〜32）

| 伝えたいこと | 使う型 | 系統 | 推奨ビーム / 進行 |
| :--- | :--- | :--- | :--- |
| 雑誌・建築展風の品格ある表紙 | 23 エディトリアル表紙 | 言葉 | 時間差 |
| 1 枚目から決定的数値で掴む表紙 | 24 数値表紙 | 言葉 | 時間差（カウントアップ） |
| 連続データの推移と転換点 | 25 折れ線推移 | 構造 | `reticle` / 手動 |
| 競合比較・優先度マトリクス | 26 2×2象限 | 構造 | `reticle` / 手動 |
| 段階的な絞り込みと歩留まり | 27 ファネル | 構造 | `band` / 手動 |
| 時刻・年表・インシデント経緯 | 28 縦タイムライン | 構造 | `spotlight-cone` / 手動 |
| 達成率・構成比の並列計器 | 29 構成比リング | 物 | `frame` / 手動 |
| 根本課題 → 要因 → 打ち手の分解 | 30 因果ツリー | 物 | `frame` / 手動 |
| 体験や構造の Before / After 対比 | 31 光学スプリット比較 | 物 | `frame` / 手動 |
| PC ＋モバイルのクロスデバイス体験 | 32 マルチデバイス | 物 | `frame` / 手動 |
