# Fluorite-slides アーキタイプカタログ（10種のスライド型。続きの11〜22は slide-archetypes-2.md）

黒背景（`#08090a`）× 順次スポットライト × 動きのある HTML プレゼンテーション（`1920×1080` 固定ステージ）を構築するための 10 種類のスライド型（アーキタイプ）リファレンスです。

罫線や過剰なカード枠に頼らず、**光（`.light-*`）・明暗コントラスト（`.spot-item`）・空間の余白（基本マージン `120px` / コンテンツ幅 `1680px`）**だけで視線を誘導する設計を標準とします。

---

## 共通インターフェース契約（全アーキタイプ共通）

すべてのスライド HTML は以下の契約を厳守します。

| 要素 / クラス / 属性 | 役割・仕様 |
| :--- | :--- |
| `section.slide` | 1 スライドのルートコンテナ（`1920×1080` 固定、絶対配置基準） |
| `data-chapter` / `data-chapter-label` | チャプター識別子と画面表示用チャプター名（例: `data-chapter="02" data-chapter-label="SOLUTION"`） |
| `data-spot-mode="manual\|auto\|hybrid"` | スポットライト制御モード。`manual`＝キー操作で順次点灯、`auto`＝表示時に自動演出、`hybrid`＝自動導入後に手動スポットライトへ移行 |
| `data-spot-start` | 初期点灯ステップ（`0`＝全体暗転または導入待機、`1`＝1つ目を即点灯） |
| `data-spot-overview="true"` | 全ステップ点灯後、または最初/最後に全項目を俯瞰表示するオプション |
| `data-spot-keep="true"` | 通過したステップの光を消さずに点灯維持（累積ハイライト） |
| `.spot-item` | スポットライト対象要素。非アクティブ時は低輝度（例: `opacity: 0.22`）、アクティブ時に高輝度へ遷移 |
| `data-spot-step="N"` | `.spot-item` の点灯順序（`1, 2, 3...`） |
| `data-spot-radius="N"` | スポットライト円の半径（px 相当、例: `340` / `480` / `620`） |
| `.light-dawn` / `.light-noon` / `.light-horizon` / `.light-pool` | 背景・空間の環境光プリセット（夜明けの斜光 / 天頂の強い光 / 地平線の静かな光 / 局所的な光の溜まり） |
| `.r` | リビール（フェード＋微小移動）対象要素。`.slide.visible` で発火し，遅延は `--d`（秒数を直接指定）か `--i`（整数，0.12s 刻み）。`viewport-base.css` に定義済み |
| `.is-active` | コントローラーが `.active` / `.visible` と同時に付ける別名。アーキタイプ内のCSS（`.arch-cover.is-active …`）が発火条件に使う |
| `.no` | スライド番号。表紙以外の右下へコントローラーが自動付与（不要なスライドは `data-no="false"`） |
| `.mv` | 座標・変形トランジションを行う移動要素（`--dx`, `--dy`, `--rot` 等で初期位置を制御） |
| `.melt` | 時間短縮やコスト削減を「帯が溶けて光線になる」表現で可視化する要素 |
| `.rods` | 複数バー（棒群）の収縮・比較を行うコンテナ |
| `.stack` | 3D アイソメトリック積層レイヤーのコンテナ（垂直光軸 `.ax` と併用） |
| `.tick` | SVG チェックマークのストローク描画アニメーション用 `<path class="tick" pathLength="1">` |

### 共通ベース CSS（前提トークン）

> **`viewport-base.css`（および `deck-template.html`）に取り込み済みです。デッキへ貼る必要はありません。**
> `--glow-*` / `--edge-light` / `--ease-expo` の宣言と `.tick` の描画ルールがここに当たり，貼り忘れると点灯枠の光や遷移が効かず，チェックマークも出ません。
> 下のブロックは参照用で，`.slide .spot-item` の暗さは基盤側（`--dim-opacity`）が優先します。


```css
:root {
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --hair: #ffffff1c;
  --glow-cool: #cfdcff;
  --glow-gold: #ffd23f;
  --glow-gold-soft: #ffe48f;
  --edge-light: 0 0 0 1px #ffffff24, 0 -1px 0 #ffffffa6, 0 -12px 64px -8px #cfdcff4d;
  --ease-expo: cubic-bezier(0.16, 1, 0.3, 1);
}

.slide .spot-item {
  opacity: 0.22;
  filter: saturate(0.6);
  transition: opacity 0.65s var(--ease-expo), transform 0.65s var(--ease-expo), filter 0.65s var(--ease-expo);
}
.slide .spot-item.is-lit,
.slide.is-overview .spot-item {
  opacity: 1;
  filter: saturate(1);
}

.slide .tick {
  fill: none;
  stroke: var(--ink);
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  transition: stroke-dashoffset 0.7s var(--ease-expo) 0.15s;
}
.slide.is-active .spot-item.is-lit .tick,
.slide.is-active .is-done .tick {
  stroke-dashoffset: 0;
}
```

---

## 1. Cover Frame Merge（表紙・光収束）

### 用途
プレゼンテーションの表紙・タイトルスライド。散らばっていた 3 つの視点や要素（3 枚のフレーム）が中央の 1 枚へと収束し、背後の夜明け光（`.light-dawn`）とともにメインタイトルが浮かび上がる導入演出に使用します。

### 推奨スポットライト設定
- `data-spot-mode="auto"`
- `data-spot-start="1"`

### HTML 構造

```html
<section class="slide arch-cover"
  data-chapter="00"
  data-chapter-label="COVER"
  data-spot-mode="auto"
  data-spot-start="1">

  <div class="light-dawn" aria-hidden="true"></div>
  <div class="light-pool arch-cover-pool" aria-hidden="true"></div>

  <!-- 3つのフレームが中央の1枚（.cvw）に収束する -->
  <div class="cv-stage" aria-hidden="true">
    <div class="cv mv cv-left"></div>
    <div class="cv mv cv-center"></div>
    <div class="cv mv cv-right"></div>
    <div class="cvw"></div>
  </div>

  <div class="arch-cover-copy spot-item" data-spot-step="1" data-spot-radius="680">
    <p class="eyebrow r" style="--d:0.55s">2026 ANNUAL REPORT / PROJECT FLUORITE</p>
    <h1 class="hero-title r" style="--d:0.7s">
      散逸した業務を、<br>一本の光へ統合する。
    </h1>
    <p class="hero-sub r" style="--d:0.9s">
      次世代ワークフロー基盤 成果報告 — 発表者名 / 所属チーム
    </p>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-cover {
  background: var(--slide-bg);
}

.arch-cover .arch-cover-pool {
  position: absolute;
  left: 50%;
  top: 48%;
  width: 1120px;
  height: 520px;
  transform: translate(-50%, -50%);
  background: radial-gradient(ellipse at center, #cfdcff28 0%, #cfdcff08 48%, transparent 72%);
  pointer-events: none;
}

.arch-cover .cv-stage {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.arch-cover .cv {
  position: absolute;
  width: 560px;
  height: 650px;
  border-radius: 20px;
  background: linear-gradient(180deg, #ffffff08 0%, #ffffff02 100%);
  box-shadow: 0 0 0 1px #ffffff1a, 0 -1px 0 #ffffff55;
  opacity: 0.7;
  transition: transform 1.25s var(--ease-expo), width 1.25s var(--ease-expo), opacity 0.9s ease;
}
.arch-cover .cv-left   { transform: translateX(-560px) scale(0.94); }
.arch-cover .cv-center { transform: translateX(0) scale(1); }
.arch-cover .cv-right  { transform: translateX(560px) scale(0.94); }

.arch-cover .cvw {
  position: absolute;
  width: 1680px;
  height: 650px;
  border-radius: 24px;
  box-shadow: var(--edge-light);
  opacity: 0;
  transform: scale(0.96);
  transition: opacity 0.9s var(--ease-expo) 0.55s, transform 1.1s var(--ease-expo) 0.55s;
}

.arch-cover.is-active .cv-left,
.arch-cover.is-active .cv-center,
.arch-cover.is-active .cv-right {
  transform: translateX(0) scale(1);
  opacity: 0;
}
.arch-cover.is-active .cvw {
  opacity: 1;
  transform: scale(1);
}

.arch-cover-copy {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 50%;
  transform: translateY(-50%);
  text-align: center;
}
.arch-cover .eyebrow {
  font-size: 20px;
  letter-spacing: 0.22em;
  color: var(--mute);
  margin: 0 0 28px;
}
.arch-cover .hero-title {
  font-size: 86px;
  line-height: 1.14;
  letter-spacing: -0.02em;
  color: var(--ink);
  margin: 0 0 36px;
}
.arch-cover .hero-sub {
  font-size: 26px;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- タイトルは **2 行以内・1 行 14〜18 文字程度**に収め、収束フレーム（`.cvw`）の上下に十分な黒余白を残します。
- 枠線は `border` ではなく `box-shadow` の光学エッジライト（`--edge-light`）で描くことで、上辺だけが繊細に光るガラス質感を再現できます。
- テキスト出現遅延（`--d: 0.55s〜0.9s`）をフレーム収束の後半に重ねると、光がタイトルを押し出すような一体感が生まれます。

---

## 2. Chapter Agenda / TOC（目次・順次ハイライト）

### 用途
プレゼン全体のストーリー構成や、セクション間のブリッジ（現在地の確認）に使用します。1→2→3 と光でトピックを順になぞり、最後に全体を見渡す構成です。

### 推奨スポットライト設定
- `data-spot-mode="manual"`
- `data-spot-start="1"`
- `data-spot-overview="true"`

### HTML 構造

```html
<section class="slide arch-toc"
  data-chapter="01"
  data-chapter-label="AGENDA"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-overview="true">

  <div class="light-dawn" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">01 / AGENDA</span>
    <h2>本日の構成</h2>
  </header>

  <ol class="toc-list">
    <li class="toc-row spot-item" data-spot-step="1" data-spot-radius="520">
      <span class="toc-num">01</span>
      <div class="toc-body">
        <h3>現状のボトルネックと構造課題</h3>
        <p>手作業とツール分断が生む待機時間の実態を整理する</p>
      </div>
      <span class="toc-meta">05 min</span>
    </li>

    <li class="toc-row spot-item" data-spot-step="2" data-spot-radius="520">
      <span class="toc-num">02</span>
      <div class="toc-body">
        <h3>統合アーキテクチャと自動化設計</h3>
        <p>3層モデルとイベント駆動パイプラインによる再構築</p>
      </div>
      <span class="toc-meta">10 min</span>
    </li>

    <li class="toc-row spot-item" data-spot-step="3" data-spot-radius="520">
      <span class="toc-num">03</span>
      <div class="toc-body">
        <h3>定量成果と次期ロードマップ</h3>
        <p>リードタイム 82% 削減の検証結果と全社展開計画</p>
      </div>
      <span class="toc-meta">05 min</span>
    </li>
  </ol>
</section>
```

### 専用 CSS スニペット

```css
.arch-toc .slide-head {
  position: absolute;
  left: 120px;
  top: 96px;
}
.arch-toc .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 14px;
}
.arch-toc .slide-head h2 {
  font-size: 56px;
  margin: 0;
  color: var(--ink);
}

.arch-toc .toc-list {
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

.arch-toc .toc-row {
  display: grid;
  grid-template-columns: 120px 1fr 140px;
  align-items: center;
  padding: 36px 40px;
  border-radius: 18px;
  background: linear-gradient(90deg, #ffffff06 0%, transparent 85%);
  transition: opacity 0.6s var(--ease-expo), transform 0.6s var(--ease-expo), box-shadow 0.6s var(--ease-expo);
}
.arch-toc .toc-row.is-lit {
  transform: translateX(18px);
  box-shadow: inset 3px 0 0 var(--ink), 0 0 48px -12px #cfdcff33;
  background: linear-gradient(90deg, #ffffff0d 0%, transparent 90%);
}

.arch-toc .toc-num {
  font-size: 44px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--mute);
}
.arch-toc .toc-row.is-lit .toc-num {
  color: var(--ink);
}
.arch-toc .toc-body h3 {
  font-size: 36px;
  margin: 0 0 8px;
  color: var(--ink);
}
.arch-toc .toc-body p {
  font-size: 22px;
  margin: 0;
  color: var(--mute);
}
.arch-toc .toc-meta {
  text-align: right;
  font-size: 20px;
  color: var(--mute);
  font-variant-numeric: tabular-nums;
}
```

### デザイン上のコツ
- 項目数は **3〜4 項目**に絞ります。5 項目以上になると縦方向の余白が潰れ、スポットライトの明暗差が弱まります。
- 各行の間を水平罫線で区切る代わりに、`gap: 28px` と淡い横グラデーションだけで行の塊を作ります。
- 点灯行（`.is-lit`）のみ `translateX(18px)` でわずかに右へせり出させると、視線のフォーカスが瞬時に定まります。

---

## 3. 3-Column Sequential Spotlight（3カラム順次スポットライト）

### 用途
「課題・原因・解決」「3 本柱」「3 つの強み」などを左→中→右と 1 つずつ照らして説明する最も汎用的な王道型です。

### 推奨スポットライト設定
- `data-spot-mode="manual"`
- `data-spot-start="1"`
- `data-spot-overview="true"`

### HTML 構造

```html
<section class="slide arch-3col"
  data-chapter="02"
  data-chapter-label="PILLARS"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-overview="true">

  <div class="light-noon" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">02 / CORE APPROACH</span>
    <h2>改善を支える 3 つの設計原則</h2>
  </header>

  <div class="col3-grid">
    <article class="col3-item spot-item" data-spot-step="1" data-spot-radius="420">
      <span class="col3-index">01</span>
      <h3>単一データソース</h3>
      <p>複数ツールに分散していたマスタを一元化し、二重入力と転記ミスを構造的に排除する。</p>
      <div class="col3-foot">エラー率 −94%</div>
    </article>

    <article class="col3-item spot-item" data-spot-step="2" data-spot-radius="420">
      <span class="col3-index">02</span>
      <h3>非同期パイプライン</h3>
      <p>承認待ちやバッチ処理の待機時間をイベント駆動に置き換え、即時反映を実現する。</p>
      <div class="col3-foot">平均応答 1.2 秒</div>
    </article>

    <article class="col3-item spot-item" data-spot-step="3" data-spot-radius="420">
      <span class="col3-index">03</span>
      <h3>可観測な監査ログ</h3>
      <p>すべての状態遷移を自動記録し、障害時の原因特定と証跡確認をワンクリック化する。</p>
      <div class="col3-foot">調査工数 1/10</div>
    </article>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-3col .slide-head {
  position: absolute;
  left: 120px;
  top: 96px;
}
.arch-3col .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 14px;
}
.arch-3col .slide-head h2 {
  font-size: 54px;
  margin: 0;
  color: var(--ink);
}

.arch-3col .col3-grid {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 300px;
  bottom: 130px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 48px;
}

.arch-3col .col3-item {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 48px 40px 44px;
  border-radius: 20px;
  background: linear-gradient(180deg, #ffffff07 0%, #ffffff01 100%);
  box-shadow: 0 0 0 1px #ffffff12;
  transition: opacity 0.65s var(--ease-expo), transform 0.65s var(--ease-expo), box-shadow 0.65s var(--ease-expo);
}
.arch-3col .col3-item.is-lit {
  transform: translateY(-10px);
  box-shadow: var(--edge-light);
  background: linear-gradient(180deg, #ffffff0e 0%, #ffffff03 100%);
}

.arch-3col .col3-index {
  font-size: 20px;
  letter-spacing: 0.16em;
  color: var(--mute);
  margin-bottom: 32px;
}
.arch-3col .col3-item h3 {
  font-size: 36px;
  line-height: 1.25;
  margin: 0 0 24px;
  color: var(--ink);
}
.arch-3col .col3-item p {
  font-size: 23px;
  line-height: 1.65;
  color: var(--mute);
  margin: 0;
}
.arch-3col .col3-foot {
  margin-top: auto;
  padding-top: 28px;
  font-size: 26px;
  font-weight: 600;
  color: var(--ink);
  border-top: 1px solid var(--hair);
}
```

### デザイン上のコツ
- 3 カラムの本文量は **2〜3 行（40〜60 文字）**で揃え、高さを均等に保ちます。
- 非アクティブ時は枠線をほぼ不可視（`#ffffff12`）にし、アクティブカラムだけ上辺に光学エッジライト（`--edge-light`）を浮かび上がらせることで、カード地獄を防ぎます。
- `data-spot-overview="true"` を有効にしておくと、3 つ目を語り終えた次のキー操作で 3 本柱の全体像を明るく提示できます。

---

## 4. Scattered-to-Aligned Gathering（散逸から統合へ）

### 用途
「バラバラだったツール・部署・データ（`.mv`）が中央へ集約され、整理された要点へ変わる」ストーリーに最適です。スライド表示直後に自動収束アニメーションが走り、その後キー操作で要点に順次スポットライトを当てます。

### 推奨スポットライト設定
- `data-spot-mode="hybrid"`
- `data-spot-start="0"`
- `data-spot-overview="true"`

### HTML 構造

```html
<section class="slide arch-gather"
  data-chapter="03"
  data-chapter-label="INTEGRATION"
  data-spot-mode="hybrid"
  data-spot-start="0"
  data-spot-overview="true">

  <div class="light-pool arch-gather-pool" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">03 / UNIFICATION</span>
    <h2>散在する 6 つの接点を、ひとつの流れへ</h2>
  </header>

  <!-- 散逸状態から中央ハブへ集まる断片要素（.mv） -->
  <div class="gather-stage">
    <div class="chip mv" style="--sx:-540px; --sy:-180px; --rot:-9deg">メール依頼</div>
    <div class="chip mv" style="--sx:520px;  --sy:-160px; --rot:8deg">表計算台帳</div>
    <div class="chip mv" style="--sx:-600px; --sy:40px;   --rot:6deg">チャット報告</div>
    <div class="chip mv" style="--sx:580px;  --sy:60px;   --rot:-7deg">PDF 申請書</div>
    <div class="chip mv" style="--sx:-420px; --sy:210px;  --rot:-5deg">口頭確認</div>
    <div class="chip mv" style="--sx:440px;  --sy:200px;  --rot:10deg">個別フォルダ</div>

    <div class="gather-core">UNIFIED WORKSPACE</div>
  </div>

  <!-- 統合後に順次スポットライトを当てる要点行 -->
  <div class="gather-points">
    <div class="g-point spot-item" data-spot-step="1" data-spot-radius="380">
      <h4>自動取り込み</h4>
      <p>入力チャネルを問わず構造化データとして即時格納</p>
    </div>
    <div class="g-point spot-item" data-spot-step="2" data-spot-radius="380">
      <h4>重複検知</h4>
      <p>同一案件の二重起票をリアルタイムで統合</p>
    </div>
    <div class="g-point spot-item" data-spot-step="3" data-spot-radius="380">
      <h4>単一ステータス</h4>
      <p>関係者全員が同じ最新状態を常に参照可能</p>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-gather .slide-head {
  position: absolute;
  left: 120px;
  top: 88px;
}
.arch-gather .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 12px;
}
.arch-gather .slide-head h2 {
  font-size: 52px;
  margin: 0;
  color: var(--ink);
}

.arch-gather .arch-gather-pool {
  position: absolute;
  left: 50%;
  top: 460px;
  width: 780px;
  height: 360px;
  transform: translate(-50%, -50%);
  background: radial-gradient(ellipse at center, #cfdcff24 0%, transparent 70%);
}

.arch-gather .gather-stage {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 250px;
  height: 410px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.arch-gather .chip.mv {
  position: absolute;
  padding: 14px 26px;
  border-radius: 999px;
  font-size: 20px;
  color: var(--mute);
  background: #ffffff0a;
  box-shadow: 0 0 0 1px #ffffff1f;
  transform: translate(var(--sx), var(--sy)) rotate(var(--rot));
  opacity: 0.85;
  transition: transform 1.2s var(--ease-expo) 0.25s, opacity 0.9s ease 0.45s;
}
.arch-gather.is-active .chip.mv {
  transform: translate(0, 0) rotate(0deg) scale(0.72);
  opacity: 0;
}

.arch-gather .gather-core {
  padding: 28px 56px;
  border-radius: 18px;
  font-size: 28px;
  font-weight: 600;
  letter-spacing: 0.14em;
  color: var(--ink);
  background: linear-gradient(180deg, #ffffff12 0%, #ffffff04 100%);
  box-shadow: var(--edge-light);
  opacity: 0;
  transform: scale(0.88);
  transition: opacity 0.85s var(--ease-expo) 0.75s, transform 0.95s var(--ease-expo) 0.75s;
}
.arch-gather.is-active .gather-core {
  opacity: 1;
  transform: scale(1);
}

.arch-gather .gather-points {
  position: absolute;
  left: 120px;
  right: 120px;
  bottom: 100px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 40px;
}
.arch-gather .g-point {
  padding: 28px 32px;
  border-radius: 16px;
  background: #ffffff06;
  box-shadow: 0 0 0 1px #ffffff12;
}
.arch-gather .g-point.is-lit {
  box-shadow: var(--edge-light);
}
.arch-gather .g-point h4 {
  font-size: 26px;
  margin: 0 0 10px;
  color: var(--ink);
}
.arch-gather .g-point p {
  font-size: 20px;
  line-height: 1.55;
  margin: 0;
  color: var(--mute);
}
```

### デザイン上のコツ
- `data-spot-mode="hybrid"` ＋ `data-spot-start="0"` にすることで、入場直後は中央の収束モーション（`.mv`）だけに視線を集中させ、収束完了後に話し手のタイミングで要点 1→2→3 を点灯できます。
- 散逸要素（`.chip.mv`）の初期回転角は `±5°〜10°` 程度に留めると、品格を損なわずカオス感を表現できます。

---

## 5. Split Comparison / Before-After Melt（比較・時間短縮メルト）

### 用途
導入前（Before：暗め・重い）と導入後（After：明るい・速い）の劇的な差を対比するスライドです。`.melt`（時間バーが溶けて細い光線へ収束する演出）と `.rods`（工程バー群の短縮比較）を組み合わせます。

### 推奨スポットライト設定
- `data-spot-mode="manual"`
- `data-spot-start="1"`

### HTML 構造

```html
<section class="slide arch-melt"
  data-chapter="04"
  data-chapter-label="IMPACT"
  data-spot-mode="manual"
  data-spot-start="1">

  <div class="light-noon" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">04 / BEFORE &amp; AFTER</span>
    <h2>月次集計の所要時間を、12 時間から 15 分へ</h2>
  </header>

  <div class="split-compare">
    <!-- 左：現状（暗め） -->
    <div class="pane pane-before spot-item" data-spot-step="1" data-spot-radius="540">
      <span class="pane-tag">BEFORE</span>
      <div class="big-stat">12<span>時間 / 月</span></div>
      <div class="rods" aria-label="従来工程の内訳">
        <div class="rod" style="--w:100%"><span>データ収集・転記</span><em>5.5h</em></div>
        <div class="rod" style="--w:78%"><span>突合・目視チェック</span><em>4.0h</em></div>
        <div class="rod" style="--w:52%"><span>差し戻し修正</span><em>2.5h</em></div>
      </div>
    </div>

    <!-- 右：改善後（メルト演出） -->
    <div class="pane pane-after spot-item" data-spot-step="2" data-spot-radius="560">
      <span class="pane-tag">AFTER</span>
      <div class="big-stat accent">15<span>分 / 月</span></div>

      <div class="melt" aria-label="12時間から15分への短縮可視化">
        <div class="melt-ghost"></div>
        <div class="melt-bar"></div>
        <div class="melt-caption">−97.9% の工数削減</div>
      </div>

      <p class="after-note">
        <svg class="check-ico" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">
          <path class="tick" pathLength="1" d="M4 12.5 L9.5 18 L20 6.5"></path>
        </svg>
        自動検証パイプラインにより、確認作業のみへ集約
      </p>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-melt .slide-head {
  position: absolute;
  left: 120px;
  top: 92px;
}
.arch-melt .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 12px;
}
.arch-melt .slide-head h2 {
  font-size: 50px;
  margin: 0;
  color: var(--ink);
}

.arch-melt .split-compare {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 290px;
  bottom: 120px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 72px;
}

.arch-melt .pane {
  padding: 48px 52px;
  border-radius: 22px;
  display: flex;
  flex-direction: column;
}
.arch-melt .pane-before {
  background: #ffffff04;
  box-shadow: 0 0 0 1px #ffffff12;
}
.arch-melt .pane-after {
  background: linear-gradient(180deg, #ffffff0b 0%, #ffffff02 100%);
  box-shadow: 0 0 0 1px #ffffff16;
}
.arch-melt .pane-after.is-lit {
  box-shadow: var(--edge-light);
}

.arch-melt .pane-tag {
  font-size: 18px;
  letter-spacing: 0.22em;
  color: var(--mute);
  margin-bottom: 20px;
}
.arch-melt .big-stat {
  font-size: 92px;
  font-weight: 700;
  line-height: 1;
  color: var(--mute);
  font-variant-numeric: tabular-nums;
  margin-bottom: 48px;
}
.arch-melt .big-stat.accent {
  color: var(--ink);
  text-shadow: 0 0 42px #cfdcff44;
}
.arch-melt .big-stat span {
  font-size: 28px;
  font-weight: 400;
  margin-left: 12px;
  color: var(--mute);
}

/* .rods: 従来工程の棒群 */
.arch-melt .rods {
  display: flex;
  flex-direction: column;
  gap: 22px;
}
.arch-melt .rod {
  position: relative;
  width: var(--w);
  padding: 16px 20px;
  border-radius: 10px;
  background: #ffffff0d;
  display: flex;
  justify-content: space-between;
  gap: 24px;
  min-width: max-content; /* 値が小さい棒でも文字を縦に割らない */
  font-size: 20px;
  color: var(--mute);
}
.arch-melt .rod em {
  font-style: normal;
  font-variant-numeric: tabular-nums;
}

/* .melt: ゴーストバー＋溶けて光線になる実体バー */
.arch-melt .melt {
  position: relative;
  margin-top: 12px;
  height: 92px;
}
.arch-melt .melt-ghost {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  height: 44px;
  border-radius: 10px;
  border: 1px dashed #ffffff33;
  background: #ffffff04;
}
.arch-melt .melt-bar {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 44px;
  border-radius: 10px;
  background: linear-gradient(90deg, #ffffff 0%, #cfdcff 100%);
  transition: width 1.35s var(--ease-expo) 0.2s, box-shadow 1.2s ease 0.4s;
}
.arch-melt .pane-after.is-lit .melt-bar {
  width: 6px;
  box-shadow: 0 0 36px 8px #dfe8ff80;
}
.arch-melt .melt-caption {
  position: absolute;
  left: 24px;
  top: 60px;
  font-size: 22px;
  font-weight: 600;
  color: var(--ink);
}

.arch-melt .after-note {
  margin-top: auto;
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 22px;
  color: var(--ink);
}
```

### デザイン上のコツ
- 左ペイン（Before）は彩度と輝度を抑え、右ペイン（After）が `.is-lit` になった瞬間に `.melt-bar` が `width: 100%` → `6px` へ溶けて強いブルーム（`0 0 36px 8px #dfe8ff80`）を放つ設計にすると、削減幅が直感的に伝わります。
- 破線ゴースト（`.melt-ghost`）を残すことで、「元の 100% に対してどれだけ縮んだか」の比較基準が消えません。

---

## 6. 3D Isometric Stack with Light Axis（3D積層・光軸貫通）

### 用途
システムアーキテクチャ、技術スタック、データ基盤の多層構造を見せるシグネチャー型です。斜め俯瞰の 3D レイヤー（`.stack`）を垂直の黄金光軸（`.ax`）が貫通し、各層の役割を右側の注釈で順次解説します。

> **推奨アップグレード版**: 光源オーブ（`.sp-src`）・各貫通点の楕円リング（`.sp-ring`）・画面内UIモック／実画面への放射照射・左引き出し線・分断（`is-broken`）／統合分岐（`is-merge`）の 3 形態を備えた看板アーキタイプ **`38. arch-stack-pierce`** が `references/numeric-visuals-and-pierce.md` にあります。複数画面を 1 つの共通キーで貫通紹介するときは、まず `arch-stack-pierce` を優先採用してください。

### 推奨スポットライト設定
- `data-spot-mode="hybrid"`（全体観を自動で見せる場合は `auto`）
- `data-spot-start="0"`

### HTML 構造

```html
<section class="slide arch-stack"
  data-chapter="05"
  data-chapter-label="ARCHITECTURE"
  data-spot-mode="hybrid"
  data-spot-start="0">

  <div class="light-pool arch-stack-pool" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">05 / SYSTEM ARCHITECTURE</span>
    <h2>3 層構造を貫く、単一データパイプライン</h2>
  </header>

  <!-- 左：3Dアイソメトリック積層（.stack）＋垂直光軸（.ax） -->
  <div class="stack-stage" aria-hidden="true">
    <div class="ax"></div>
    <div class="stack">
      <div class="layer layer-3"><span>03 / PRESENTATION UI</span></div>
      <div class="layer layer-2"><span>02 / ORCHESTRATION ENGINE</span></div>
      <div class="layer layer-1"><span>01 / UNIFIED DATA LAKE</span></div>
    </div>
  </div>

  <!-- 右：各層に対応する順次スポットライト解説 -->
  <div class="stack-notes">
    <div class="stack-note spot-item" data-spot-step="1" data-spot-radius="420">
      <span class="note-kicker">LAYER 03</span>
      <h3>意思決定インターフェース</h3>
      <p>リアルタイム指標と承認アクションを単一画面に統合</p>
    </div>
    <div class="stack-note spot-item" data-spot-step="2" data-spot-radius="420">
      <span class="note-kicker">LAYER 02</span>
      <h3>自律オーケストレーション</h3>
      <p>バリデーション・変換・通知をイベント駆動で非同期実行</p>
    </div>
    <div class="stack-note spot-item" data-spot-step="3" data-spot-radius="420">
      <span class="note-kicker">LAYER 01</span>
      <h3>正規化データ基盤</h3>
      <p>全業務ログをバージョン管理付きで永続化</p>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-stack .slide-head {
  position: absolute;
  left: 120px;
  top: 88px;
}
.arch-stack .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 12px;
}
.arch-stack .slide-head h2 {
  font-size: 50px;
  margin: 0;
  color: var(--ink);
}

.arch-stack .arch-stack-pool {
  position: absolute;
  left: 520px;
  top: 580px;
  width: 720px;
  height: 520px;
  transform: translate(-50%, -50%);
  background: radial-gradient(ellipse at center, #ffd23f1a 0%, #cfdcff0a 45%, transparent 72%);
}

.arch-stack .stack-stage {
  position: absolute;
  left: 140px;
  top: 240px;
  width: 820px;
  height: 740px;
  perspective: 1600px;
}

/* 垂直光軸（.ax） */
.arch-stack .ax {
  position: absolute;
  left: 50%;
  top: 20px;
  bottom: 40px;
  width: 4px;
  transform: translateX(-50%);
  background: linear-gradient(180deg, transparent 0%, var(--glow-gold-soft) 18%, var(--glow-gold) 55%, transparent 100%);
  box-shadow: 0 0 28px 6px #ffd23f66;
  clip-path: inset(0 -40px 100% -40px);
  transition: clip-path 1.2s var(--ease-expo) 0.45s;
  z-index: 3;
}
.arch-stack.is-active .ax {
  clip-path: inset(0 -40px 0 -40px);
}

.arch-stack .stack {
  position: relative;
  width: 100%;
  height: 100%;
  transform-style: preserve-3d;
}

.arch-stack .layer {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 440px;
  height: 440px;
  margin-left: -220px;
  margin-top: -220px;
  border-radius: 26px;
  background: linear-gradient(135deg, #ffffff14 0%, #ffffff05 100%);
  box-shadow: 0 0 0 1px #ffffff2b, 0 24px 60px #000000aa;
  backdrop-filter: blur(6px);
  display: flex;
  align-items: flex-end;
  padding: 28px;
  transition: transform 1.1s var(--ease-expo), opacity 0.9s ease;
  opacity: 0;
}
.arch-stack .layer span {
  font-size: 18px;
  letter-spacing: 0.14em;
  color: var(--ink);
}

.arch-stack .layer-3 { transform: translateY(-220px) rotateX(62deg) rotateZ(-35deg); }
.arch-stack .layer-2 { transform: translateY(-35px)  rotateX(62deg) rotateZ(-35deg); }
.arch-stack .layer-1 { transform: translateY(150px)  rotateX(62deg) rotateZ(-35deg); }

.arch-stack.is-active .layer-3 { opacity: 1; transform: translateY(-185px) rotateX(62deg) rotateZ(-35deg); transition-delay: 0.1s; }
.arch-stack.is-active .layer-2 { opacity: 1; transform: translateY(0px)    rotateX(62deg) rotateZ(-35deg); transition-delay: 0.25s; }
.arch-stack.is-active .layer-1 { opacity: 1; transform: translateY(185px)  rotateX(62deg) rotateZ(-35deg); transition-delay: 0.4s; }

.arch-stack .stack-notes {
  position: absolute;
  right: 120px;
  top: 300px;
  width: 720px;
  display: flex;
  flex-direction: column;
  gap: 32px;
}
.arch-stack .stack-note {
  padding: 28px 36px;
  border-radius: 18px;
  background: #ffffff05;
  box-shadow: 0 0 0 1px #ffffff12;
}
.arch-stack .stack-note.is-lit {
  box-shadow: var(--edge-light);
}
.arch-stack .note-kicker {
  display: block;
  font-size: 16px;
  letter-spacing: 0.18em;
  color: var(--glow-gold-soft);
  margin-bottom: 8px;
}
.arch-stack .stack-note h3 {
  font-size: 30px;
  margin: 0 0 8px;
  color: var(--ink);
}
.arch-stack .stack-note p {
  font-size: 21px;
  margin: 0;
  color: var(--mute);
}
```

### デザイン上のコツ
- アイソメトリック角度は `rotateX(62deg) rotateZ(-35deg)`、層間隔は `185px` を基準にすると、3 層が重なりすぎず美しく抜けます。
- 垂直光軸 `.ax` は `clip-path: inset(0 -40px 100% -40px)` → `inset(0 -40px 0 -40px)` で上から下へ貫通させると、左右の光暈（box-shadow）を切らずにレーザー状の描画ができます。
- 層数は **3〜4 層まで**が限界です。5 層以上ある場合は 3 層にグルーピングしてください。

---

## 7. Unit-Data & Big KPI Spotlight（定量KPI・単位データ可視化）

### 用途
「60 件中 48 件を自動化」「応答時間 92% 削減」など、定量的な成果を巨大な数字と単位ドットマトリクス（Unit-Data）で直感的に見せる型です。`data-spot-keep="true"` により、段階的に積み上がる成果を点灯維持します。

### 推奨スポットライト設定
- `data-spot-mode="manual"`
- `data-spot-start="1"`
- `data-spot-keep="true"`

### HTML 構造

```html
<section class="slide arch-kpi"
  data-chapter="06"
  data-chapter-label="METRICS"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true">

  <div class="light-noon" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">06 / QUANTITATIVE IMPACT</span>
    <h2>対象 60 業務のうち、48 業務を完全自動化</h2>
  </header>

  <div class="kpi-layout">
    <!-- 左：段階的に点灯維持するビッグKPI群 -->
    <div class="kpi-col">
      <div class="kpi-block spot-item" data-spot-step="1" data-spot-radius="460">
        <div class="kpi-num">80<span>%</span></div>
        <div class="kpi-label">完全自動化カバー率（48 / 60 業務）</div>
      </div>

      <div class="kpi-block spot-item" data-spot-step="2" data-spot-radius="460">
        <div class="kpi-num">340<span>h/月</span></div>
        <div class="kpi-label">創出されたエンジニアリング時間</div>
      </div>

      <div class="kpi-block spot-item" data-spot-step="3" data-spot-radius="460">
        <div class="kpi-num">0<span>件</span></div>
        <div class="kpi-label">移行後 6 ヶ月間の重大インシデント</div>
      </div>
    </div>

    <!-- 右：60マスの単位データマトリクス（10列×6行） -->
    <div class="unit-panel spot-item" data-spot-step="1" data-spot-radius="580">
      <div class="unit-grid" aria-label="60業務の内訳：48件自動化、12件半自動">
        <!-- 自動化済み 48 マス（.u-lit）※実装時は 48 個配置 -->
        <span class="u u-lit"></span><span class="u u-lit"></span><span class="u u-lit"></span><span class="u u-lit"></span><span class="u u-lit"></span>
        <span class="u u-lit"></span><span class="u u-lit"></span><span class="u u-lit"></span><span class="u u-lit"></span><span class="u u-lit"></span>
        <!-- ...合計48個の .u.u-lit ... -->
        <!-- 半自動 / 対象外 12 マス（.u）※実装時は 12 個配置 -->
        <span class="u"></span><span class="u"></span><span class="u"></span><span class="u"></span><span class="u"></span>
        <span class="u"></span><span class="u"></span><span class="u"></span><span class="u"></span><span class="u"></span>
        <span class="u"></span><span class="u"></span>
      </div>
      <div class="unit-legend">
        <span><i class="dot lit"></i>完全自動化（48）</span>
        <span><i class="dot"></i>人手承認を残す領域（12）</span>
      </div>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-kpi .slide-head {
  position: absolute;
  left: 120px;
  top: 92px;
}
.arch-kpi .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 12px;
}
.arch-kpi .slide-head h2 {
  font-size: 50px;
  margin: 0;
  color: var(--ink);
}

.arch-kpi .kpi-layout {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 290px;
  bottom: 120px;
  display: grid;
  grid-template-columns: 1fr 760px;
  gap: 80px;
  align-items: center;
}

.arch-kpi .kpi-col {
  display: flex;
  flex-direction: column;
  gap: 44px;
}
.arch-kpi .kpi-num {
  font-size: 96px;
  font-weight: 700;
  line-height: 0.95;
  letter-spacing: -0.03em;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}
.arch-kpi .kpi-num span {
  font-size: 32px;
  font-weight: 400;
  margin-left: 8px;
  color: var(--mute);
}
.arch-kpi .kpi-label {
  margin-top: 10px;
  font-size: 22px;
  color: var(--mute);
}

.arch-kpi .unit-panel {
  padding: 44px;
  border-radius: 22px;
  background: #ffffff05;
  box-shadow: var(--edge-light);
}
.arch-kpi .unit-grid {
  display: grid;
  grid-template-columns: repeat(10, 1fr);
  gap: 14px;
}
.arch-kpi .u {
  aspect-ratio: 1;
  border-radius: 10px;
  background: #ffffff12;
  transition: background 0.6s var(--ease-expo), box-shadow 0.6s var(--ease-expo);
}
.arch-kpi .unit-panel.is-lit .u.u-lit {
  background: linear-gradient(180deg, #ffffff 0%, #cfdcff 100%);
  box-shadow: 0 0 22px #cfdcff55;
}

.arch-kpi .unit-legend {
  margin-top: 28px;
  display: flex;
  gap: 32px;
  font-size: 19px;
  color: var(--mute);
}
.arch-kpi .unit-legend .dot {
  display: inline-block;
  width: 14px;
  height: 14px;
  border-radius: 4px;
  background: #ffffff22;
  margin-right: 10px;
  vertical-align: -1px;
}
.arch-kpi .unit-legend .dot.lit {
  background: var(--ink);
  box-shadow: 0 0 12px #cfdcff88;
}
```

### デザイン上のコツ
- 同じ `data-spot-step="1"` を複数要素（KPI 1 と 60 マスパネル）に付与すると、1 回の操作で連動点灯できます。
- 単位データは **1 マス＝1 業務 / 1 分 / 1 チーム** のように現実の 1 単位へ対応させると、円グラフより圧倒的に説得力が増します。
- 数字には必ず `font-variant-numeric: tabular-nums` を指定し、縦のラインを揃えます。

---

## 8. Timeline / Roadmap Step Beam（ロードマップ・時系列照射）

### 用途
四半期計画、導入フェーズ、プロジェクトの歩みなど 4〜5 段階の時系列を左から右へスポットライトで順に追う進行型です。`data-spot-keep="true"` で進捗が伸びていく感覚を作ります。

### 推奨スポットライト設定
- `data-spot-mode="manual"`
- `data-spot-start="1"`
- `data-spot-keep="true"`

### HTML 構造

```html
<section class="slide arch-roadmap"
  data-chapter="07"
  data-chapter-label="ROADMAP"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true">

  <div class="light-dawn" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">07 / ROADMAP</span>
    <h2>全社展開に向けた 4 フェーズ計画</h2>
  </header>

  <div class="beam-track">
    <div class="beam-line" aria-hidden="true"></div>

    <article class="phase spot-item" data-spot-step="1" data-spot-radius="360">
      <div class="phase-node">
        <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
          <path class="tick" pathLength="1" d="M5 12.5 L10 17.5 L19 7"></path>
        </svg>
      </div>
      <span class="phase-time">Q1 / 完了</span>
      <h3>基盤検証</h3>
      <p>PoC 完了とコア API の性能ベンチマーク達成</p>
    </article>

    <article class="phase spot-item" data-spot-step="2" data-spot-radius="360">
      <div class="phase-node"></div>
      <span class="phase-time">Q2 / 進行中</span>
      <h3>先行部署導入</h3>
      <p>東京 B チーム 48 業務の本番切替と運用定着</p>
    </article>

    <article class="phase spot-item" data-spot-step="3" data-spot-radius="360">
      <div class="phase-node"></div>
      <span class="phase-time">Q3 / 予定</span>
      <h3>横展開</h3>
      <p>他 4 拠点へのテンプレート展開と権限統合</p>
    </article>

    <article class="phase spot-item" data-spot-step="4" data-spot-radius="360">
      <div class="phase-node"></div>
      <span class="phase-time">Q4 / 目標</span>
      <h3>自律運用</h3>
      <p>異常検知の自動復旧と全社標準基盤化</p>
    </article>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-roadmap .slide-head {
  position: absolute;
  left: 120px;
  top: 96px;
}
.arch-roadmap .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 12px;
}
.arch-roadmap .slide-head h2 {
  font-size: 52px;
  margin: 0;
  color: var(--ink);
}

.arch-roadmap .beam-track {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 390px;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 36px;
}

.arch-roadmap .beam-line {
  position: absolute;
  left: 24px;
  right: 24px;
  top: 24px;
  height: 2px;
  background: linear-gradient(90deg, #ffffff55 0%, #ffffff18 100%);
}

.arch-roadmap .phase {
  position: relative;
  padding-top: 76px;
}
.arch-roadmap .phase-node {
  position: absolute;
  left: 0;
  top: 0;
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--slide-bg);
  box-shadow: 0 0 0 1px #ffffff33;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: box-shadow 0.6s var(--ease-expo), background 0.6s var(--ease-expo);
}
.arch-roadmap .phase.is-lit .phase-node {
  background: #ffffff14;
  box-shadow: 0 0 0 1.5px var(--ink), 0 0 28px #cfdcff88;
}

.arch-roadmap .phase-time {
  display: block;
  font-size: 18px;
  letter-spacing: 0.14em;
  color: var(--mute);
  margin-bottom: 14px;
}
.arch-roadmap .phase h3 {
  font-size: 34px;
  margin: 0 0 16px;
  color: var(--ink);
}
.arch-roadmap .phase p {
  font-size: 21px;
  line-height: 1.6;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 完了フェーズのノードには SVG の `.tick` を仕込むと、スポットライト到達と同時にチェックマークが滑らかに描かれます。
- フェーズ数は **4〜5 段階**が最適。各フェーズのテキストは「時期タグ＋短い見出し（6〜8 文字）＋1〜2 行説明」に統一して水平のリズムを保ちます。

---

## 9. App / Video Demo Frame（デモ・画面紹介エッジライト）

### 用途
Web アプリの操作デモ（`<video>`）や UI スクリーンショットを主役にし、光学エッジライトを当てたフレームの周囲に配置したコールアウト注釈を順番に光らせて説明する型です。

### 推奨スポットライト設定
- `data-spot-mode="manual"`
- `data-spot-start="1"`

### HTML 構造

```html
<section class="slide arch-demo"
  data-chapter="08"
  data-chapter-label="DEMO"
  data-spot-mode="manual"
  data-spot-start="1">

  <div class="light-pool arch-demo-pool" aria-hidden="true"></div>

  <header class="demo-head r">
    <span class="kicker">08 / LIVE WALKTHROUGH</span>
    <h2>1 クリックで完結する承認ワークフロー</h2>
  </header>

  <div class="demo-layout">
    <!-- 左：1400×788 比率のデモフレーム（光学エッジライト） -->
    <div class="demo-frame">
      <!-- 動画ファイルが無い間の代替枠。動画が読み込めると（.ready が付き）自動で隠れる -->
      <div class="hold"><span>デモ動画 assets/demo-workflow.mp4</span></div>
      <video src="assets/demo-workflow.mp4" autoplay loop muted playsinline></video>
      <!-- 静止画の場合は <img src="data:image/png;base64,..." alt="アプリ画面"> のように data URI で埋め込む（単一HTML完結） -->
    </div>

    <!-- 右：周囲のコールアウト注釈を順次ハイライト -->
    <aside class="demo-callouts">
      <div class="callout spot-item" data-spot-step="1" data-spot-radius="340">
        <span class="c-num">01</span>
        <h3>差分ハイライト</h3>
        <p>前回申請からの変更箇所だけを自動抽出して強調表示</p>
      </div>

      <div class="callout spot-item" data-spot-step="2" data-spot-radius="340">
        <span class="c-num">02</span>
        <h3>自動ポリシー検証</h3>
        <p>規程違反リスクを提出前にリアルタイムで判定</p>
      </div>

      <div class="callout spot-item" data-spot-step="3" data-spot-radius="340">
        <span class="c-num">03</span>
        <h3>即時同期</h3>
        <p>承認と同時に会計・Slack・台帳へ自動反映</p>
      </div>
    </aside>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-demo .demo-head {
  position: absolute;
  left: 80px;
  top: 56px;
}
.arch-demo .kicker {
  display: block;
  font-size: 16px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 8px;
}
.arch-demo .demo-head h2 {
  font-size: 42px;
  margin: 0;
  color: var(--ink);
}

.arch-demo .arch-demo-pool {
  position: absolute;
  left: 760px;
  top: 220px;
  width: 1100px;
  height: 360px;
  transform: translate(-50%, -50%);
  background: radial-gradient(ellipse at center, #cfdcff22 0%, transparent 70%);
}

.arch-demo .demo-layout {
  position: absolute;
  left: 80px;
  right: 80px;
  top: 196px;
  height: 788px;
  display: grid;
  grid-template-columns: 1320px 1fr;
  gap: 48px;
  align-items: center;
}

.arch-demo .demo-frame {
  position: relative;
  width: 1320px;
  height: 742px;
  border-radius: 18px;
  overflow: hidden;
  background: #0d0f12;
  box-shadow: var(--edge-light), 0 32px 90px #000000cc;
}
.arch-demo .demo-frame video,
.arch-demo .demo-frame img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

/* 動画の代替枠：読み込めるまで破線の空き枠を見せ，.ready（コントローラーが video の親に付与）で動画に切り替える */
.arch-demo .demo-frame .hold {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px dashed var(--hair);
  border-radius: inherit;
  font-size: 26px;
  color: var(--mute);
}
.arch-demo .demo-frame video { position: absolute; inset: 0; opacity: 0; cursor: pointer; }
.arch-demo .demo-frame.ready video { opacity: 1; }
.arch-demo .demo-frame.ready .hold { visibility: hidden; }

.arch-demo .demo-callouts {
  display: flex;
  flex-direction: column;
  gap: 28px;
}
.arch-demo .callout {
  padding: 28px 30px;
  border-radius: 16px;
  background: #ffffff05;
  box-shadow: 0 0 0 1px #ffffff12;
}
.arch-demo .callout.is-lit {
  background: #ffffff0b;
  box-shadow: var(--edge-light);
}
.arch-demo .c-num {
  display: block;
  font-size: 16px;
  letter-spacing: 0.16em;
  color: var(--mute);
  margin-bottom: 8px;
}
.arch-demo .callout h3 {
  font-size: 26px;
  margin: 0 0 10px;
  color: var(--ink);
}
.arch-demo .callout p {
  font-size: 19px;
  line-height: 1.55;
  margin: 0;
  color: var(--mute);
}
```

### デザイン上のコツ
- デモスライドのみ左右マージンを `120px` → `80px` へ広げ、動画・画面の視認面積（16:9 比率）を最大化します。
- 動画自体は常にクリアに見える状態を保ち、右側のコールアウト（`.callout.spot-item`）だけを順次照らすことで、聴衆が画面と説明を行き来しやすくなります。
- `<video>` には `autoplay loop muted playsinline` を必ず付与し、画面収録の解像度は 1920×1080（または 1440×810）に揃えます。
- 動画は容量の都合で単一HTMLに埋め込まず，同梱ファイル（`videos/*.mp4` など）を参照するのが標準です。ファイルが無い状態でも空き枠（`.hold`）が見えるので，納品前に動画の置き忘れに気づけます。納品時は「HTMLと同じ場所に `videos/` を置く」ことを案内してください。静止画は data URI で埋め込みます。

---

## 10. Closing Horizon（結び・地平線の光）

### 用途
クロージング、結論メッセージ、Next Action、質疑応答への導入スライドです。`.light-horizon` の静かな水平光の中に、3 本の線分（`.seg`）が 1 本の地平線へ収束し、余韻のある結びを作ります。

### 推奨スポットライト設定
- `data-spot-mode="auto"`
- `data-spot-start="1"`

### HTML 構造

```html
<section class="slide arch-closing"
  data-chapter="09"
  data-chapter-label="CLOSING"
  data-spot-mode="auto"
  data-spot-start="1">

  <!-- 地平線の半円グロー -->
  <div class="light-horizon arch-horizon-glow" aria-hidden="true"></div>

  <!-- 3本の水平セグメントが1本の地平線へ収束 -->
  <div class="horizon-segs" aria-hidden="true">
    <span class="seg seg-1"></span>
    <span class="seg seg-2"></span>
    <span class="seg seg-3"></span>
  </div>

  <div class="closing-copy spot-item" data-spot-step="1" data-spot-radius="720">
    <p class="eyebrow r" style="--d:0.4s">NEXT ACTION</p>
    <h2 class="closing-title r" style="--d:0.55s">
      来月より、全拠点のオンボーディングを開始します。
    </h2>
    <p class="closing-sub r" style="--d:0.75s">
      ご清聴ありがとうございました — ご質問・フィードバックをお待ちしています
    </p>
  </div>
</section>
```

### 専用 CSS スニペット

```css
.arch-closing {
  background: var(--slide-bg);
}

.arch-closing .arch-horizon-glow {
  position: absolute;
  left: 50%;
  bottom: -240px;
  width: 1680px;
  height: 760px;
  transform: translateX(-50%);
  background: radial-gradient(ellipse at 50% 50%, #cfdcff36 0%, #cfdcff12 38%, transparent 70%);
  clip-path: inset(0 0 50% 0);
  pointer-events: none;
}

.arch-closing .horizon-segs {
  position: absolute;
  left: 120px;
  right: 120px;
  bottom: 140px;
  height: 2px;
}
.arch-closing .seg {
  position: absolute;
  top: 0;
  height: 1.5px;
  background: linear-gradient(90deg, transparent, #ffffffcc, transparent);
  transition: left 1.2s var(--ease-expo) 0.2s, width 1.2s var(--ease-expo) 0.2s, opacity 0.9s ease;
}
.arch-closing .seg-1 { left: 4%;  width: 24%; opacity: 0.5; }
.arch-closing .seg-2 { left: 38%; width: 24%; opacity: 0.7; }
.arch-closing .seg-3 { left: 72%; width: 24%; opacity: 0.5; }

.arch-closing.is-active .seg-1,
.arch-closing.is-active .seg-2,
.arch-closing.is-active .seg-3 {
  left: 0;
  width: 100%;
  opacity: 0.9;
}

.arch-closing .closing-copy {
  position: absolute;
  left: 160px;
  right: 160px;
  top: 46%;
  transform: translateY(-50%);
  text-align: center;
}
.arch-closing .eyebrow {
  font-size: 19px;
  letter-spacing: 0.24em;
  color: var(--mute);
  margin: 0 0 28px;
}
.arch-closing .closing-title {
  font-size: 66px;
  line-height: 1.25;
  letter-spacing: -0.02em;
  color: var(--ink);
  margin: 0 0 36px;
}
.arch-closing .closing-sub {
  font-size: 25px;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 地平線グローは `clip-path: inset(0 0 50% 0)` で下半分を水平にスパッと切ることで、地平線から立ち上る静謐な光になります。
- 表紙（アーキタイプ 1）の 3 フレーム収束と対になるように、結びでも 3 本の `.seg` が 1 本の地平線へ収束する構造にすると、デッキ全体が首尾一貫した映像体験として締まります。
- 連絡先や QR コードを置く場合も、地平線より下の余白に最小限（1〜2 要素）で控えめに配置します。

---

## クイック選択ガイド（どの型を使うか）

| 伝えたい内容 | 推奨アーキタイプ | `data-spot-mode` |
| :--- | :--- | :--- |
| 表紙・タイトル導入 | 1. Cover Frame Merge | `auto` |
| 全体構成・目次・章切り替え | 2. Chapter Agenda / TOC | `manual` (`overview`) |
| 3 本柱・課題/原因/解決 | 3. 3-Column Sequential Spotlight | `manual` (`overview`) |
| 散在した課題の統合ストーリー | 4. Scattered-to-Aligned Gathering | `hybrid` |
| Before/After・劇的な時間/工数削減 | 5. Split Comparison / Before-After Melt | `manual` |
| システム構成・多層アーキテクチャ | 6. 3D Isometric Stack with Light Axis | `hybrid` / `auto` |
| 定量成果・KPI・件数比率 | 7. Unit-Data & Big KPI Spotlight | `manual` (`keep`) |
| ロードマップ・進捗ステップ | 8. Timeline / Roadmap Step Beam | `manual` (`keep`) |
| 画面デモ・動画ウォークスルー | 9. App / Video Demo Frame | `manual` |
| 結び・結論・次アクション | 10. Closing Horizon | `auto` |
