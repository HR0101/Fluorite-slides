# Fluorite-slides アーキタイプカタログ 2（11〜22 の 12 種）

`slide-archetypes.md` の 10 種（1〜10）に続く 12 種です．**黒背景・光で視線を導く世界観は同じ**ですが，構図を意図的に散らしてあります．1〜10 は「左上に見出し＋カードを並べる」型が中心なので，デッキ全体が単調にならないように，次の 3 系統を足しました．

| 系統 | 型 | 構図の特徴 |
| :--- | :--- | :--- |
| 言葉で見せる | 11 宣言 / 12 引用 / 13 章扉 | 見出しも枠も使わず，文字そのものを主役にする．大きな余白と中央・左寄せの非対称配置 |
| 構造で見せる | 14 比較表 / 15 工程フロー / 16 グラフ / 20 指標の壁 / 21 Q&A | 行・列・軸に光を通して順に読ませる |
| 物で見せる | 17 ギャラリー / 18 コード / 19 関係図 / 22 体制 | 画像・端末・軌道・斜めの並びなど，枠ごとに配置を変える |

共通ルールは `slide-archetypes.md` の「共通インターフェース契約」に従います（`.slide` / `.spot-item` / `data-spot-step` / `.r` / `.is-active` / `.no`）．`--glow-*` `--edge-light` `--ease-expo` と `.tick` は基盤（`viewport-base.css`）に入っているので貼りません．

> **使い方**: 使う型の「専用 CSS」だけを貼ります．`data-spot-keep="true"` の型では，通過済みの要素に `.is-past`（`--past-opacity`）が付くので，累積して見せたい印は `.is-lit` と `.is-past` の両方に当てています．見出し（`.slide-head`）を持つ型（14〜16，17〜22）を使うときは，下の「共通 CSS」を **1 回だけ** 先に貼ります．時間差演出型に変換する手順は `spotlight-engine.md` §7 のとおりです（`.spot-item` を `lit is-lit` ＋ `--d` に置き換える）．

---

## 共通 CSS（見出しを持つ型を使うとき 1 回だけ）

```css
:is(.arch-matrix, .arch-flow, .arch-chart, .arch-gallery, .arch-code, .arch-orbit, .arch-wall, .arch-faq, .arch-team) .slide-head {
  position: absolute;
  left: 120px;
  top: 88px;
  z-index: 2;
}
:is(.arch-matrix, .arch-flow, .arch-chart, .arch-gallery, .arch-code, .arch-orbit, .arch-wall, .arch-faq, .arch-team) .kicker {
  display: block;
  font-size: 18px;
  letter-spacing: 0.2em;
  color: var(--mute);
  margin-bottom: 12px;
}
:is(.arch-matrix, .arch-flow, .arch-chart, .arch-gallery, .arch-code, .arch-orbit, .arch-wall, .arch-faq, .arch-team) .slide-head h2 {
  font-size: 52px;
  margin: 0;
  color: var(--ink);
}
```

---

## 11. Statement / 一文宣言（言葉に光を当てる）

### 用途
スライド全体を 1 つの文で使い，**キーフレーズだけに順に光を当てて**読ませる型です．原則・結論・方針表明・「今日いちばん伝えたい一文」に向きます．見出しもカードも置きません．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（光を当てたフレーズは残す）
- フレーズは 2〜3 個．1 フレーズは 8〜14 字まで．
- 光の文法: 下線光（`motion-choreography.md` §7 の `.lg-underline` と同じ考え方．本型は CSS 内蔵）

### HTML 構造
```html
<section class="slide arch-statement"
  data-chapter="10"
  data-chapter-label="宣言"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true">

  <div class="light-noon" aria-hidden="true"></div>

  <div class="st-wrap">
    <p class="st-text r" style="--d:0.2s">
      <span class="st-ph spot-item" data-spot-step="1" data-spot-radius="560">確認できたことだけ</span>を、<br>
      <span class="st-ph spot-item" data-spot-step="2" data-spot-radius="560">確認できていないこと</span>とともに、<br>
      <span class="st-ph spot-item" data-spot-step="3" data-spot-radius="560">そのまま</span>報告する。
    </p>
  </div>
  <p class="st-foot r" style="--d:0.5s">報告の原則</p>
</section>
```

### 専用 CSS スニペット
```css
.arch-statement { --dim-opacity: 0.3; }

.arch-statement .st-wrap {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  padding: 0 120px;
}
/* 文全体は 30% の白，フレーズだけが点灯で 100% に上がる */
.arch-statement .st-text {
  margin: 0;
  font-size: 100px;
  line-height: 1.4;
  font-weight: 700;
  letter-spacing: -0.01em;
  color: #ffffff4d;
}
.arch-statement .st-ph {
  color: var(--ink);
  background-image: linear-gradient(var(--glow-gold), var(--glow-gold));
  background-repeat: no-repeat;
  background-position: 0 96%;
  background-size: 0 6px;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
  transition:
    opacity 0.65s var(--ease-expo),
    filter 0.65s var(--ease-expo),
    background-size 0.9s var(--ease-expo) 0.15s;
}
.arch-statement .st-ph.is-lit,
.arch-statement .st-ph.is-past,
.arch-statement.is-overview .st-ph {
  background-size: 100% 6px;
}
.arch-statement .st-foot {
  position: absolute;
  right: 120px;
  bottom: 120px;
  margin: 0;
  font-size: 22px;
  letter-spacing: 0.2em;
  color: var(--mute);
}
```

### デザイン上のコツ
- 位置決めに `transform` を使う要素へ `.r` を付けない（`.r` が `transform` を上書きする）．中央寄せは `.st-wrap` のような外側のラッパーで行う．
- 文字は 100px 前後．これより小さくなるなら宣言ではなく本文の型（3 や 7）を使う．
- 下線の金色（`--glow-gold`）は 1 スライドの全フレーズで共通にし，色数を増やさない．

---

## 12. Quote / 引用・証言（光のたまりに置く一言）

### 用途
顧客の声・先行事例の言葉・規程の一節などを，**出典つき**で見せる型です．引用符を光で描き，本文は大きく，出典は 1 ステップ遅れて灯します．

### 推奨スポットライト設定
- `data-spot-mode="manual"`（ステップ 1: 本文 / ステップ 2: 出典）
- 光の文法: 縁光（引用の左罫が金色に変わる）＋点光（`.light-pool` を右上に置く）

### HTML 構造
```html
<section class="slide arch-quote"
  data-chapter="11"
  data-chapter-label="声"
  data-spot-mode="manual"
  data-spot-start="1">

  <div class="light-pool arch-quote-pool" aria-hidden="true"></div>
  <span class="qt-mark" aria-hidden="true">“</span>

  <blockquote class="qt-body spot-item" data-spot-step="1" data-spot-radius="700">
    <p>初めて、報告書を読む前に<br>「何が分かっていないか」が分かりました。</p>
  </blockquote>

  <footer class="qt-src spot-item" data-spot-step="2" data-spot-radius="420">
    <span class="qt-name">山田 花子</span>
    <span class="qt-role">運用部門 リーダー / 導入 6 か月後のインタビュー</span>
  </footer>
</section>
```

### 専用 CSS スニペット
```css
.arch-quote .arch-quote-pool {
  position: absolute;
  right: -80px;
  top: -120px;
  width: 1100px;
  height: 760px;
  background: radial-gradient(ellipse at center, #cfdcff22 0%, transparent 68%);
}
.arch-quote .qt-mark {
  position: absolute;
  left: 96px;
  top: 20px;
  font-family: 'Noto Serif JP', 'Hiragino Mincho ProN', serif;
  font-size: 560px;
  line-height: 1;
  font-weight: 700;
  background: linear-gradient(180deg, #ffffff3a 0%, #ffffff00 78%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  user-select: none;
}
.arch-quote .qt-body {
  position: absolute;
  left: 340px;
  right: 180px;
  top: 290px;
  margin: 0;
  padding-left: 44px;
  border-left: 1px solid var(--hair);
  transition:
    opacity 0.65s var(--ease-expo),
    filter 0.65s var(--ease-expo),
    border-color 0.65s var(--ease-expo);
}
.arch-quote .qt-body.is-lit,
.arch-quote.is-overview .qt-body {
  border-left-color: var(--glow-gold);
}
.arch-quote .qt-body p {
  margin: 0;
  font-size: 60px;
  line-height: 1.6;
  font-weight: 500;
  color: var(--ink);
}
.arch-quote .qt-src {
  position: absolute;
  left: 384px;
  right: 180px;
  bottom: 150px;
  display: flex;
  align-items: baseline;
  gap: 28px;
}
.arch-quote .qt-name {
  font-size: 32px;
  font-weight: 600;
  color: var(--ink);
}
.arch-quote .qt-role {
  font-size: 22px;
  letter-spacing: 0.1em;
  color: var(--mute);
}
```

### デザイン上のコツ
- 本文は 3 行以内．長い引用は要旨だけを残し，全文は別スライドかノートへ．
- 引用符は装飾に徹する．`aria-hidden="true"` を付けて読み上げから外す．
- 実在の人物・組織の言葉は，本人の了承を得たものだけを置く．サンプルの名前は差し替える．

---

## 13. Chapter Divider / 章扉（輪郭の巨大数字と走る水平光）

### 用途
章の切れ目に入れる扉です．巨大な数字を輪郭線だけで描き，その下を水平の光が走ります．デッキのリズムを切り替え，聞き手に「ここから別の話」と伝えます．時間差演出型（キー操作なしで 1 枚で完結）です．

### 推奨スポットライト設定
- `data-spot-mode="auto"`（`.spot-item` を置かない）
- 光の文法: 地平光（`.light-horizon`）＋走査（水平線が左から右へ）

### HTML 構造
```html
<section class="slide arch-divider"
  data-chapter="12"
  data-chapter-label="第3章"
  data-spot-mode="auto"
  data-spot-start="1">

  <div class="light-horizon" aria-hidden="true"></div>
  <span class="dv-num" aria-hidden="true">03</span>
  <div class="dv-line" aria-hidden="true"></div>

  <div class="dv-copy">
    <p class="eyebrow r" style="--d:0.5s">CHAPTER 03</p>
    <h2 class="dv-title r" style="--d:0.65s">検証</h2>
    <p class="dv-sub r" style="--d:0.85s">数字で確かめ，まだ確かめていない点も明示する</p>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-divider .dv-num {
  position: absolute;
  left: 96px;
  top: 50%;
  margin-top: -230px;
  font-size: 460px;
  line-height: 0.95;
  font-weight: 800;
  letter-spacing: -0.04em;
  color: transparent;
  -webkit-text-stroke: 2px #ffffff30;
  font-variant-numeric: tabular-nums;
  transition: -webkit-text-stroke-color 1.6s var(--ease-expo) 0.3s;
}
.arch-divider.is-active .dv-num {
  -webkit-text-stroke-color: #ffffff6e;
}
.arch-divider .dv-line {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 820px;
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, var(--ink) 50%, transparent 100%);
  transform: scaleX(0);
  transform-origin: left center;
  transition: transform 1.6s var(--ease-expo) 0.4s;
}
.arch-divider.is-active .dv-line {
  transform: scaleX(1);
}
.arch-divider .dv-copy {
  position: absolute;
  left: 1020px;
  right: 120px;
  top: 360px;
}
.arch-divider .eyebrow {
  font-size: 22px;
  letter-spacing: 0.3em;
  color: var(--mute);
  margin: 0 0 20px;
}
.arch-divider .dv-title {
  font-size: 148px;
  line-height: 1.1;
  font-weight: 700;
  margin: 0 0 32px;
  color: var(--ink);
}
.arch-divider .dv-sub {
  font-size: 30px;
  line-height: 1.6;
  color: var(--mute);
  margin: 0;
}
```

### デザイン上のコツ
- 章扉は 1 デッキに 2〜4 枚まで．多すぎると本編が薄く見える．
- 数字は輪郭だけにして，題名を白で読ませる．数字と題名が同じ重さにならないようにする．
- 章扉の直後は，構造で見せる型（14〜16）か手動ステップ型で始め，リズムを変える．

---

## 14. Matrix Compare / 比較表（行ごとに点灯，推奨列に縦の光）

### 用途
3 案を 4 つの観点で比べる表です．**行を 1 つずつ点灯**して読ませ，推奨案の列だけに縦の光を通します．選定理由・製品比較・方式選択に使います．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（行ステップ 1〜4）
- 光の文法: 柱光（推奨列を通る縦の光）＋縁光

### HTML 構造
```html
<section class="slide arch-matrix"
  data-chapter="13"
  data-chapter-label="比較"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true">

  <div class="light-noon" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">13 / COMPARISON</span>
    <h2>3 つの方式を，4 つの観点で比べる</h2>
  </header>

  <div class="mx-table">
    <div class="mx-glow" aria-hidden="true"></div>

    <div class="mx-row mx-headrow">
      <span></span><span>方式 A</span><span class="rec">方式 B（推奨）</span><span>方式 C</span>
    </div>

    <div class="mx-row spot-item" data-spot-step="1" data-spot-radius="640">
      <span class="mx-crit">導入コスト</span>
      <span class="mx-cell"><i class="pip pn"></i><em>高い</em></span>
      <span class="mx-cell"><i class="pip pf"></i><em>低い</em></span>
      <span class="mx-cell"><i class="pip ph"></i><em>中程度</em></span>
    </div>
    <div class="mx-row spot-item" data-spot-step="2" data-spot-radius="640">
      <span class="mx-crit">運用の手間</span>
      <span class="mx-cell"><i class="pip ph"></i><em>中程度</em></span>
      <span class="mx-cell"><i class="pip pf"></i><em>ほぼ不要</em></span>
      <span class="mx-cell"><i class="pip pn"></i><em>常時必要</em></span>
    </div>
    <div class="mx-row spot-item" data-spot-step="3" data-spot-radius="640">
      <span class="mx-crit">拡張のしやすさ</span>
      <span class="mx-cell"><i class="pip pf"></i><em>高い</em></span>
      <span class="mx-cell"><i class="pip pf"></i><em>高い</em></span>
      <span class="mx-cell"><i class="pip pn"></i><em>低い</em></span>
    </div>
    <div class="mx-row spot-item" data-spot-step="4" data-spot-radius="640">
      <span class="mx-crit">監査への対応</span>
      <span class="mx-cell"><i class="pip pn"></i><em>未対応</em></span>
      <span class="mx-cell"><i class="pip pf"></i><em>標準対応</em></span>
      <span class="mx-cell"><i class="pip ph"></i><em>一部対応</em></span>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-matrix .mx-table {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 290px;
}
.arch-matrix .mx-glow {
  position: absolute;
  top: -24px;
  bottom: -24px;
  left: calc(420px + (100% - 420px) / 3);
  width: calc((100% - 420px) / 3);
  background: linear-gradient(180deg, #cfdcff26 0%, #cfdcff08 100%);
  box-shadow: inset 1px 0 0 #ffffff1c, inset -1px 0 0 #ffffff1c;
  border-radius: 20px;
}
.arch-matrix .mx-row {
  position: relative;
  display: grid;
  grid-template-columns: 420px repeat(3, 1fr);
  align-items: center;
  height: 128px;
  padding: 0;
  border-radius: 18px;
  transition:
    opacity 0.65s var(--ease-expo),
    filter 0.65s var(--ease-expo),
    background 0.65s var(--ease-expo),
    box-shadow 0.65s var(--ease-expo);
}
.arch-matrix .mx-row.is-lit {
  background: #ffffff0a;
  box-shadow: 0 0 0 1px #ffffff18;
}
.arch-matrix .mx-headrow {
  height: 72px;
  font-size: 24px;
  letter-spacing: 0.08em;
  color: var(--mute);
}
.arch-matrix .mx-headrow span {
  text-align: center;
}
.arch-matrix .mx-headrow .rec {
  color: var(--ink);
  font-weight: 700;
}
.arch-matrix .mx-crit {
  padding-left: 36px;
  font-size: 32px;
  font-weight: 600;
  color: var(--ink);
}
.arch-matrix .mx-cell {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  font-size: 26px;
  color: var(--mute);
}
.arch-matrix .mx-cell em {
  font-style: normal;
}
.arch-matrix .pip {
  display: inline-block;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  box-shadow: inset 0 0 0 2px var(--ink);
}
.arch-matrix .pip.pf { background: var(--ink); }
.arch-matrix .pip.ph { background: linear-gradient(90deg, var(--ink) 50%, transparent 50%); }
.arch-matrix .pip.pn { background: transparent; opacity: 0.55; }
```

### デザイン上のコツ
- ○△×のような記号だけにせず，必ず短い語（「低い」「ほぼ不要」）を添える．色や塗りだけで意味を伝えない．
- 推奨列は縦の光 1 本だけにする．推奨以外に色を付けない．
- 観点は 4〜5 行まで．増えるなら「観点」を絞るか，2 枚に分ける．

---

## 15. Flow Pipeline / 工程フロー（左から右へ流れる光）

### 用途
処理の流れ・承認経路・データの通り道を，ノードとレールで見せる型です．レールに光の粒が 1 回走り，その後は手動で各工程を順に点灯します．最後の工程だけ分岐（成功／失敗）を持てます．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（ステップ 1〜4）
- 光の文法: 走査光（レール上を 1 回走る）＋点光

### HTML 構造
```html
<section class="slide arch-flow"
  data-chapter="14"
  data-chapter-label="工程"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true">

  <div class="light-dawn" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">14 / PIPELINE</span>
    <h2>依頼が届いてから，反映されるまで</h2>
  </header>

  <div class="fl-track">
    <div class="fl-rail" aria-hidden="true"><span class="fl-pulse"></span></div>

    <div class="fl-node spot-item" data-spot-step="1" data-spot-radius="340">
      <span class="fl-dot">1</span>
      <h3>受付</h3>
      <p>入力の形式をそろえ，重複を検知する</p>
    </div>
    <div class="fl-node spot-item" data-spot-step="2" data-spot-radius="340">
      <span class="fl-dot">2</span>
      <h3>検証</h3>
      <p>規程に反しないかを自動で判定する</p>
    </div>
    <div class="fl-node spot-item" data-spot-step="3" data-spot-radius="340">
      <span class="fl-dot">3</span>
      <h3>承認</h3>
      <p>必要な人にだけ通知し，期限を管理する</p>
    </div>
    <div class="fl-node spot-item" data-spot-step="4" data-spot-radius="340">
      <span class="fl-dot">4</span>
      <h3>反映</h3>
      <p>結果を各システムへ同期する</p>
      <div class="fl-branch">
        <span class="fl-chip ok">成功 → 完了通知</span>
        <span class="fl-chip ng">失敗 → 再試行キュー</span>
      </div>
    </div>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-flow .fl-track {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 380px;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 40px;
}
.arch-flow .fl-rail {
  position: absolute;
  left: 28px;
  right: 120px;
  top: 27px;
  height: 2px;
  background: var(--hair);
  overflow: hidden;
}
.arch-flow .fl-pulse {
  position: absolute;
  left: 0;
  top: -1px;
  width: 260px;
  height: 4px;
  background: linear-gradient(90deg, transparent, var(--glow-cool), var(--ink));
  opacity: 0;
}
.arch-flow.is-active .fl-pulse {
  animation: fl-pulse-kf 3.4s var(--ease-expo) 0.6s 1 both;
}
@keyframes fl-pulse-kf {
  0% { transform: translateX(-260px); opacity: 0; }
  12% { opacity: 1; }
  100% { transform: translateX(1500px); opacity: 0; }
}
.arch-flow .fl-node {
  position: relative;
  padding-top: 92px;
}
.arch-flow .fl-dot {
  position: absolute;
  left: 0;
  top: 0;
  z-index: 1;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: var(--slide-bg);
  box-shadow: 0 0 0 1px #ffffff33;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 600;
  color: var(--mute);
  transition: box-shadow 0.6s var(--ease-expo), background 0.6s var(--ease-expo), color 0.6s var(--ease-expo);
}
.arch-flow .fl-node.is-lit .fl-dot,
.arch-flow .fl-node.is-past .fl-dot {
  background: #ffffff14;
  box-shadow: 0 0 0 1.5px var(--ink), 0 0 32px #cfdcff77;
  color: var(--ink);
}
.arch-flow .fl-node h3 {
  font-size: 40px;
  margin: 0 0 14px;
  color: var(--ink);
}
.arch-flow .fl-node p {
  font-size: 23px;
  line-height: 1.6;
  margin: 0;
  color: var(--mute);
}
.arch-flow .fl-branch {
  margin-top: 28px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.arch-flow .fl-chip {
  align-self: flex-start;
  padding: 10px 20px;
  border-radius: 999px;
  font-size: 21px;
  color: var(--ink);
  box-shadow: 0 0 0 1px #ffffff26;
}
.arch-flow .fl-chip.ng {
  color: var(--mute);
}
```

### デザイン上のコツ
- 工程は 4 つまで．5 つ以上は「前半／後半」の 2 枚に分ける．
- 分岐は最後の工程にだけ置く．途中で枝分かれさせると，視線が戻れなくなる．
- 光の粒は 1 回だけ走らせる（`infinite` にしない）．

---

## 16. Chart Light / グラフ（棒が立ち上がり，1 本だけ金に光る）

### 用途
推移・比較の数値を棒グラフで見せ，**注目する 1 本だけを金色で光らせる**型です．棒は左から順に立ち上がります．折れ線や面にしたい場合も，構図（グラフ＋吹き出し＋読み方の注記）はそのまま使えます．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（1: グラフ全体 / 2: 注目点の吹き出し / 3: 読み方）
- 光の文法: 点光＋縁光（吹き出し）

### HTML 構造
```html
<section class="slide arch-chart"
  data-chapter="15"
  data-chapter-label="推移"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true">

  <div class="light-noon" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">15 / TREND</span>
    <h2>月ごとの処理件数は，10 月に最大になった</h2>
  </header>

  <div class="ch-plot spot-item" data-spot-step="1" data-spot-radius="760">
    <div class="ch-grid" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
    <div class="ch-bars" role="img" aria-label="4月から10月までの月次処理件数。10月が最大で920件">
      <div class="ch-bar" style="--v:0.38; --i:0"><em>380</em><span class="ch-col"></span><b>4月</b></div>
      <div class="ch-bar" style="--v:0.44; --i:1"><em>440</em><span class="ch-col"></span><b>5月</b></div>
      <div class="ch-bar" style="--v:0.52; --i:2"><em>520</em><span class="ch-col"></span><b>6月</b></div>
      <div class="ch-bar" style="--v:0.61; --i:3"><em>610</em><span class="ch-col"></span><b>7月</b></div>
      <div class="ch-bar" style="--v:0.70; --i:4"><em>700</em><span class="ch-col"></span><b>8月</b></div>
      <div class="ch-bar" style="--v:0.80; --i:5"><em>800</em><span class="ch-col"></span><b>9月</b></div>
      <div class="ch-bar hl" style="--v:0.92; --i:6"><em>920</em><span class="ch-col"></span><b>10月</b></div>
    </div>
  </div>

  <div class="ch-call spot-item" data-spot-step="2" data-spot-radius="380">
    <span class="ch-call-k">10月</span>
    <p>前月比 +15%．初めて 900 件を超えた</p>
  </div>

  <p class="ch-note spot-item" data-spot-step="3" data-spot-radius="380">
    縦軸は 0 件から．棒の高さは件数に比例し，途中を省略していない．
  </p>
</section>
```

### 専用 CSS スニペット
```css
.arch-chart .ch-plot {
  position: absolute;
  left: 120px;
  top: 300px;
  width: 1180px;
  height: 600px;
}
.arch-chart .ch-grid {
  position: absolute;
  inset: 0 0 56px 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.arch-chart .ch-grid i {
  display: block;
  height: 1px;
  background: var(--hair);
}
.arch-chart .ch-bars {
  position: absolute;
  inset: 0;
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 36px;
  padding: 0 24px;
}
.arch-chart .ch-bar {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  align-items: center;
  height: 100%;
}
.arch-chart .ch-bar em {
  font-style: normal;
  font-size: 26px;
  color: var(--mute);
  margin-bottom: 10px;
  font-variant-numeric: tabular-nums;
}
.arch-chart .ch-col {
  display: block;
  width: 100%;
  height: calc((100% - 96px) * var(--v));
  border-radius: 6px 6px 0 0;
  background: linear-gradient(180deg, #ffffff66 0%, #ffffff10 100%);
  transform: scaleY(0);
  transform-origin: center bottom;
  transition: transform 1s var(--ease-expo) calc(0.3s + var(--i) * 0.08s);
}
.arch-chart.is-active .ch-col {
  transform: scaleY(1);
}
.arch-chart .ch-bar b {
  display: block;
  height: 46px;
  padding-top: 14px;
  font-size: 22px;
  font-weight: 500;
  color: var(--mute);
}
.arch-chart .ch-bar.hl .ch-col {
  background: linear-gradient(180deg, var(--glow-gold) 0%, #ffd23f22 100%);
  box-shadow: 0 0 48px #ffd23f44;
}
.arch-chart .ch-bar.hl em,
.arch-chart .ch-bar.hl b {
  color: var(--glow-gold-soft);
}
.arch-chart .ch-call {
  position: absolute;
  left: 1380px;
  top: 330px;
  width: 420px;
  padding: 28px 32px;
  border-radius: 18px;
  background: #ffffff08;
  box-shadow: 0 0 0 1px #ffffff12;
}
.arch-chart .ch-call::before {
  content: "";
  position: absolute;
  left: -80px;
  top: 52px;
  width: 80px;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--glow-gold));
}
.arch-chart .ch-call.is-lit {
  box-shadow: var(--edge-light);
}
.arch-chart .ch-call-k {
  display: block;
  font-size: 18px;
  letter-spacing: 0.18em;
  color: var(--glow-gold-soft);
  margin-bottom: 8px;
}
.arch-chart .ch-call p {
  margin: 0;
  font-size: 26px;
  line-height: 1.55;
  color: var(--ink);
}
.arch-chart .ch-note {
  position: absolute;
  left: 1380px;
  top: 600px;
  width: 420px;
  margin: 0;
  font-size: 22px;
  line-height: 1.7;
  color: var(--mute);
}
```

### デザイン上のコツ
- 金色は注目 1 本だけ．他の棒を色分けしない．
- 縦軸を途中から始めない（切り詰めた軸で差を大きく見せない）．必要なら「縦軸は 500 件から」と注記する．
- 棒は 5〜8 本まで．それ以上は折れ線に変え，同じ構図で使う．
- 値は棒の上に直接書き，凡例を別に探させない．

---

## 17. Gallery / ギャラリー（大小の画像を 1 枚ずつ照らす）

### 用途
画面キャプチャ・写真・成果物を，大きさの違う 3 枠で並べて **1 枚ずつ**照らす型です．左の大きい枠から始め，右の小さい 2 枠へ進みます．枠は縦横比を揃えず，非対称にして単調さを避けます．

### 推奨スポットライト設定
- `data-spot-mode="manual"`（ステップ 1〜3）
- 光の文法: 縁光（点灯した枠の上辺が光る）

### HTML 構造
```html
<section class="slide arch-gallery"
  data-chapter="16"
  data-chapter-label="画面"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-overview="true">

  <div class="light-dawn" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">16 / SCREENS</span>
    <h2>操作画面の 3 つの場面</h2>
  </header>

  <figure class="gl-fig gl-a spot-item" data-spot-step="1" data-spot-radius="640">
    <div class="gl-shot"><span>画像 1</span></div>
    <figcaption>一覧：未処理の依頼がひと目で分かる</figcaption>
  </figure>
  <figure class="gl-fig gl-b spot-item" data-spot-step="2" data-spot-radius="420">
    <div class="gl-shot"><span>画像 2</span></div>
    <figcaption>詳細：変更箇所だけを強調</figcaption>
  </figure>
  <figure class="gl-fig gl-c spot-item" data-spot-step="3" data-spot-radius="420">
    <div class="gl-shot"><span>画像 3</span></div>
    <figcaption>通知：承認の結果が即座に届く</figcaption>
  </figure>
</section>
```
本番では `<span>` を `<img src="data:image/png;base64,..." alt="（画面の説明）">` に置き換える（単一 HTML に埋め込む）．

### 専用 CSS スニペット
```css
.arch-gallery .gl-fig {
  position: absolute;
  margin: 0;
  display: flex;
  flex-direction: column;
}
.arch-gallery .gl-a { left: 120px; top: 270px; width: 1020px; height: 680px; }
.arch-gallery .gl-b { left: 1190px; top: 270px; width: 610px; height: 320px; }
.arch-gallery .gl-c { left: 1190px; top: 630px; width: 610px; height: 320px; }
.arch-gallery .gl-shot {
  position: relative;
  flex: 1;
  min-height: 0;
  overflow: hidden;
  border-radius: 16px;
  background:
    linear-gradient(135deg, #ffffff0c, #ffffff02),
    repeating-linear-gradient(0deg, transparent 0 31px, #ffffff08 31px 32px);
  box-shadow: 0 0 0 1px #ffffff14;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  letter-spacing: 0.2em;
  color: var(--mute);
  transition: box-shadow 0.65s var(--ease-expo);
}
.arch-gallery .gl-shot img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.arch-gallery .gl-fig.is-lit .gl-shot {
  box-shadow: var(--edge-light);
}
.arch-gallery .gl-fig figcaption {
  padding-top: 18px;
  font-size: 24px;
  line-height: 1.5;
  color: var(--mute);
}
.arch-gallery .gl-fig.is-lit figcaption {
  color: var(--ink);
}
```

### デザイン上のコツ
- 3 枠の面積差をはっきり付ける（主役の枠は残り 2 枠の合計より大きく）．
- キャプションは 1 文．画像の内容の説明ではなく，「何が分かるか」を書く．
- 画像は必ず `alt` を付け，装飾でなければ説明を入れる．

---

## 18. Code / Terminal（行のかたまりを照らす）

### 用途
コード・設定・ログを端末風の窓に表示し，**行のかたまりごと**に光を当てて右の注釈と対応させる型です．技術発表・手順書・障害報告に向きます．暗くした行も読めるよう，消灯の明るさを上げています．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（コード側と注釈側に同じ番号を付ける）
- 光の文法: 縁光（窓）＋点光

### HTML 構造
```html
<section class="slide arch-code"
  data-chapter="17"
  data-chapter-label="実行"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true">

  <div class="light-pool" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">17 / RUN</span>
    <h2>検証スクリプトの実行結果</h2>
  </header>

  <div class="cd-win">
    <div class="cd-bar" aria-hidden="true"><i></i><i></i><i></i><span>deck.html</span></div>
    <div class="cd-body">
      <div class="cd-grp spot-item" data-spot-step="1" data-spot-radius="520">
        <p class="cd-ln"><b>1</b><code><span class="k">$</span> python3 scripts/validate-deck.py deck.html</code></p>
      </div>
      <div class="cd-grp spot-item" data-spot-step="2" data-spot-radius="520">
        <p class="cd-ln"><b>2</b><code><span class="ok">[PASS]</span> 1. 1920x1080固定ステージ構造</code></p>
        <p class="cd-ln"><b>3</b><code><span class="ok">[PASS]</span> 4. スポットライト契約</code></p>
        <p class="cd-ln"><b>4</b><code><span class="ok">[PASS]</span> 11. .is-active の付与整合</code></p>
      </div>
      <div class="cd-grp spot-item" data-spot-step="3" data-spot-radius="520">
        <p class="cd-ln"><b>5</b><code><span class="wn">[WARN]</span> 8. 単一HTML完結: videos/demo.mp4</code></p>
        <p class="cd-ln"><b>6</b><code><span class="c">Result: PASS (PASS: 10, WARN: 1, FAIL: 0)</span></code></p>
      </div>
    </div>
  </div>

  <aside class="cd-notes">
    <p class="cd-note spot-item" data-spot-step="1" data-spot-radius="300"><span>01</span>検証は 1 コマンドで走る</p>
    <p class="cd-note spot-item" data-spot-step="2" data-spot-radius="300"><span>02</span>構造と契約が合格</p>
    <p class="cd-note spot-item" data-spot-step="3" data-spot-radius="300"><span>03</span>警告は動画の外部参照だけ</p>
  </aside>
</section>
```

### 専用 CSS スニペット
```css
.arch-code { --dim-opacity: 0.34; }

.arch-code .cd-win {
  position: absolute;
  left: 120px;
  top: 260px;
  width: 1180px;
  height: 680px;
  border-radius: 20px;
  background: linear-gradient(180deg, #ffffff08 0%, #ffffff02 100%);
  box-shadow: var(--edge-light);
  overflow: hidden;
}
.arch-code .cd-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 56px;
  padding: 0 24px;
  border-bottom: 1px solid var(--hair);
}
.arch-code .cd-bar i {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #ffffff26;
}
.arch-code .cd-bar span {
  margin-left: 16px;
  font-family: var(--font-mono);
  font-size: 18px;
  color: var(--mute);
}
.arch-code .cd-body {
  padding: 28px 0;
}
.arch-code .cd-grp {
  padding: 8px 0;
}
.arch-code .cd-ln {
  display: flex;
  align-items: baseline;
  gap: 28px;
  margin: 0;
  padding: 4px 32px;
  font-family: var(--font-mono);
  font-size: 28px;
  line-height: 1.7;
  color: var(--ink);
}
.arch-code .cd-ln b {
  width: 28px;
  text-align: right;
  font-weight: 400;
  color: #ffffff40;
}
.arch-code .cd-ln code {
  font-family: inherit;
  white-space: pre;
}
.arch-code .cd-grp.is-lit .cd-ln {
  background: #ffffff0a;
}
.arch-code .k { color: var(--glow-cool); }
.arch-code .ok { color: #8be0b0; }
.arch-code .wn { color: var(--glow-gold); }
.arch-code .c { color: var(--mute); }
.arch-code .cd-notes {
  position: absolute;
  left: 1360px;
  top: 300px;
  width: 440px;
  display: flex;
  flex-direction: column;
  gap: 56px;
}
.arch-code .cd-note {
  margin: 0;
  font-size: 30px;
  line-height: 1.5;
  color: var(--ink);
}
.arch-code .cd-note span {
  display: block;
  font-size: 18px;
  letter-spacing: 0.18em;
  color: var(--mute);
  margin-bottom: 8px;
}
```

### デザイン上のコツ
- 1 かたまりは 1〜4 行．画面に出す行は 12 行以内にする（それ以上は抜粋する）．
- 文字は 28px 以上．端末風でも小さくしない．色は構文の種類で 3 色までにする．
- 緑（PASS）・金（WARN）は意味のある行にだけ使う．装飾に使わない．

---

## 19. Orbit / 関係図（中心と周辺を結ぶ軌道）

### 用途
中心の対象と，それを取り巻く 4〜5 個の要素の関係を見せる型です．周辺の要素を 1 つずつ点灯し，中心へ向かう線が光ります．連携先・利害関係者・構成要素の紹介に使います．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（周辺 4〜5 個＝ステップ 1〜5）
- 光の文法: 軌道光（`.ob-ring`）＋点光

### HTML 構造
```html
<section class="slide arch-orbit"
  data-chapter="18"
  data-chapter-label="関係"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true">

  <div class="light-calm" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">18 / ECOSYSTEM</span>
    <h2>1 つの基盤が，5 つの部門をつなぐ</h2>
  </header>

  <p class="ob-intro r" style="--d:0.3s">
    部門ごとにあった台帳を，1 つの基盤へ集める．連携先は光る順に説明する．
  </p>

  <div class="ob-stage">
    <div class="ob-ring" aria-hidden="true"></div>
    <div class="ob-core">共通<br>基盤</div>

    <div class="ob-sat spot-item" data-spot-step="1" data-spot-radius="300" style="--a:-90deg"><span class="ob-node">営業</span></div>
    <div class="ob-sat spot-item" data-spot-step="2" data-spot-radius="300" style="--a:-18deg"><span class="ob-node">経理</span></div>
    <div class="ob-sat spot-item" data-spot-step="3" data-spot-radius="300" style="--a:54deg"><span class="ob-node">法務</span></div>
    <div class="ob-sat spot-item" data-spot-step="4" data-spot-radius="300" style="--a:126deg"><span class="ob-node">人事</span></div>
    <div class="ob-sat spot-item" data-spot-step="5" data-spot-radius="300" style="--a:198deg"><span class="ob-node">情報システム</span></div>
  </div>
</section>
```

### 専用 CSS スニペット
```css
.arch-orbit .ob-intro {
  position: absolute;
  left: 120px;
  top: 420px;
  width: 560px;
  margin: 0;
  font-size: 30px;
  line-height: 1.75;
  color: var(--mute);
}
/* 中心は (1240, 590)．軌道の半径は 330px */
.arch-orbit .ob-stage {
  position: absolute;
  left: 860px;
  top: 210px;
  width: 760px;
  height: 760px;
}
.arch-orbit .ob-ring {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 660px;
  height: 660px;
  margin: -330px 0 0 -330px;
  border-radius: 50%;
  box-shadow: 0 0 0 1px var(--hair);
}
.arch-orbit .ob-core {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 200px;
  height: 200px;
  margin: -100px 0 0 -100px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 30px;
  font-weight: 700;
  line-height: 1.35;
  border-radius: 50%;
  background: radial-gradient(circle, #cfdcff33 0%, #cfdcff08 72%);
  box-shadow: var(--edge-light);
}
.arch-orbit .ob-sat {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 0;
  height: 0;
  transform: rotate(var(--a)) translateX(330px) rotate(calc(-1 * var(--a)));
}
/* 衛星から中心へ向かう線（衛星側の座標系では，中心は角度 a+180° の方向） */
.arch-orbit .ob-sat::before {
  content: "";
  position: absolute;
  left: 0;
  top: 0;
  width: 230px;
  height: 1px;
  background: linear-gradient(90deg, #ffffff30, transparent);
  transform-origin: 0 50%;
  transform: rotate(calc(var(--a) + 180deg));
  transition: background 0.65s var(--ease-expo);
}
.arch-orbit .ob-sat.is-lit::before,
.arch-orbit .ob-sat.is-past::before {
  background: linear-gradient(90deg, var(--ink), transparent);
}
.arch-orbit .ob-node {
  position: absolute;
  left: 0;
  top: 0;
  transform: translate(-50%, -50%);
  white-space: nowrap;
  padding: 20px 34px;
  border-radius: 999px;
  font-size: 30px;
  font-weight: 600;
  color: var(--ink);
  background: var(--slide-bg);
  box-shadow: 0 0 0 1px #ffffff26;
  transition: box-shadow 0.65s var(--ease-expo);
}
.arch-orbit .ob-sat.is-lit .ob-node {
  box-shadow: var(--edge-light);
}
```

### デザイン上のコツ
- 周辺は 4〜5 個．6 個以上は円周に収まらず，文字が重なる．
- 関係の強弱を線の太さで表さない（線は光の通り道）．強弱を言いたいなら別の型（14）を使う．
- 中心の文字は 6 字以内．周辺の文字は 8 字以内にする．

---

## 20. Metric Wall / 指標の壁（数字を段ごとに照らす）

### 用途
12 個の指標を 3 段 × 4 列に並べ，**段ごとに**照らして読ませる型です．7（KPI）が「3 つの主役」なのに対し，こちらは「全体の健康診断」のように多数を並べます．1 つだけ金色にして，いちばん伝えたい値を決めます．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（段 1〜3）
- 光の文法: 点光＋縁光

### HTML 構造
```html
<section class="slide arch-wall"
  data-chapter="19"
  data-chapter-label="指標"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true">

  <div class="light-noon" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">19 / SCORECARD</span>
    <h2>12 の指標で見る，運用 6 か月の状態</h2>
  </header>

  <div class="wl-grid">
    <div class="wl-row spot-item" data-spot-step="1" data-spot-radius="780">
      <div class="wl-cell"><b>98<small>%</small></b><span>稼働率</span></div>
      <div class="wl-cell"><b>1.2<small>秒</small></b><span>平均応答</span></div>
      <div class="wl-cell"><b>0<small>件</small></b><span>重大障害</span></div>
      <div class="wl-cell"><b>340<small>h</small></b><span>月間の削減</span></div>
    </div>
    <div class="wl-row spot-item" data-spot-step="2" data-spot-radius="780">
      <div class="wl-cell"><b>48<small>/60</small></b><span>自動化した業務</span></div>
      <div class="wl-cell hot"><b>94<small>%</small></b><span>入力ミスの減少</span></div>
      <div class="wl-cell"><b>12<small>件</small></b><span>人手承認が残る業務</span></div>
      <div class="wl-cell"><b>5<small>拠点</small></b><span>導入済み</span></div>
    </div>
    <div class="wl-row spot-item" data-spot-step="3" data-spot-radius="780">
      <div class="wl-cell"><b>4.6<small>/5</small></b><span>利用者の評価</span></div>
      <div class="wl-cell"><b>72<small>%</small></b><span>週次の利用率</span></div>
      <div class="wl-cell"><b>3<small>日</small></b><span>新人の習熟期間</span></div>
      <div class="wl-cell"><b>0<small>件</small></b><span>未対応の問い合わせ</span></div>
    </div>
  </div>
</section>
```
数値はサンプル．実データに置き換え，出典と集計期間をノートか脚注に書く．

### 専用 CSS スニペット
```css
.arch-wall .wl-grid {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 280px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.arch-wall .wl-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  height: 204px;
  border-radius: 18px;
  transition:
    opacity 0.65s var(--ease-expo),
    filter 0.65s var(--ease-expo),
    background 0.65s var(--ease-expo),
    box-shadow 0.65s var(--ease-expo);
}
.arch-wall .wl-row.is-lit {
  background: #ffffff08;
  box-shadow: 0 0 0 1px #ffffff14;
}
.arch-wall .wl-cell {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 0 40px;
  border-left: 1px solid var(--hair);
}
.arch-wall .wl-cell:first-child {
  border-left: 0;
}
.arch-wall .wl-cell b {
  font-size: 92px;
  line-height: 1;
  font-weight: 700;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}
.arch-wall .wl-cell small {
  margin-left: 8px;
  font-size: 30px;
  font-weight: 500;
  color: var(--mute);
}
.arch-wall .wl-cell span {
  margin-top: 14px;
  font-size: 24px;
  color: var(--mute);
}
.arch-wall .wl-cell.hot b {
  color: var(--glow-gold);
}
```

### デザイン上のコツ
- 12 個は上限．それ以上は「重要 12 個＋別紙」に絞る．
- 金色は 1 個だけ．「悪い値」にも「良い値」にも使わず，**今日の主張に必要な値**に使う．
- 単位は小さく，数字は大きく．単位を欠かさない．

---

## 21. Q&A / FAQ（質問を選ぶと右に答えが出る）

### 用途
想定質問と回答を，**質問を 1 つ照らすと右に答えが現れる**形で見せる型です．質疑のバックアップ・導入前の不安の解消・仕様の FAQ に使います．

### 推奨スポットライト設定
- `data-spot-mode="manual"`（質問 4 つ＝ステップ 1〜4）．答えは質問の子要素なので，質問が点灯したときだけ見える．
- 光の文法: 点光＋縁光

### HTML 構造
```html
<section class="slide arch-faq"
  data-chapter="20"
  data-chapter-label="質疑"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-overview="true">

  <div class="light-dawn" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">20 / Q&amp;A</span>
    <h2>よくある 4 つの質問</h2>
  </header>

  <div class="fq-panel" aria-hidden="true"></div>

  <ol class="fq-list">
    <li class="fq-q spot-item" data-spot-step="1" data-spot-radius="460" style="--y:0px">
      <span class="fq-n">Q1</span><span class="fq-t">既存の資料は使えますか</span>
      <div class="fq-a"><p>使えます．形式をそろえる変換だけで取り込めます．</p><em>目安: 1 資料あたり 10 分</em></div>
    </li>
    <li class="fq-q spot-item" data-spot-step="2" data-spot-radius="460" style="--y:140px">
      <span class="fq-n">Q2</span><span class="fq-t">オフラインでも動きますか</span>
      <div class="fq-a"><p>動きます．書体も画像も 1 つのファイルに埋め込んでいます．</p><em>動画だけは同じ場所に置く</em></div>
    </li>
    <li class="fq-q spot-item" data-spot-step="3" data-spot-radius="460" style="--y:280px">
      <span class="fq-n">Q3</span><span class="fq-t">発表中に直せますか</span>
      <div class="fq-a"><p>E キーで編集でき，Ctrl+S でクリーンな HTML を保存できます．</p><em>編集内容はブラウザに自動保存</em></div>
    </li>
    <li class="fq-q spot-item" data-spot-step="4" data-spot-radius="460" style="--y:420px">
      <span class="fq-n">Q4</span><span class="fq-t">PDF にできますか</span>
      <div class="fq-a"><p>印刷（Ctrl+P）で全スライドが 1 枚ずつ出力されます．</p><em>背景のグラフィックを ON にする</em></div>
    </li>
  </ol>
</section>
```

### 専用 CSS スニペット
```css
.arch-faq .fq-panel {
  position: absolute;
  left: 880px;
  top: 270px;
  width: 1px;
  height: 560px;
  background: linear-gradient(180deg, transparent, var(--hair) 15%, var(--hair) 85%, transparent);
}
.arch-faq .fq-list {
  position: absolute;
  left: 120px;
  top: 270px;
  width: 720px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.arch-faq .fq-q {
  position: relative;
  display: flex;
  align-items: center;
  gap: 28px;
  height: 140px;
}
.arch-faq .fq-n {
  font-family: var(--font-mono);
  font-size: 22px;
  letter-spacing: 0.1em;
  color: var(--mute);
}
.arch-faq .fq-t {
  font-size: 38px;
  font-weight: 600;
  color: var(--ink);
}
/* 答えは質問の子要素．質問が消灯している間は不透明度 0，点灯で現れる．
   位置は --y（質問の上端からの距離）を打ち消して，常に同じ場所に出す */
.arch-faq .fq-a {
  position: absolute;
  left: 840px;
  top: calc(-1 * var(--y));
  width: 800px;
  opacity: 0;
  transform: translateY(16px);
  transition: opacity 0.6s var(--ease-expo) 0.15s, transform 0.6s var(--ease-expo) 0.15s;
}
.arch-faq .fq-q.is-lit .fq-a,
.arch-faq.is-overview .fq-q:first-child .fq-a {
  opacity: 1;
  transform: none;
}
.arch-faq .fq-a p {
  margin: 0 0 24px;
  font-size: 44px;
  line-height: 1.55;
  font-weight: 500;
  color: var(--ink);
}
.arch-faq .fq-a em {
  font-style: normal;
  font-size: 24px;
  letter-spacing: 0.06em;
  color: var(--glow-gold-soft);
}
```

### デザイン上のコツ
- 質問は 4 つまで．答えは 2 文以内（上の `<p>` は 1〜2 文）．
- 全体表示（`O` キー）では答えが重なるので，1 つ目の答えだけを出す（CSS で対応済み）．
- 「想定質問」を作るときは，実際に聞かれた質問の型を使う（`rinkou-real-questions-patterns` の系統など）．

---

## 22. Team / 体制紹介（斜めに並ぶ 4 人）

### 用途
担当者・役割分担を，**斜めにずらした配置**で 1 人ずつ照らす型です．横一列のカードにしないので，デッキの中で目立ちます．人物写真は使わず，イニシャルの円で表します．

### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-keep="true"`（ステップ 1〜4）
- 光の文法: 縁光（点灯した人の円が光る）

### HTML 構造
```html
<section class="slide arch-team"
  data-chapter="21"
  data-chapter-label="体制"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true">

  <div class="light-dawn" aria-hidden="true"></div>

  <header class="slide-head r">
    <span class="kicker">21 / TEAM</span>
    <h2>4 人の役割分担</h2>
  </header>

  <article class="tm-card spot-item" data-spot-step="1" data-spot-radius="360" style="--n:0">
    <span class="tm-av" aria-hidden="true">YH</span>
    <h3>山田 花子</h3>
    <p class="tm-role">全体設計</p>
    <p class="tm-duty">方針の決定と，各部門との調整</p>
  </article>
  <article class="tm-card spot-item" data-spot-step="2" data-spot-radius="360" style="--n:1">
    <span class="tm-av" aria-hidden="true">SK</span>
    <h3>佐藤 健</h3>
    <p class="tm-role">基盤開発</p>
    <p class="tm-duty">データ基盤とパイプラインの実装</p>
  </article>
  <article class="tm-card spot-item" data-spot-step="3" data-spot-radius="360" style="--n:2">
    <span class="tm-av" aria-hidden="true">TM</span>
    <h3>田中 美咲</h3>
    <p class="tm-role">検証・品質</p>
    <p class="tm-duty">自動検証の整備と，結果の確認</p>
  </article>
  <article class="tm-card spot-item" data-spot-step="4" data-spot-radius="360" style="--n:3">
    <span class="tm-av" aria-hidden="true">IR</span>
    <h3>伊藤 涼</h3>
    <p class="tm-role">運用支援</p>
    <p class="tm-duty">導入後の問い合わせ対応と定着</p>
  </article>
</section>
```
サンプルの氏名はすべて架空．実在の人物を載せるときは本人の了承を得る．

### 専用 CSS スニペット
```css
.arch-team .tm-card {
  position: absolute;
  left: calc(120px + var(--n) * 436px);
  top: calc(330px + var(--n) * 84px);
  width: 380px;
}
.arch-team .tm-av {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 160px;
  height: 160px;
  margin-bottom: 28px;
  border-radius: 50%;
  font-size: 48px;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--mute);
  background: radial-gradient(circle at 35% 30%, #ffffff1c, #ffffff04 70%);
  box-shadow: 0 0 0 1px #ffffff1f;
  transition: box-shadow 0.65s var(--ease-expo), color 0.65s var(--ease-expo);
}
.arch-team .tm-card.is-lit .tm-av {
  color: var(--ink);
  box-shadow: var(--edge-light);
}
.arch-team .tm-card.is-past .tm-av {
  color: var(--ink);
  box-shadow: 0 0 0 1.5px var(--ink);
}
.arch-team .tm-card h3 {
  font-size: 38px;
  margin: 0 0 8px;
  color: var(--ink);
}
.arch-team .tm-role {
  margin: 0 0 14px;
  font-size: 22px;
  letter-spacing: 0.12em;
  color: var(--glow-gold-soft);
}
.arch-team .tm-duty {
  margin: 0;
  font-size: 24px;
  line-height: 1.6;
  color: var(--mute);
}
```

### デザイン上のコツ
- 4 人が上限．5 人以上は「チーム」単位に集約する．
- 人物写真を使わないのは，写真の有無でデッキの統一感が崩れるのを避けるため．写真を使うなら 4 人全員に揃える．
- 役割は 1 語（「全体設計」）にし，担当の説明は 1 文までにする．

---

## クイック選択ガイド（11〜22）

| 伝えたいこと | 使う型 | 進行 |
| :--- | :--- | :--- |
| 今日の主張を 1 文で刻む | 11 宣言 | 手動 |
| 第三者の言葉で裏付ける | 12 引用 | 手動 |
| 章を切り替える | 13 章扉 | 時間差 |
| 3 案を観点で比べて選ぶ | 14 比較表 | 手動 |
| 処理・承認の流れを見せる | 15 工程フロー | 手動 |
| 推移を見せ，1 点を強調する | 16 グラフ | 手動 |
| 画面・成果物を見せる | 17 ギャラリー | 手動 |
| コード・ログ・手順を見せる | 18 コード | 手動 |
| 中心と周辺の関係を見せる | 19 関係図 | 手動 |
| 多数の指標をまとめて見せる | 20 指標の壁 | 手動 |
| 想定質問に備える | 21 Q&A | 手動 |
| 担当・役割を見せる | 22 体制 | 手動 |

**連続を避ける**: 同じ型を続けず，「言葉・構造・物」の 3 系統を交互に挟みます（`spotlight-presets.md` §4 のリズム規則）．
