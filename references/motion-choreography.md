# Motion & Lighting Choreography Reference

1920×1080固定ステージの黒背景スライドに「洗練された動き」と「光学的な光の演出」を与えるための、コピー＆ペースト可能な CSS＋HTML スニペット集。

---

## 0. 共通インターフェース契約（Common Interface Contract）

### 発火と `R` キーリプレイ保証
すべてのアニメーションは **`.slide.visible` が付与された瞬間にのみ開始** し、非表示状態（`.slide:not(.visible)`）では初期状態に戻る設計にする。これにより、プレゼン中の `R` キーリプレイで確実に再再生できる。

```js
// R キーリプレイの標準実装（スライドコントローラ側）
function replayCurrentSlide(slideEl) {
  slideEl.classList.remove('visible');
  void slideEl.offsetWidth; // Reflow を強制して CSS transition / animation を初期化
  slideEl.classList.add('visible');
}
```

### 参照する `viewport-base.css` トークン
本リファレンスの全スニペットは `viewport-base.css` のカスタムプロパティを参照し、未定義時にも破綻しないフォールバック値を併記している。

| トークン | 既定値（フォールバック） | 用途 |
| :--- | :--- | :--- |
| `--spot-rgb` | `223, 232, 255` | スポットライト・環境光・エッジ発光の基準 RGB（寒色白光） |
| `--beam-accent` | `#ffd23f` | 強調ビーム・核心ノード・命中コアのアクセント色 |
| `--ink` | `#f7f8f8` | 主テキスト・高輝度エッジ・点灯済み要素 |
| `--mute` | `#9a9fa8` | 補足ラベル・補助テキスト |
| `--hair` | `rgba(255, 255, 255, 0.11)` | 極細罫線・カードのベース枠線 |
| `--ease-out-expo` | `cubic-bezier(0.16, 1, 0.3, 1)` | 標準のリビール・収束イージング |
| `--dim-opacity` | `0.14` | 未点灯要素（`.lit`）の待機時不透明度 |

---

## 1. 環境光プール（Ambient Light Pools）

黒背景（`#08090a` 等）に奥行きと時間経過・心理的トーンを与える極薄の放射状グラデーション群。スライド直下に配置し、必ず `pointer-events: none` と `z-index: 0` を維持する。

### 使い分けマップ
- **`.light-dawn`**: 左から右へ光が差し込む「夜明け・転換点・導入」のスライド
- **`.light-noon`**: 上部から全体へ大きく広がる「全体像・解決・開放感」のスライド
- **`.light-horizon`**: 水平線（地平線）のように下半分を切り落として横へ広がる「展望・ロードマップ・結び」
- **`.light-pool`**: 上部中央から控えめに落ちる「見出し・数値の集中スポット」
- **`.light-calm`**: 右寄り・背景に静かに灯る「余韻・まとめ・落ち着いた対比」

### CSS
```css
/* ===== 1. Ambient Light Pools ===== */
.light-dawn,
.light-noon,
.light-horizon,
.light-pool,
.light-calm {
  position: absolute;
  pointer-events: none;
  z-index: 0;
  opacity: 0;
  border-radius: 50%;
  will-change: transform, opacity;
}

/* 夜明け：左外から右へ滑り込む楕円光 */
.light-dawn {
  left: 820px;
  top: 180px;
  width: 1300px;
  height: 900px;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.14) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.04) 45%,
    transparent 72%
  );
  transform: translateX(-620px);
}
.slide.visible .light-dawn {
  opacity: 1;
  transform: none;
  transition:
    opacity 1.2s ease-out var(--d, 1.7s),
    transform 1.7s cubic-bezier(0.5, 0, 0.15, 1) var(--d, 1.7s);
}

/* 正午：上部から全体へ大きく膨らむ開放光 */
.light-noon {
  left: -200px;
  top: -420px;
  width: 2100px;
  height: 1500px;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.13) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.04) 42%,
    transparent 70%
  );
  transform: scale(0.3);
}
.slide.visible .light-noon {
  opacity: 1;
  transform: none;
  transition:
    opacity 1.4s ease-out var(--d, 0.9s),
    transform 1.9s cubic-bezier(0.2, 0.7, 0.2, 1) var(--d, 0.9s);
}

/* 地平線：下半分をクリップして水平方向へ広がる光 */
.light-horizon {
  left: 160px;
  top: 340px;
  width: 1600px;
  height: 600px;
  border-radius: 0;
  background: radial-gradient(
    ellipse at 50% 50%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.16) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.05) 45%,
    transparent 72%
  );
  clip-path: inset(0 0 50% 0);
  transform: scaleX(0.4);
}
.slide.visible .light-horizon {
  opacity: 1;
  transform: none;
  transition:
    opacity 1.6s ease-out var(--d, 2.1s),
    transform 2s cubic-bezier(0.2, 0.7, 0.2, 1) var(--d, 2.1s);
}

/* 天井プール：上部から静かに落ちる控えめな光溜まり */
.light-pool {
  left: 700px;
  top: -60px;
  width: 1000px;
  height: 320px;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.15) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.04) 50%,
    transparent 74%
  );
}
.slide.visible .light-pool {
  opacity: 0.7;
  transition: opacity 1s ease-out var(--d, 0.6s);
}

/* 静穏：背景にそっと灯る安定した環境光 */
.light-calm {
  left: 860px;
  top: 140px;
  width: 1100px;
  height: 760px;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.11) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.03) 48%,
    transparent 72%
  );
}
.slide.visible .light-calm {
  opacity: 1;
  transition: opacity 1.3s ease-out var(--d, 2.2s);
}
```

### HTML
```html
<section class="slide">
  <!-- 背景レイヤー：1スライドにつき基本1つ -->
  <div class="light-dawn" style="--d: 1.4s" aria-hidden="true"></div>
  <!-- 前面コンテンツ（z-index: 1 以上） -->
  <div class="slide-body" style="position: relative; z-index: 1;">
    ...
  </div>
</section>
```

---

## 2. 自動スポットライト走査（Auto Light Choreography）

視線誘導を光そのもので演出する自動コレオグラフィ。後述の `.lit`（要素の点灯遅延）とタイミングを合わせることで、「光が当たった瞬間にコンテンツが浮かび上がる」光学的連動を作れる。

> **重要**: `data-spot-mode="manual"` が付与されたスライドでは、手動カーソル／スポットライトとの干渉を防ぐため自動的に無効化される（セクション6参照）。

### CSS
```css
/* ===== 2. Auto Light Choreography ===== */
.spot-sweep,
.spot-scan,
.spot-ebb,
.spot-drift {
  position: absolute;
  pointer-events: none;
  z-index: 0;
  opacity: 0;
  will-change: transform, opacity;
}

/* 2-1. .spot-sweep: 3カラムを左→中→右と5秒かけてなめ、最後に全体へ広がる */
.spot-sweep {
  left: -60px;
  top: 200px;
  width: 900px;
  height: 680px;
  border-radius: 50%;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.18) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.06) 44%,
    transparent 72%
  );
}
.slide.visible .spot-sweep {
  animation: spot-sweep-kf 5s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.2s) both;
}
@keyframes spot-sweep-kf {
  0%        { opacity: 0;    transform: none; }
  14%, 28%  { opacity: 1;    transform: none; }
  42%, 52%  { opacity: 1;    transform: translateX(560px); }
  68%, 78%  { opacity: 1;    transform: translateX(1120px); }
  100%      { opacity: 0.55; transform: translateX(560px) scaleX(2); }
}

/* 2-2. .spot-scan: 上から下へ横帯の光が走査する */
.spot-scan {
  left: 0;
  top: 200px;
  width: 1920px;
  height: 420px;
  background: linear-gradient(
    180deg,
    transparent 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.04) 24%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.14) 50%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.04) 76%,
    transparent 100%
  );
}
.slide.visible .spot-scan {
  animation: spot-scan-kf 3.6s ease-in-out var(--d, 1.9s) both;
}
@keyframes spot-scan-kf {
  0%   { opacity: 0; transform: none; }
  15%  { opacity: 1; }
  80%  { opacity: 1; transform: translateY(560px); }
  100% { opacity: 0; transform: translateY(620px); }
}

/* 2-3. .spot-ebb: 左の図から右の要点リストへ光が潮のように移る
   ※右→左へ逆走させたい場合は style="--ebb-start-x: 820px; --ebb-dx: -820px;" を指定 */
.spot-ebb {
  left: var(--ebb-start-x, 0px);
  top: 180px;
  width: 1100px;
  height: 840px;
  border-radius: 50%;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.16) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.05) 46%,
    transparent 72%
  );
}
.slide.visible .spot-ebb {
  animation: spot-ebb-kf 4.2s ease-in-out var(--d, 0.2s) both;
}
@keyframes spot-ebb-kf {
  0%       { opacity: 0;    transform: none; }
  15%, 34% { opacity: 1;    transform: none; }
  52%      { opacity: 0.35; transform: none; }
  100%     { opacity: 0.6;  transform: translateX(var(--ebb-dx, 860px)); }
}

/* 2-4. .spot-drift: 左ペイン→右ペイン→中央ワイドへ漂う */
.spot-drift {
  left: 0;
  top: 140px;
  width: 1060px;
  height: 760px;
  border-radius: 50%;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.17) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.05) 45%,
    transparent 72%
  );
}
.slide.visible .spot-drift {
  animation: spot-drift-kf 5s ease-in-out var(--d, 0.2s) both;
}
@keyframes spot-drift-kf {
  0%       { opacity: 0;   transform: none; }
  15%, 45% { opacity: 1;   transform: none; }
  72%, 82% { opacity: 1;   transform: translateX(860px); }
  100%     { opacity: 0.6; transform: translateX(430px) scaleX(1.6); }
}
```

### HTML（3カラム `.spot-sweep` + `.lit` 連動例）
```html
<section class="slide">
  <div class="spot-sweep" aria-hidden="true"></div>
  <div class="cols-3" style="position: relative; z-index: 1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 36px;">
    <article class="card lit" style="--d: 0.6s"><h3>1. 課題</h3><p>...</p></article>
    <article class="card lit" style="--d: 2.0s"><h3>2. 設計</h3><p>...</p></article>
    <article class="card lit" style="--d: 3.3s"><h3>3. 成果</h3><p>...</p></article>
  </div>
</section>
```

---

## 3. 段階的リビール & 発光（Reveal & Illumination）

### 役割分担（リビール 8 種）
- **`.r`**（既定）: 画面に「新しく登場する」見出し・本文・カード。`--i`（整数インデックス）で 0.12s 刻み，または `--d`（秒数を直接指定。`--d: 0.55s`）のスタッガー上昇フェードイン。`viewport-base.css` に定義済み。
- **`.r-mask`**: 透明な境界から下から上へせり出すマスク出現（Keynote 風の主見出し向け。`viewport-base.css` 内包済み）。
- **`.r-wipe`**: 左から右へスリットで開く水平ワイプ（横帯・見出しライン・図表の展開。`viewport-base.css` 内包済み）。
- **`.r-focus`**: 光学レンズのピントが合うように `blur(12px) + scale(1.035)` から鮮明に収束（結論の一文・象徴ビジュアル向け。`viewport-base.css` 内包済み）。
- **`.r-track`**: 広がった字間（`0.24em`）が静かに引き締まるキネティック・トラッキング（章扉・アイブロウ向け。`--track-end` で着地字間を指定可。`viewport-base.css` 内包済み）。
- **`.r-scale`**: 中心から静かに等倍へ浮き上がるスケールイン（`0.92 → 1`。カード・デバイス枠向け。`viewport-base.css` 内包済み）。
- **`.r-slide-x`**: 横方向（`--dx`、既定 `-32px`）からの方向付きスライドイン（左右対比・サイド注釈向け。`viewport-base.css` 内包済み）。
- **`.lit`**: 最初から配置は見えており（`opacity: var(--dim-opacity, 0.14)`）、スポットライトや説明順に連動して `--d` 秒後に `opacity: 1` へ点灯する要素。
- **`.spot-glow-border`**: カードやパネルに付与。照射中（`.is-lit`）に輪郭と上端ハイライトだけが光学的に微発光するエッジライト。

### CSS
```css
/* ===== 3. Reveal & Illumination ===== */

/* 3-1. .r: --i によるスタッガー上昇フェードイン */
.r {
  opacity: 0;
  transform: translateY(22px);
  will-change: transform, opacity;
}
.slide.visible .r {
  opacity: 1;
  transform: none;
  transition:
    opacity 0.6s ease-out var(--d, calc(var(--i, 0) * 0.12s)),
    transform 0.6s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, calc(var(--i, 0) * 0.12s));
}

/* 3-2. .lit: 暗待機（0.14）→ 点灯（1.0） */
.lit {
  opacity: var(--dim-opacity, 0.14);
  will-change: opacity;
}
.slide.visible .lit {
  opacity: 1;
  transition: opacity 0.8s ease-out var(--d, 0s);
}

/* 3-3. .spot-glow-border: 照射中 (.is-lit) の輪郭だけが光学的に微発光するエッジライト */
.spot-glow-border {
  border: 1px solid var(--hair, rgba(255, 255, 255, 0.11));
  box-shadow: 0 0 0 0 rgba(var(--spot-rgb, 223, 232, 255), 0);
  transition:
    border-color 0.45s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)),
    box-shadow 0.45s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)),
    background-color 0.45s ease;
}
.spot-glow-border.is-lit,
.slide.visible .spot-glow-border.is-lit {
  border-color: rgba(var(--spot-rgb, 223, 232, 255), 0.42);
  box-shadow:
    inset 0 1px 0 0 rgba(var(--spot-rgb, 223, 232, 255), 0.55),
    0 -1px 0 0 rgba(var(--spot-rgb, 223, 232, 255), 0.25),
    0 0 36px -6px rgba(var(--spot-rgb, 223, 232, 255), 0.32);
}

/* 強調アクセント版（--beam-accent で縁取る場合） */
.spot-glow-border.is-lit.is-accent {
  border-color: color-mix(in srgb, var(--beam-accent, #ffd23f) 55%, transparent);
  box-shadow:
    inset 0 1px 0 0 color-mix(in srgb, var(--beam-accent, #ffd23f) 70%, transparent),
    0 0 36px -6px color-mix(in srgb, var(--beam-accent, #ffd23f) 34%, transparent);
}
```

### HTML
```html
<header>
  <p class="eyebrow r-track" style="--i: 0; --track-end: 0.16em">ARCHITECTURE</p>
  <h2 class="r-mask" style="--i: 1">光と順序で視線を導く</h2>
</header>

<div class="grid-3">
  <div class="card lit spot-glow-border is-lit" style="--d: 0.7s">
    <h3>フォーカス中のカード</h3>
    <p>上端1pxのスペキュラと外周の極薄グローで輪郭が浮かび上がる。</p>
  </div>
  <div class="card lit spot-glow-border" style="--d: 1.5s">
    <h3>待機カード</h3>
    <p>手動スポットライトや順次ハイライトで .is-lit を切り替える。</p>
  </div>
</div>
```

> **使い分けの目安**: 1 スライドに混ぜるリビールは **2 系統まで**（例：アイブロウは `.r-track`＋見出しは `.r-mask`、本文群は `.r` または `.lit`）。すべての要素を別々の動きにしない。

---

## 4. 図形組み替え・集約モーション（Shape Morph & Gathering）

データの構造変化・ツール統合・工数削減・スケジュール整列といった「抽象的な成果」を、言葉ではなく物理的な動きで直感させる6つのパターン。

### 4-1. `.mv`（散らばった要素が定位置へ収束）
各要素に開始オフセット `--x`, `--y`、初期回転 `--a`、遅延 `--d`、初期不透明度 `--o`（既定 `0`）を指定する。

```css
.mv {
  transform: translate(var(--x, 0px), var(--y, 0px)) rotate(var(--a, 0deg));
  opacity: var(--o, 0);
  will-change: transform, opacity;
}
.slide.visible .mv {
  transform: none;
  opacity: 1;
  transition:
    opacity 0.4s ease-out calc(var(--d, 0s) - 0.05s),
    transform 1.1s cubic-bezier(0.65, 0, 0.15, 1) var(--d, 0s);
}
```

```html
<div class="cluster">
  <div class="chip mv" style="--x: -180px; --y: -90px; --a: -14deg; --d: 0.5s">ログ</div>
  <div class="chip mv" style="--x: 210px; --y: -60px; --a: 11deg; --d: 0.65s">議事録</div>
  <div class="chip mv" style="--x: -120px; --y: 130px; --a: 8deg; --d: 0.8s">チケット</div>
</div>
```

### 4-2. `.fly`（複数ツール・アイコンが1つのウィンドウへ吸い込まれる）
周辺に散在するツールアイコン（`--x`, `--y`, `--a`, インデックス `--j`）が、中央の統合ウィンドウ内の定位置へ順番に吸い込まれる演出。

```css
.fly {
  transform: translate(var(--x, 0px), var(--y, 0px)) rotate(var(--a, 0deg));
  opacity: 0;
  will-change: transform, opacity;
}
.slide.visible .fly {
  transform: none;
  opacity: 1;
  transition:
    opacity 0.3s ease-out var(--fly-fade, 1.75s),
    transform 1.15s cubic-bezier(0.65, 0, 0.15, 1) calc(var(--fly-base, 1.8s) + var(--j, 0) * 0.1s);
}
```

```html
<div class="unified-window">
  <div class="tool-badge fly" style="--x: -420px; --y: -220px; --a: -18deg; --j: 0">Slack</div>
  <div class="tool-badge fly" style="--x: 460px;  --y: -180px; --a: 15deg;  --j: 1">Notion</div>
  <div class="tool-badge fly" style="--x: -380px; --y: 260px;  --a: 12deg;  --j: 2">Jira</div>
  <div class="tool-badge fly" style="--x: 410px;  --y: 240px;  --a: -10deg; --j: 3">Sheets</div>
</div>
```

### 4-3. `.rods`（旧バーが左へ圧縮され、新バーが光って差し込まれる比較）
「従来の作業を圧縮し、空いた余白へ新しい価値（高輝度バー）が差し込まれる」演出。各バー `b` に連番 `--k`（0〜47程度）を与える。

```css
.rods {
  position: relative;
  width: 100%;
  height: 260px;
  overflow: hidden;
}
.rods b {
  position: absolute;
  top: 15px;
  left: calc(120px + var(--k, 0) * 35.5px);
  width: 11px;
  height: 230px;
  border-radius: 3px;
  will-change: transform, opacity;
}
/* 旧バー：最初は広間隔で並び、1.7s 後に左へギュッと圧縮される */
.rods b.old {
  background: rgba(var(--spot-rgb, 223, 232, 255), 0.24);
  transform: translateX(calc(var(--k, 0) * 34.5px));
}
.slide.visible .rods b.old {
  transform: none;
  background: rgba(var(--spot-rgb, 223, 232, 255), 0.16);
  transition:
    transform 1.1s cubic-bezier(0.65, 0, 0.15, 1) var(--d, 1.7s),
    background-color 0.8s ease var(--d, 1.7s);
}
/* 新バー：右外（900px）から光って差し込まれる */
.rods b.new {
  background: var(--ink, #f7f8f8);
  box-shadow: 0 0 18px 2px rgba(var(--spot-rgb, 223, 232, 255), 0.45);
  opacity: 0;
  transform: translateX(900px);
}
.slide.visible .rods b.new {
  opacity: 1;
  transform: none;
  transition:
    opacity 0.35s ease-out calc(2.1s + (var(--k, 25) - 25) * 0.03s),
    transform 0.95s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) calc(2.1s + (var(--k, 25) - 25) * 0.03s);
}
```

```html
<div class="rods" aria-label="工数圧縮と新施策の投入比較">
  <!-- 旧バー群（k = 0..24） -->
  <b class="old" style="--k: 0"></b>
  <b class="old" style="--k: 1"></b>
  <!-- ... -->
  <!-- 新バー群（k = 25..44） -->
  <b class="new" style="--k: 25"></b>
  <b class="new" style="--k: 26"></b>
</div>
```

### 4-4. `.melt`（長い所要時間バーが 6px の光の筋へ溶けて縮む Before/After）
点線のゴースト枠（`.gh`）を残したまま、実体バー `.melt` が `--w` から `6px` の鋭い光の筋へ凝縮する演出（例：数時間 → 数秒）。

```css
.melt-row {
  position: relative;
  height: 44px;
  display: flex;
  align-items: center;
}
/* 元の長さを示す破線ゴースト */
.melt-row .gh {
  position: absolute;
  left: 0;
  top: 0;
  width: var(--w, 720px);
  height: 44px;
  border: 1px dashed var(--hair, rgba(255, 255, 255, 0.16));
  border-radius: 6px;
}
/* 溶けて 6px の光の筋になるバー */
.melt {
  position: relative;
  width: var(--w, 720px);
  height: 44px;
  border-radius: 6px;
  background: rgba(var(--spot-rgb, 223, 232, 255), 0.22);
  border: 1px solid rgba(var(--spot-rgb, 223, 232, 255), 0.35);
}
.slide.visible .melt {
  animation: melt-shrink 2s cubic-bezier(0.7, 0, 0.15, 1) var(--d, 1.2s) both;
}
@keyframes melt-shrink {
  0%, 25% {
    width: var(--w, 720px);
    background: rgba(var(--spot-rgb, 223, 232, 255), 0.22);
    box-shadow: none;
  }
  100% {
    width: 6px;
    background: var(--ink, #f7f8f8);
    border-color: var(--ink, #f7f8f8);
    box-shadow: 0 0 36px 8px rgba(var(--spot-rgb, 223, 232, 255), 0.5);
  }
}
```

```html
<div class="melt-row" style="--w: 760px;">
  <div class="gh" aria-hidden="true"></div>
  <div class="melt" style="--w: 760px; --d: 1.1s;"></div>
</div>
```

### 4-5. `.cal`（バラバラの作業バーが 5×8 カレンダー格子に整列）
無秩序に散らばっていたタスクバーが、5行×8列のカレンダー格子に一斉に整列する演出。各セルに初期位置 `--x`, `--y`、初期幅倍率 `--s`、最終幅倍率 `--e`（既定 `1`）、連番 `--k` を設定する。

```css
.cal-grid {
  display: grid;
  grid-template-columns: repeat(8, 122px);
  grid-template-rows: repeat(5, 54px);
  gap: 12px;
}
.cal {
  width: 122px;
  height: 54px;
  border-radius: 6px;
  background: rgba(var(--spot-rgb, 223, 232, 255), 0.14);
  border: 1px solid var(--hair, rgba(255, 255, 255, 0.14));
  transform-origin: 0 0;
  will-change: transform;
}
.slide.visible .cal {
  animation: cal-align 3s cubic-bezier(0.65, 0, 0.15, 1) calc(0.2s + var(--k, 0) * 0.012s) both;
}
@keyframes cal-align {
  0%, 48% {
    transform: translate(var(--x, 0px), var(--y, 0px)) scale(var(--s, 1.4), 0.9);
  }
  100% {
    transform: scaleX(var(--e, 1));
  }
}
```

```html
<div class="cal-grid">
  <div class="cal" style="--k: 0; --x: 180px; --y: 90px; --s: 1.8; --e: 1;"></div>
  <div class="cal" style="--k: 1; --x: -140px; --y: 160px; --s: 0.7; --e: 0.85;"></div>
  <!-- 5×8 = 40セルまで任意に配置 -->
</div>
```

### 4-6. `.tick`（SVG `pathLength="1"` チェックマーク描画）
パス長を手計算せずに `pathLength="1"` だけで確実にストローク描画する完了演出。

```css
.tick {
  fill: none;
  stroke: var(--ink, #f7f8f8);
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
}
.slide.visible .tick {
  stroke-dashoffset: 0;
  transition: stroke-dashoffset 0.5s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.6s);
}
```

```html
<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true">
  <path class="tick" pathLength="1" d="M4.5 12.5 L9.5 17.5 L19.5 6.5" style="--d: 0.9s" />
</svg>
```

### 4-7. `.trace`（SVG パス光跡トレース）
折れ線グラフ・アーキテクチャ接続線・因果ツリーの枝を、`pathLength="1"` で左から右（または始点→終点）へ光の線として描く演出。

```css
.trace {
  fill: none;
  stroke: var(--beam-accent, #ffd23f);
  stroke-width: var(--sw, 3);
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  filter: drop-shadow(0 0 12px color-mix(in srgb, var(--beam-accent, #ffd23f) 55%, transparent));
}
.slide.visible .trace {
  stroke-dashoffset: 0;
  transition: stroke-dashoffset var(--dur, 1.3s) var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.35s);
}
.trace-area {
  opacity: 0;
  clip-path: inset(0 100% 0 0);
}
.slide.visible .trace-area {
  opacity: 1;
  clip-path: inset(0 0 0 0);
  transition:
    opacity 0.6s ease-out var(--d, 0.45s),
    clip-path var(--dur, 1.3s) var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.45s);
}
```

```html
<svg viewBox="0 0 1000 380" aria-hidden="true">
  <path class="trace-area" d="M 40 310 L 280 260 L 560 190 L 940 70 L 940 340 L 40 340 Z" fill="url(#areaGrad)" />
  <path class="trace" pathLength="1" d="M 40 310 L 280 260 L 560 190 L 940 70" style="--d: 0.35s; --dur: 1.4s" />
</svg>
```

### 4-8. `.ring-fill`（SVG ドーナツ／ゲージ弧充填）
構成比・達成率・カバー率を円弧ゲージとして充填する演出。`<circle pathLength="1">` に目標比率 `--p`（`0`〜`1`、例 `0.82`）を指定する。

```css
.ring-track {
  fill: none;
  stroke: rgba(var(--spot-rgb, 223, 232, 255), 0.14);
  stroke-width: var(--sw, 12);
}
.ring-fill {
  fill: none;
  stroke: var(--beam-accent, #ffd23f);
  stroke-width: var(--sw, 12);
  stroke-linecap: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  transform: rotate(-90deg);
  transform-origin: center;
  filter: drop-shadow(0 0 14px color-mix(in srgb, var(--beam-accent, #ffd23f) 42%, transparent));
}
.slide.visible .ring-fill,
.spot-item.is-lit .ring-fill {
  stroke-dashoffset: calc(1 - var(--p, 0.75));
  transition: stroke-dashoffset 1.15s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.25s);
}
```

```html
<svg viewBox="0 0 220 220" width="220" height="220" aria-hidden="true">
  <circle class="ring-track" cx="110" cy="110" r="88" />
  <circle class="ring-fill" pathLength="1" cx="110" cy="110" r="88" style="--p: 0.84; --d: 0.3s" />
</svg>
```

### 4-9. `.fan`（カード／レイヤーの扇形・カスケード展開）
中央に重なっていた複数枚のカードや比較案が、スライド表示とともにそれぞれの角度・座標へ扇状に展開する演出。各要素に初期オフセット `--fx`, `--fy`, 初期回転 `--fa`, 遅延 `--i` を指定する。

```css
.fan {
  transform: translate(var(--fx, 0px), var(--fy, 40px)) rotate(var(--fa, 0deg)) scale(0.92);
  opacity: 0;
  will-change: transform, opacity;
}
.slide.visible .fan {
  transform: none;
  opacity: 1;
  transition:
    opacity 0.55s ease-out calc(0.2s + var(--i, 0) * 0.12s),
    transform 0.95s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) calc(0.2s + var(--i, 0) * 0.12s);
}
```

### 4-10. `.signal`（接続線上を走るデータパケット光弾）
構成図や因果ツリーの接続線（`position: relative; overflow: hidden`）の上を、光の粒が 1 回だけ伝播する演出。複数経路に `--d` をずらして配置すると、データの伝播順序が言葉なしで伝わる。

```css
.signal-rail {
  position: relative;
  height: 2px;
  background: var(--hair, rgba(255, 255, 255, 0.14));
  overflow: hidden;
}
.signal {
  position: absolute;
  left: 0;
  top: -1px;
  width: 110px;
  height: 4px;
  border-radius: 999px;
  background: linear-gradient(90deg, transparent, var(--glow-cool, #cfdcff) 65%, var(--ink, #f7f8f8));
  transform: translateX(-120px);
  opacity: 0;
}
.slide.visible .signal {
  animation: signal-run 1.5s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.4s) 1 both;
}
@keyframes signal-run {
  0%   { transform: translateX(-120px); opacity: 0; }
  18%  { opacity: 1; }
  85%  { opacity: 1; }
  100% { transform: translateX(var(--dist, 420px)); opacity: 0; }
}
```

### 4-11. `.sift`（大量ノードからの抽出・フィルタリング）
2×2 象限・候補群・異常検知のように多数が並ぶ状態から、対象（`.is-pick`）だけが鮮明に浮かび上がり、非該当（`.is-noise`）が背景へ静かに沈む演出。

```css
.sift-item {
  transition:
    opacity 0.75s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.55s),
    transform 0.75s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.55s),
    filter 0.75s ease var(--d, 0.55s);
}
.slide.visible .sift-item.is-noise {
  opacity: 0.18;
  transform: scale(0.92);
  filter: saturate(0.35);
}
.slide.visible .sift-item.is-pick {
  opacity: 1;
  transform: scale(1.06);
  box-shadow: 0 0 28px color-mix(in srgb, var(--beam-accent, #ffd23f) 38%, transparent);
}
```

### 4-12. `.radar`（同心円スキャン・座標プロット照射）
2×2 象限や観測マップ上で、1 回転だけスイープ光が走査して消える演出（無限ループにせず、1 周で計測完了を着地させる）。

```css
.radar {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  pointer-events: none;
  background: conic-gradient(
    from 0deg,
    transparent 0deg 295deg,
    rgba(var(--spot-rgb, 223, 232, 255), 0.16) 352deg,
    rgba(var(--spot-rgb, 223, 232, 255), 0.42) 360deg
  );
  opacity: 0;
  transform: rotate(-90deg);
}
.slide.visible .radar {
  animation: radar-sweep 2.2s cubic-bezier(0.35, 0, 0.2, 1) var(--d, 0.25s) 1 both;
}
@keyframes radar-sweep {
  0%   { opacity: 0; transform: rotate(-90deg); }
  12%  { opacity: 0.9; }
  85%  { opacity: 0.85; }
  100% { opacity: 0; transform: rotate(270deg); }
}
```

### 4-13. `.curtain-split`（Before / After 光学カーテン比較）
1 枚のフレーム内で Before 面と After 面を重ね、垂直の光スリット（`.cs-bar`）が左端から `--split`（例 `50%` または `100%`）まで走査して改善後を露わにする演出。

```css
.curtain-split {
  position: relative;
  overflow: hidden;
  --split: 52%;
}
.curtain-split .cs-after {
  position: absolute;
  inset: 0;
  clip-path: inset(0 100% 0 0);
  transition: clip-path 1.15s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.25s);
}
.curtain-split .cs-bar {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 0;
  width: 2px;
  background: var(--beam-accent, #ffd23f);
  box-shadow: 0 0 24px 4px color-mix(in srgb, var(--beam-accent, #ffd23f) 55%, transparent);
  transition: left 1.15s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--d, 0.25s);
}
.slide.visible .curtain-split.is-open .cs-after,
.slide.visible .curtain-split.is-lit .cs-after {
  clip-path: inset(0 calc(100% - var(--split)) 0 0);
}
.slide.visible .curtain-split.is-open .cs-bar,
.slide.visible .curtain-split.is-lit .cs-bar {
  left: var(--split);
}
```

---

## 5. 3Dアイソメトリック積層 & 光軸貫通（3D Isometric Stack Beam）

アーキテクチャの多層構造・データ連携・一貫貫通を象徴するシグネチャー演出。`rotateX(62deg) rotateZ(-35deg)` で傾けた多層スクリーン（`.ly`）を、上から降下する垂直光軸（`.ax`）と命中リング（`.ring`）が順番に貫き、暗層 `.dim` の上から `@property --r` を使った放射マスク `.lit` が `0px → 760px` へ広がる。

### CSS
```css
/* ===== 5. 3D Isometric Stack Beam ===== */

/* 放射マスク半径 --r を CSS transition で補間するための登録（必須） */
@property --r {
  syntax: '<length>';
  inherits: true;
  initial-value: 0px;
}

.stack {
  position: absolute;
  inset: 0;
  pointer-events: none;
  --h0: 2.75s; /* 最初の層に光軸が命中する時刻 */
  --hs: 0.6s;  /* 層ごとの命中インターバル */
}

/* 光源ハロー・光源本体・ピルラベル */
.stack .halo {
  position: absolute;
  left: 1120px;
  top: -120px;
  width: 520px;
  height: 360px;
  border-radius: 50%;
  background: radial-gradient(
    ellipse at center,
    rgba(var(--spot-rgb, 223, 232, 255), 0.28) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.06) 48%,
    transparent 74%
  );
  opacity: 0;
  transform: scale(0.5);
}
.slide.visible .stack .halo {
  opacity: 1;
  transform: none;
  transition: opacity 1s ease-out 0.9s, transform 1.2s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) 0.9s;
}

.stack .src {
  position: absolute;
  left: 1380px;
  top: 72px;
  width: 16px;
  height: 16px;
  margin-left: -8px;
  border-radius: 50%;
  background: var(--ink, #f7f8f8);
  box-shadow: 0 0 28px 8px rgba(var(--spot-rgb, 223, 232, 255), 0.7);
  opacity: 0;
  transform: scale(0.2);
}
.slide.visible .stack .src {
  opacity: 1;
  transform: none;
  transition: opacity 0.6s ease-out 1.1s, transform 0.7s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) 1.1s;
}

.stack .pill {
  position: absolute;
  left: 1380px;
  top: 26px;
  transform: translateX(-50%) translateY(8px);
  padding: 5px 14px;
  border-radius: 999px;
  border: 1px solid rgba(var(--spot-rgb, 223, 232, 255), 0.32);
  background: rgba(8, 9, 10, 0.78);
  color: var(--ink, #f7f8f8);
  font-size: 13px;
  letter-spacing: 0.08em;
  opacity: 0;
}
.slide.visible .stack .pill {
  opacity: 1;
  transform: translateX(-50%);
  transition: opacity 0.6s ease-out 1.2s, transform 0.7s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) 1.2s;
}

/* 垂直光軸（上から下へ clip-path で貫通） */
.stack .ax {
  position: absolute;
  left: 1378px;
  top: 84px;
  width: 4px;
  height: 860px;
  background: linear-gradient(
    180deg,
    var(--ink, #f7f8f8) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.9) 70%,
    transparent 100%
  );
  box-shadow: 0 0 24px 4px rgba(var(--spot-rgb, 223, 232, 255), 0.55);
  clip-path: inset(0 -40px 100% -40px);
}
.slide.visible .stack .ax {
  clip-path: inset(0 -40px 0 -40px);
  transition: clip-path 1.8s cubic-bezier(0.4, 0, 0.2, 1) 1.6s;
}

/* 各アイソメトリック層（--k: 0, 1, 2... / --y: 縦配置px） */
.stack .ly {
  position: absolute;
  left: 1180px;
  top: var(--y, 240px);
  --hit: calc(var(--h0) + var(--k, 0) * var(--hs));
  --r: 0px;
}
.slide.visible .stack .ly {
  --r: 760px;
  transition: --r 1.25s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--hit);
}

/* 傾けたスクリーン本体（900×530px） */
.stack .ly i {
  position: relative;
  display: block;
  width: 900px;
  height: 530px;
  margin-left: -250px;
  border-radius: 14px;
  overflow: hidden;
  border: 1px solid var(--hair, rgba(255, 255, 255, 0.14));
  transform: rotateX(62deg) rotateZ(-35deg);
  transform-style: preserve-3d;
  box-shadow: 0 36px 70px rgba(0, 0, 0, 0.65);
}

/* 暗層（常時表示）と放射マスク明層（命中後に展開） */
.stack .ly i .dim,
.stack .ly i .lit,
.stack .ly i .warm {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.stack .ly i .dim {
  filter: brightness(0.25) saturate(0.7);
}
.stack .ly i .lit {
  opacity: 1;
  -webkit-mask-image: radial-gradient(
    circle at 360px 394px,
    #000 calc(var(--r) * 0.3),
    rgba(0, 0, 0, 0.6) calc(var(--r) * 0.62),
    transparent var(--r)
  );
  mask-image: radial-gradient(
    circle at 360px 394px,
    #000 calc(var(--r) * 0.3),
    rgba(0, 0, 0, 0.6) calc(var(--r) * 0.62),
    transparent var(--r)
  );
}
.stack .ly i .warm {
  background: radial-gradient(
    circle at 360px 394px,
    color-mix(in srgb, var(--beam-accent, #ffd23f) 30%, transparent) 0%,
    transparent 65%
  );
  mix-blend-mode: multiply;
  opacity: 0;
}
.slide.visible .stack .ly i .warm {
  opacity: 0.7;
  transition: opacity 0.9s ease-out var(--hit);
}

/* 命中リング（124×58px 楕円 + 30×14px コア） */
.stack .ly .ring {
  position: absolute;
  left: 200px;
  top: 236px;
  width: 124px;
  height: 58px;
  margin: -29px 0 0 -62px;
  border-radius: 50%;
  border: 1.5px solid rgba(var(--spot-rgb, 223, 232, 255), 0.75);
  box-shadow: 0 0 24px rgba(var(--spot-rgb, 223, 232, 255), 0.55);
  opacity: 0;
  transform: scale(0.25);
}
.stack .ly .ring::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  width: 30px;
  height: 14px;
  margin: -7px 0 0 -15px;
  border-radius: 50%;
  background: var(--ink, #f7f8f8);
  box-shadow: 0 0 18px 4px rgba(var(--spot-rgb, 223, 232, 255), 0.8);
}
.slide.visible .stack .ly .ring {
  opacity: 1;
  transform: none;
  transition:
    opacity 0.5s ease-out var(--hit),
    transform 0.8s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--hit);
}

/* 引き出し線 (.lead) と層ラベル (.lb) */
.stack .ly .lead {
  position: absolute;
  left: -180px;
  top: 236px;
  width: 320px;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(var(--spot-rgb, 223, 232, 255), 0.5));
  transform-origin: right center;
  transform: scaleX(0);
}
.slide.visible .stack .ly .lead {
  transform: none;
  transition: transform 0.7s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) calc(var(--hit) + 0.15s);
}
.stack .ly .lb {
  position: absolute;
  left: -340px;
  top: 224px;
  color: var(--ink, #f7f8f8);
  font-size: 16px;
  letter-spacing: 0.04em;
  opacity: 0;
  transform: translateX(12px);
}
.slide.visible .stack .ly .lb {
  opacity: 1;
  transform: none;
  transition:
    opacity 0.5s ease-out calc(var(--hit) + 0.25s),
    transform 0.6s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) calc(var(--hit) + 0.25s);
}

/* ===== .stack バリアント ===== */

/* .dark: 光軸を止め、暗層だけで「分断・未接続」を示す導入状態 */
.stack.dark .halo,
.stack.dark .src,
.stack.dark .ax,
.stack.dark .ring {
  display: none;
}
.slide.visible .stack.dark .ly {
  --r: 0px;
}

/* .broken: 途中で光軸が遮断され、下層に光が届かない「ボトルネック」表現 */
.slide.visible .stack.broken .ax {
  clip-path: inset(0 -40px 52% -40px);
}
.slide.visible .stack.broken .ly[data-blocked="true"] {
  --r: 0px;
}
.slide.visible .stack.broken .ly[data-blocked="true"] .ring {
  opacity: 0;
}

/* .merge: 複数層が垂直に引き寄せられて1つの統合基盤に収束する表現 */
.slide.visible .stack.merge .ly {
  transform: translateY(var(--merge-dy, 0px));
  transition:
    --r 1.25s var(--ease-out-expo, cubic-bezier(0.16, 1, 0.3, 1)) var(--hit),
    transform 1.1s cubic-bezier(0.65, 0, 0.15, 1) calc(var(--hit) + 0.6s);
}
```

### HTML
```html
<section class="slide">
  <div class="stack" aria-hidden="true">
    <div class="halo"></div>
    <div class="src"></div>
    <div class="pill">UNIFIED CORE</div>
    <div class="ax"></div>

    <!-- Layer 0 (最上層) -->
    <div class="ly" style="--k: 0; --y: 120px;">
      <i>
        <img class="dim" src="layer-ui.png" alt="">
        <img class="lit" src="layer-ui.png" alt="">
        <span class="warm"></span>
      </i>
      <span class="ring"></span>
      <span class="lead"></span>
      <span class="lb">01. Presentation</span>
    </div>

    <!-- Layer 1 (中間層) -->
    <div class="ly" style="--k: 1; --y: 300px;">
      <i>
        <img class="dim" src="layer-api.png" alt="">
        <img class="lit" src="layer-api.png" alt="">
        <span class="warm"></span>
      </i>
      <span class="ring"></span>
      <span class="lead"></span>
      <span class="lb">02. Orchestration</span>
    </div>

    <!-- Layer 2 (最下層) -->
    <div class="ly" style="--k: 2; --y: 480px;">
      <i>
        <img class="dim" src="layer-db.png" alt="">
        <img class="lit" src="layer-db.png" alt="">
        <span class="warm"></span>
      </i>
      <span class="ring"></span>
      <span class="lead"></span>
      <span class="lb">03. Data Foundation</span>
    </div>
  </div>
</section>
```

---

## 6. モーション設計ガイドライン

### 6-1. 1スライドあたりの動きの適量（やりすぎ防止）
- **主役は1スライド1演出**: 環境光（`.light-*`）または自動スポットライト（`.spot-*`）を **1つ**、図形・構造モーション（`.mv` / `.fly` / `.rods` / `.melt` / `.cal` / `.stack`）を **最大1つ** に抑える。テキスト群は `.r` または `.lit` で補助する。
- **時間予算**: 初回表示の主要リビールは **1.5〜2.5秒以内** に読める状態へ到達させる。5秒級の演出（`.spot-sweep`, `.spot-drift`, `.stack`）はキーメッセージ・クライマックスのスライドに限定する。
- **コントラスト設計**: 常に動き続ける無限ループ（`infinite`）は視線を奪うため避け、すべての演出は「静止した完成状態（`both` / `forwards`）」へ着地させる。

### 6-2. 手動スポットライト（`data-spot-mode="manual"`）との組み合わせ方
プレゼンターがポインターやキーボードで任意のカードを照らすスライドでは、`<section class="slide" data-spot-mode="manual">` を指定する。自動走査スポットライトを自動的に止め、`.spot-glow-border` + `.is-lit` と手動光円（`--spot-x`, `--spot-y`）の制御に一本化する。

```css
/* 手動スポットライトモード時は自動走査光を停止し、干渉を防ぐ */
.slide[data-spot-mode="manual"] .spot-sweep,
.slide[data-spot-mode="manual"] .spot-scan,
.slide[data-spot-mode="manual"] .spot-ebb,
.slide[data-spot-mode="manual"] .spot-drift {
  display: none !important;
  animation: none !important;
}

/* 手動モード時のカーソル追従光（JS で --spot-x / --spot-y を更新） */
.slide[data-spot-mode="manual"]::before {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  background: radial-gradient(
    480px circle at var(--spot-x, 50%) var(--spot-y, 50%),
    rgba(var(--spot-rgb, 223, 232, 255), 0.16) 0%,
    rgba(var(--spot-rgb, 223, 232, 255), 0.04) 45%,
    transparent 72%
  );
}
```

### 6-3. GPU合成プロパティ優先ルール
- **原則として `transform` と `opacity` のみをアニメーションさせる**（例外：`clip-path` や `@property --r` マスク、`.melt` の単発幅変化、SVG `stroke-dashoffset` のように要素数が少ない主役演出のみ許可）。
- `top` / `left` / `margin` / `padding` / `font-size` のアニメーションはレイアウト再計算（Reflow）を引き起こし 60fps を割るため禁止。
- `will-change: transform, opacity` は実際に動く要素に限定して付与し、スライド全体に乱用しない（VRAM圧迫防止）。

### 6-4. `calc(-1 * ...)` ルール（CSS関数の負号指定）
CSSでは `-var(--x)` や `-clamp(...)` のように関数へ直接マイナス記号を付けると構文エラーになり、プロパティ全体が無効化される。負値が必要な場合は **必ず `calc(-1 * ...)` を使う**。

```css
/* NG: 構文エラーで無視される */
.bad {
  transform: translateX(-var(--offset));
  margin-top: -clamp(1rem, 2vw, 2rem);
}

/* OK: calc(-1 * ...) で確実に反転する */
.good {
  transform: translateX(calc(-1 * var(--offset)));
  margin-top: calc(-1 * clamp(1rem, 2vw, 2rem));
}
```

### 6-5. `@media print` と `prefers-reduced-motion` フォールバック
PDF印刷時および OS の視差効果軽減設定時には、すべてのアニメーションをスキップして「点灯済みの最終完成状態」を即座に表示する。

```css
/* ===== Print & Reduced Motion Fallbacks ===== */
@media print, (prefers-reduced-motion: reduce) {
  .slide *,
  .slide *::before,
  .slide *::after {
    animation: none !important;
    transition: none !important;
  }

  /* すべてのリビール・点灯・集約要素を最終状態に固定 */
  .r,
  .lit,
  .mv,
  .fly,
  .rods b.old,
  .rods b.new,
  .stack .halo,
  .stack .src,
  .stack .pill,
  .stack .ly .ring,
  .stack .ly .lb {
    opacity: 1 !important;
    transform: none !important;
  }

  .cal {
    transform: scaleX(var(--e, 1)) !important;
  }

  .melt {
    width: 6px !important;
    background: var(--ink, #f7f8f8) !important;
  }

  .tick,
  .trace {
    stroke-dashoffset: 0 !important;
  }

  .trace-area {
    opacity: 1 !important;
    clip-path: none !important;
  }

  .ring-fill {
    stroke-dashoffset: calc(1 - var(--p, 0.75)) !important;
  }

  .fan {
    opacity: 1 !important;
    transform: none !important;
  }

  .signal,
  .radar {
    display: none !important;
  }

  .curtain-split .cs-after {
    clip-path: inset(0 calc(100% - var(--split, 52%)) 0 0) !important;
  }
  .curtain-split .cs-bar {
    left: var(--split, 52%) !important;
  }

  .stack .ax {
    clip-path: inset(0 -40px 0 -40px) !important;
  }

  .stack .ly {
    --r: 760px !important;
  }

  .stack .ly .lead {
    transform: none !important;
  }

  /* 印刷時の暗転・走査光の乱れを防止 */
  .light-dawn,
  .light-noon,
  .light-horizon,
  .light-calm {
    opacity: 0.75 !important;
    transform: none !important;
  }
  .light-pool {
    opacity: 0.55 !important;
  }
  .spot-sweep,
  .spot-scan,
  .spot-ebb,
  .spot-drift {
    opacity: 0.35 !important;
    transform: none !important;
  }
}
```

---

## 7. 光の文法（Light Grammar：全 10 種）

「光を当てる」ことの語彙を **10 種類**に整理します．デッキ全体が同じ光り方にならないよう，**テーマごとに既定の文法を決め**（`spotlight-themes.md` のクイックガイド），スライドごとに 1〜2 種まで使います．

| # | 文法 | 光り方 | 部品 / 指定 | 向く場面 |
| :--- | :--- | :--- | :--- | :--- |
| 1 | 点光 | 丸い光が要素の上を移る | `.spot-beam`（既定 `circle`），`.light-pool` | 手動ステップ全般の既定 |
| 2 | 縁光 | 枠の上辺・縁だけが光る | `--edge-light`（`.is-lit` の枠），`.lg-rim` | カード・窓・画像など「枠のある物」 |
| 3 | 斜光 | 斜めの光の帯が 1 回通る | `.spot-sweep`，`.light-dawn`，`.lg-crossbeam` | 導入・転換点・引用・対比 |
| 4 | 地平光 | 下半分に水平の帯が広がる | `.light-horizon` | 章扉・結び・展望 |
| 5 | 走査光 | 細い光の線／帯／粒が走る | `.spot-scan`，`data-spot-style="band"`，`.fl-pulse` | 工程・ログ・データの流れ・比較表 |
| 6 | 軌道光 | 対象の周りを光が 1 周する | `.lg-orbit` | 中心と周辺の関係，注目対象の強調 |
| 7 | **枠追従光** | 光学フレームが対象矩形へ変形吸着する | `data-spot-style="frame"`（コントローラー連動） | KPI カード・コード群・構成ブロック |
| 8 | **照準光** | 四隅コーナーブラケット＋極細十字軸が追従 | `data-spot-style="reticle"`，`.lg-corner-brackets` | 設計図・2×2 象限・SRE 監視・計器 |
| 9 | **プリズム光** | 極細の光学屈折スペクトル線が境界を 1 回なぞる | `.lg-prism` | 刷新ピッチ・重要フレーム・クライマックス |
| 10 | **波紋光** | 注目点から同心円リング光が 1 回だけ拡散する | `.lg-ripple` | 指標達成・イベント発火・観測コア |

さらに，縦の光の柱（`.lg-column` / `data-spot-style="column"`），劇場円錐スポット（`data-spot-style="spotlight-cone"`），言葉の下線が伸びる光（`.lg-underline`）を使えます．

### CSS

```css
/* ===== 7. Light Grammar ===== */

/* 縁光: 枠の上辺に，光の線が左から右へ 1 回走って残る。枠（position: relative の要素）に付ける */
.lg-rim {
  position: relative;
}
.lg-rim::before {
  content: "";
  position: absolute;
  left: 12%;
  right: 12%;
  top: -1px;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--ink), transparent);
  transform: scaleX(0);
  opacity: 0;
  pointer-events: none;
}
.slide.visible .lg-rim::before {
  animation: lg-rim-kf 1.6s var(--ease-expo) var(--d, 0.4s) 1 forwards;
}
@keyframes lg-rim-kf {
  0% { transform: scaleX(0); opacity: 0; }
  30% { opacity: 1; }
  100% { transform: scaleX(1); opacity: 0.85; }
}

/* 軌道光: 円形の対象（幅・高さを指定した position: absolute の要素）の周りを，光が 1 周して消える */
.lg-orbit {
  position: absolute;
  border-radius: 50%;
  box-shadow: 0 0 0 1px #ffffff1c;
  pointer-events: none;
}
.lg-orbit::after {
  content: "";
  position: absolute;
  inset: -1px;
  border-radius: 50%;
  background: conic-gradient(from 0deg, transparent 0 78%, var(--glow-cool) 94%, var(--ink) 100%);
  -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 4px), #000 calc(100% - 3px));
  mask: radial-gradient(farthest-side, transparent calc(100% - 4px), #000 calc(100% - 3px));
  opacity: 0;
}
.slide.visible .lg-orbit::after {
  animation: lg-orbit-kf 3s cubic-bezier(0.45, 0, 0.2, 1) var(--d, 0.4s) 1 both;
}
@keyframes lg-orbit-kf {
  0% { transform: rotate(-120deg); opacity: 0; }
  20% { opacity: 1; }
  100% { transform: rotate(240deg); opacity: 0; }
}

/* 柱光: 縦に伸びる細い光の柱（left と幅は各スライドで指定する）。強調したい列・軸の後ろに置く */
.lg-column {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 240px;
  pointer-events: none;
  background: linear-gradient(90deg, transparent, #cfdcff1f 50%, transparent);
  -webkit-mask: linear-gradient(180deg, transparent, #000 20%, #000 80%, transparent);
  mask: linear-gradient(180deg, transparent, #000 20%, #000 80%, transparent);
  opacity: 0;
}
.slide.visible .lg-column {
  opacity: 1;
  transition: opacity 1.4s ease-out var(--d, 0.4s);
}

/* 下線光: 言葉（インライン）の下に，金色の線が左から右へ伸びる */
.lg-underline {
  background-image: linear-gradient(var(--glow-gold), var(--glow-gold));
  background-repeat: no-repeat;
  background-position: 0 96%;
  background-size: 0 6px;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}
.slide.visible .lg-underline {
  background-size: 100% 6px;
  transition: background-size 0.9s var(--ease-expo) var(--d, 0.6s);
}

/* プリズム光: 枠の上辺または境界に，低彩度の光学屈折ハイライト（寒光→白→暖光）が 1 回だけ走る */
.lg-prism {
  position: relative;
}
.lg-prism::after {
  content: "";
  position: absolute;
  left: 6%;
  right: 6%;
  top: -1px;
  height: 2px;
  border-radius: 999px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(130, 224, 255, 0.72) 28%,
    var(--ink) 50%,
    color-mix(in srgb, var(--beam-accent, #ffd23f) 78%, transparent) 72%,
    transparent 100%
  );
  transform: scaleX(0);
  transform-origin: left center;
  opacity: 0;
  pointer-events: none;
}
.slide.visible .lg-prism::after {
  animation: lg-prism-kf 1.5s var(--ease-expo) var(--d, 0.45s) 1 forwards;
}
@keyframes lg-prism-kf {
  0%   { transform: scaleX(0); opacity: 0; }
  35%  { opacity: 1; }
  100% { transform: scaleX(1); opacity: 0.9; }
}

/* 波紋光: 注目点・中心円の周囲に同心円リング光が 1 回だけ静かに波紋拡散して消える */
.lg-ripple {
  position: absolute;
  border-radius: 50%;
  border: 1.5px solid color-mix(in srgb, var(--beam-accent, #ffd23f) 65%, transparent);
  pointer-events: none;
  opacity: 0;
  transform: scale(0.45);
}
.slide.visible .lg-ripple {
  animation: lg-ripple-kf 1.9s var(--ease-expo) var(--d, 0.55s) 1 both;
}
@keyframes lg-ripple-kf {
  0%   { opacity: 0; transform: scale(0.45); }
  20%  { opacity: 0.85; }
  100% { opacity: 0; transform: scale(1.65); }
}

/* 四隅光ノッチ: 建築・計器パネルの四隅に極細 L 字ブラケットを描く（静的光） */
.lg-corner-brackets {
  position: relative;
}
.lg-corner-brackets::before {
  content: "";
  position: absolute;
  inset: -1px;
  pointer-events: none;
  --cb: color-mix(in srgb, var(--beam-accent, #ffd23f) 72%, transparent);
  background:
    linear-gradient(var(--cb), var(--cb)) top left / 18px 1.5px no-repeat,
    linear-gradient(var(--cb), var(--cb)) top left / 1.5px 18px no-repeat,
    linear-gradient(var(--cb), var(--cb)) top right / 18px 1.5px no-repeat,
    linear-gradient(var(--cb), var(--cb)) top right / 1.5px 18px no-repeat,
    linear-gradient(var(--cb), var(--cb)) bottom left / 18px 1.5px no-repeat,
    linear-gradient(var(--cb), var(--cb)) bottom left / 1.5px 18px no-repeat,
    linear-gradient(var(--cb), var(--cb)) bottom right / 18px 1.5px no-repeat,
    linear-gradient(var(--cb), var(--cb)) bottom right / 1.5px 18px no-repeat;
  opacity: 0.45;
  transition: opacity 0.5s var(--ease-expo);
}
.lg-corner-brackets.is-lit::before,
.slide.visible .lg-corner-brackets.is-active::before {
  opacity: 1;
}

/* 交差斜光: 左右から 2 本の極薄斜光が中央付近で交わる対比・統合演出 */
.lg-crossbeam {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  opacity: 0;
  background:
    linear-gradient(128deg, transparent 34%, rgba(var(--spot-rgb, 223, 232, 255), 0.08) 48%, transparent 62%),
    linear-gradient(52deg, transparent 36%, rgba(var(--spot-rgb, 223, 232, 255), 0.07) 50%, transparent 64%);
  transform: scale(0.96);
}
.slide.visible .lg-crossbeam {
  opacity: 1;
  transform: none;
  transition: opacity 1.3s ease-out var(--d, 0.35s), transform 1.6s var(--ease-expo) var(--d, 0.35s);
}

@media (prefers-reduced-motion: reduce) {
  .lg-rim::before,
  .lg-prism::after { animation: none; transform: none; opacity: 0.85; }
  .lg-orbit::after,
  .lg-ripple { animation: none; opacity: 0; }
  .lg-column,
  .lg-underline,
  .lg-crossbeam { transition: none; opacity: 1; transform: none; }
}
@media print {
  .lg-rim::before,
  .lg-prism::after { animation: none !important; transform: none !important; opacity: 0.85 !important; }
  .lg-orbit::after,
  .lg-ripple { display: none; }
  .lg-column,
  .lg-crossbeam { opacity: 0.7 !important; transition: none !important; transform: none !important; }
  .lg-underline { background-size: 100% 6px !important; transition: none !important; }
}
```

### HTML

```html
<!-- 縁光: 枠に付ける。--d で遅らせる -->
<div class="frame lg-rim" style="--d:0.6s">…</div>

<!-- 軌道光: 中心要素と同じ位置・大きさの円を重ねる（中心 200px の円なら，一回り大きい 260px） -->
<div class="lg-orbit" style="left:50%; top:50%; width:260px; height:260px; margin:-130px 0 0 -130px; --d:0.8s"></div>

<!-- 柱光: 強調したい列の後ろ。幅 240px，left を列の中心に合わせる -->
<div class="lg-column" style="left:1100px; --d:0.5s" aria-hidden="true"></div>

<!-- 下線光: 言葉をインラインで包む（時間差演出型。手動ステップ型は 11 宣言 の .st-ph を使う） -->
<p>確認できたことだけを<span class="lg-underline" style="--d:1s">そのまま</span>報告する。</p>
```

### 光の文法の使い分けルール

1. **1 スライドに 1〜2 種**．点光（`.spot-beam`）はコントローラーが常に出すので，別の文法を足すのは 1 種まで．
2. **テーマの既定を守る**．`cyan-terminal` なら走査光，`moss-observatory` なら軌道光のように，デッキ全体の光り方を 1〜2 種に揃える（全部使うとまとまりがなくなる）．
3. **動く光は 1 回**．`infinite` にしない．最終状態は静止した，読める画面にする．
4. **光の色は `--glow-cool` と `--glow-gold`（または `--beam-accent`）だけ**．部品側で色をハードコードしない．

---

## 8. エンジン連動モーション（スライド切替・ビーム形状・数値カウントアップ）

以下 3 つは `viewport-base.css` と `spotlight-controller.js` に**標準組み込み済み**。追加 CSS/JS なしで属性指定だけで利用できる。

### 8-1. スライド切替トランジション（`data-transition` — 7 種）

`<html data-transition="glide">` でデッキ全体に適用するか、章扉・クライマックスの `<section class="slide" data-transition="iris">` に個別指定する。`glide` / `lift` / `wipe` は進む・戻る操作に応じて方向が自動反転する。

| 指定値 | 演出の特徴 | 向く場面 |
| :--- | :--- | :--- |
| `fade`（既定） | 静かなクロスフェード（0.45s） | 論文・正式報告・迷ったときの標準 |
| `zoom` | 0.965 → 1.0 の微細な光学ズーム収束 | ピッチ・プロダクトデモ・重要転換 |
| `glide` | 左右 56px の方向連動グライド | タイムライン・連続ステップ・事業レビュー |
| `lift` | 上下 40px の方向連動リフト | エディトリアル・物語展開・縦年表 |
| `iris` | 中央から円形絞りが開く `clip-path` 展開 | 章扉・表紙→本編の幕開け・クライマックス |
| `wipe` | 左右へ切る建築的スリットワイプ | 設計図・Before/After・技術共有 |
| `focus` | `blur(12px)` から鮮明にピントが結ばれる | 講演・引用・宣言・余韻の結び |

### 8-2. スポットライトビーム形状（`data-spot-style` — 6 種）

| 指定値 | 形状・動き | 向く型・テーマ |
| :--- | :--- | :--- |
| `circle`（既定） | 対象中心を包む円形放射スポットライト | 全般（`fluorite-ice` 等） |
| `frame` | 対象要素の矩形サイズに変形吸着する光学フレーム | 3カラム・KPI・デバイス・コード（`slate-instrument`, `graphite-mono-bold`） |
| `band` | 対象行の縦幅を全幅 1920px で照らす水平光学バンド | 比較表・目次・ファネル・Q&A（`silver-fog`, `sumi-gold-craft`） |
| `column` | 対象列の横幅を全高 1080px で照らす垂直光柱 | 3カラム・工程フロー・ロードマップ（`copper-forge`, `crimson-keynote`） |
| `reticle` | 四隅コーナーブラケット＋極細十字照準線が吸着 | 2×2 象限・折れ線・コード・因果ツリー（`cobalt-blueprint`, `cyan-terminal`） |
| `spotlight-cone` | 上部光源から対象へ落ちる円錐光＋楕円床反射 | 講演・ブランドストーリー・縦年表（`burgundy-salon`, `amber-stage`） |

### 8-3. 宣言的数値カウントアップ（`data-count-to`）

KPI 数字やリング中央値に `data-count-to` を付けるだけで、スライド表示または `.spot-item.is-lit` 点灯時に Expo-Out で滑らかにカウントアップする。初期 HTML には必ず最終値を入れておく（印刷・`prefers-reduced-motion`・クリーン保存時の安全保証）。

```html
<!-- 整数カウントアップ（0 → 94） -->
<div class="kpi-num"><span data-count-to="94" data-count-duration="950">94</span><small>%</small></div>

<!-- 小数・3桁区切り・カウントダウン（12.0 → 1.2） -->
<div class="kpi-num"><span data-count-from="12.0" data-count-to="1.2" data-count-decimals="1">1.2</span><small>秒</small></div>
<div class="kpi-num"><span data-count-to="12480" data-count-sep="," data-count-prefix="+">+12,480</span></div>
```


