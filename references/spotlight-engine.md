# Fluorite Slides スポットライト制御エンジン仕様書 (`spotlight-controller.js`)

## 1. 概要とアーキテクチャ

`spotlight-controller.js` は、**1920×1080 固定ステージ**上の黒背景スライドにおいて、同一スライド内の複数要素（`.spot-item`）をステップ順にスポットライト照射するゼロ依存バニラJS（ES6+）エンジンである。

主な責務は以下の5つに分離されている。

1. **ステージスケーリング管理**: `#deckViewport` のサイズ変化に応じて `#deckStage`（1920×1080）を中央配置・等倍スケーリングし、`currentScale` を常に保持する。
2. **スポットライト状態機械**: 各スライドの `data-spot-*` 属性と `.spot-item` の `data-spot-step` を解析し、`step === 0`（全消灯）・個別照射・通過済み保持（`.is-past`）・全体明転（`.is-overview`）を管理する。
3. **動的ビーム座標計算**: スケーリング後のDOM矩形を 1920×1080 基準座標へ逆変換し、単一または複数要素の和集合バウンディングボックスを包む `.spot-beam` の CSS カスタムプロパティ（円中心・半径 `--bx`, `--by`, `--br`, `--bo` および和集合矩形 `--bl`, `--bt`, `--bw`, `--bh`）を算出する。これにより円形点光だけでなく、矩形フレーム追従（`frame`）・水平/垂直バンド（`band`/`column`）・照準レティクル（`reticle`）・円錐スポット（`spotlight-cone`）を同一エンジンで切り替える。
4. **ナビゲーション & ライフサイクル**: キーボード・マウスホイール（700msデバウンス）・タッチスワイプ・URLハッシュ（`#1`〜`#N`）・進行方向連動スライド遷移（`data-nav-dir` / `.is-prev` / `data-transition`）・宣言的数値カウントアップ（`data-count-to`）・印刷時状態復元（`beforeprint` / `afterprint`）・スライド内 `<video>` の再生同期を制御する。
5. **ライブ編集 & クリーンHTML保存**: 400ms JSホバーホットゾーン制御、`contenteditable` によるインライン編集と `localStorage` 自動保存、およびランタイム状態を完全除去したクリーンHTML保存（`Ctrl+S` / `Cmd+S`）を提供する。

---

## 2. HTML 要素・属性の共通インターフェース契約

### 必須・標準 DOM ID / クラス

| セレクタ / ID | 必須 | 役割 |
|---|---|---|
| `#deckViewport` (`.deck-viewport`) | 必須 | 全画面ビューポート兼ホイール・スワイプ・フルスクリーン対象 |
| `#deckStage` (`.deck-stage`) | 必須 | 1920×1080 固定ステージ（`transform-origin: 0 0` で自動スケール） |
| `section.slide` | 必須 | 各スライド本体。ランタイムで `.active` / `.is-active`（別名。`.active` と同期）/ `.visible` / `.is-overview` を付与。アニメーションの発火条件は `.visible`（アーキタイプのCSSは `.is-active` でもよい） |
| `.spot-beam` | 任意 | スポットライト光層。スライド内に無ければJSが自動生成して先頭に挿入 |
| `.spot-item` | 任意 | 照射対象要素。ランタイムで `.is-lit` / `.is-dim` / `.is-past` を付与 |
| `#slideCounter` | 任意 | スライド番号表示（例: `3 / 12`）。時間差演出型のデッキには無くてよい |
| `#stepCounter` | 任意 | スポットステップ表示（例: `STEP 2 / 4`、`ALL (3/3)`） |
| `#progressFill` | 任意 | 進捗バー（`width: 0%`〜`100%`） |
| `#prevBtn` / `#nextBtn` | 任意 | 前後ステップ/スライド移動ボタン（先頭・末尾で自動 `disabled`） |
| `#editHotzone` / `#editToggle` | 任意 | 編集モード切替UI（400ms JSホバー遅延制御） |

### スライド側 `data-*` 属性（`section.slide`）

| 属性 | 指定値 | デフォルト | 動作 |
|---|---|---|---|
| `data-spot-mode` | `"manual"` / `"auto"` / `"hybrid"` | `.spot-item[data-spot-step]` があれば `"manual"` | `manual`: 手動操作のみ。`auto`: `data-spot-interval`（既定 `2800ms`）ごとに同一スライド内を自動巡回。`hybrid`: 自動進行し、最終ステップ到達または手動操作で停止 |
| `data-spot-start` | `"0"` / `"1"` | `"1"` | `"0"` のときはスライド進入直後に全 `.spot-item` を `.is-dim`・ビーム消灯（`--bo: 0`）にし、見出しのみ見せる |
| `data-spot-overview` | `"true"` / `"false"` | `"false"` | `"true"` のとき、最終ステップの後に全要素明転（`.is-overview`）のステップを1つ追加 |
| `data-spot-keep` | `"true"` / `"false"` | `"false"` | `"true"` のとき、通過済みステップの要素に `.is-past` を付与（既定は `.is-dim` に戻る） |
| `data-spot-interval` | ミリ秒整数（最小 `600`） | `"2800"` | `auto` / `hybrid` モード時の自動進行間隔 |
| `data-chapter` | 章ID（任意文字列） | なし | 上部 `.agenda` バーを自動生成し、現在章を `.is-current` でハイライト |
| `data-chapter-label` | 表示ラベル | `data-chapter` と同値 | `.agenda` バーに表示する日本語/英語ラベル |
| `data-no` | `"false"` | （付与する） | 表紙以外の右下に自動付与されるスライド番号 `.no` を，このスライドだけ付けない |
| `data-spot-style` | `"circle"` / `"frame"` / `"band"` / `"column"` / `"reticle"` / `"spotlight-cone"` | `"circle"` | スポットライトビームの形状（`<html>` / `#deckStage` に書けばデッキ全体、`<section>` に書けば個別スライドに適用） |
| `data-transition` | `"fade"` / `"zoom"` / `"glide"` / `"lift"` / `"iris"` / `"wipe"` / `"focus"` | `"fade"` | スライド切替の演出（`<html>` / `#deckStage` / `<section>` のいずれにも指定可。`glide` / `lift` / `wipe` は `#deckStage[data-nav-dir]` で前後方向へ自動反転） |
| `data-surface` | `"optical"` / `"architect"` / `"instrument"` / `"editorial"` / `"monolith"` | `"optical"` | カードや枠の造形系統（角丸・枠線・上辺反射・影トークンを一括切替） |
| `data-backdrop` | `"void"` / `"dot-matrix"` / `"arch-grid"` / `"scanlines"` / `"editorial-columns"` / `"radial-rings"` / `"diagonal-hatch"` | `"void"` | ステージ背景の極薄テクスチャ（純 CSS・`.slide::before` に描画、`--spot-rgb` に自動追従） |

### 要素側 `data-*` 属性（`.spot-item` / カウントアップ数値）

| 属性 | 指定形式 | 例 | 動作 |
|---|---|---|---|
| `data-spot-step` | 単一 / カンマ区切り / 開区間 / 閉区間 | `"1"`, `"1,3"`, `"2+"`, `"2-4"` | 現在ステップが条件を満たすとき `.is-lit` になる |
| `data-spot-radius` | ピクセル数値または `px` 付き | `"420"`, `"520px"` | 自動計算の代わりにビーム半径を明示指定（複数同時点灯時は和集合半径と大きい方を採用） |
| `data-count-to` | 目標数値（整数・小数） | `"94"`, `"1.2"`, `"12480"` | スライド表示時、または内包する `.spot-item` が `.is-lit` になった瞬間に Expo-Out でカウントアップ。初期テキストには最終値を入れておく |
| `data-count-from` | 開始数値 | `"0"`, `"12"` | カウント開始値（省略時 `0`）。カウントダウン表現（`12` → `1.2`）にも使える |
| `data-count-decimals` | 小数点以下桁数 | `"1"` | 省略時は `data-count-to` の小数桁数を自動推定 |
| `data-count-duration` / `data-count-delay` | ミリ秒整数 | `"900"` / `"120"` | 変化時間（最小 `120ms`）と開始遅延 |
| `data-count-sep` / `data-count-prefix` / `data-count-suffix` | 文字列 | `","` / `"+"` / `"%"` | 3桁区切り・接頭辞・接尾辞の付与 |

---

## 3. HTML マークアップ例（5パターン）

### パターン1: 基本（1要素ずつ順番に照射）

見出しを先に見せたい場合は `data-spot-start="0"`、最初から1番目を照らす場合は省略（デフォルト `"1"`）する。

```html
<section class="slide" data-chapter="intro" data-chapter-label="01 課題" data-spot-start="0">
  <h2>現場で起きている3つのボトルネック</h2>
  <div class="grid-3">
    <article class="card spot-item" data-spot-step="1">
      <h3>1. 手作業の転記</h3>
      <p>毎週2時間の集計作業が発生している。</p>
    </article>
    <article class="card spot-item" data-spot-step="2">
      <h3>2. 版管理の分散</h3>
      <p>最新ファイルがチャットとDriveに散在。</p>
    </article>
    <article class="card spot-item" data-spot-step="3">
      <h3>3. 共有の遅延</h3>
      <p>意思決定が1週間後ろ倒しになっている。</p>
    </article>
  </div>
</section>
```

### パターン2: 複数要素の同時点灯（カンマ区切り・和集合ビーム）

同一ステップに該当する要素が複数ある場合、すべての要素を包み込む単一の和集合ビームが自動計算される。

```html
<section class="slide" data-chapter="arch" data-chapter-label="02 構成">
  <h2>入力と出力の対応関係</h2>
  <div class="two-col">
    <div class="box spot-item" data-spot-step="1,3">入力データ層</div>
    <div class="box spot-item" data-spot-step="2">変換エンジン</div>
    <div class="box spot-item" data-spot-step="1,3">最終レポート出力</div>
  </div>
</section>
```

- **Step 1 / Step 3**: 「入力データ層」と「最終レポート出力」の2つが同時に `.is-lit` となり、2要素の和集合領域を包む1つのビームが照射される。
- **Step 2**: 「変換エンジン」のみが `.is-lit` となる。

### パターン3: 累積点灯（`"2+"` と `data-spot-keep="true"`）

ステップを進めるたびに要素を積み上げたり、過去の要素を薄く残して文脈を維持したい場合に使う。

```html
<section class="slide" data-spot-keep="true">
  <h2>段階的リリースのロードマップ</h2>
  <ol class="timeline">
    <li class="spot-item" data-spot-step="1">Phase 1: PoC 検証（通過後は .is-past）</li>
    <li class="spot-item" data-spot-step="2+">Phase 2: 社内ベータ（Step 2以降ずっと .is-lit）</li>
    <li class="spot-item" data-spot-step="3">Phase 3: 本番展開</li>
  </ol>
</section>
```

### パターン4: オーバービュー付き（`data-spot-overview="true"`）

各要素を個別に説明した後、最後にもう1回右キーを押すことでスライド全体を見渡すステップを追加する。

```html
<section class="slide" data-spot-overview="true">
  <h2>導入効果のサマリー</h2>
  <div class="kpi-row">
    <div class="kpi spot-item" data-spot-step="1" data-spot-radius="380">-62% 工数削減</div>
    <div class="kpi spot-item" data-spot-step="2" data-spot-radius="380">3.4x 処理速度</div>
    <div class="kpi spot-item" data-spot-step="3" data-spot-radius="380">99.9% 稼働率</div>
  </div>
</section>
```

- **Step 1 → 2 → 3**: 各KPIカードを順番に照射。
- **Step 4（自動追加）**: スライドに `.is-overview` が付与され、全カードが `.is-lit`、ビームがステージ中央 `(960px, 540px)`・半径 `1100px`・`--bo: 0.45` になる。

### パターン5: ハイブリッド自動進行（`data-spot-mode="hybrid"`）

スライドを開くと一定間隔でスポットが自動進行し、発表者が矢印キーやクリックで介入した瞬間に手動制御へシームレスに移行する。

```html
<section class="slide" data-spot-mode="hybrid" data-spot-interval="2400" data-spot-overview="true">
  <h2>処理パイプラインの流れ</h2>
  <div class="flow">
    <div class="node spot-item" data-spot-step="1">収集</div>
    <div class="node spot-item" data-spot-step="2">前処理</div>
    <div class="node spot-item" data-spot-step="3">推論</div>
    <div class="node spot-item" data-spot-step="4">可視化</div>
  </div>
</section>
```

---

## 4. 動的スポットライトビームの座標計算仕様

`#deckStage` はビューポートに合わせて `transform: translate(offsetX, offsetY) scale(s)` で拡大縮小されるため、ブラウザの `getBoundingClientRect()` はスケーリング後の画面座標を返す。これを 1920×1080 ステージ基準座標へ正確に戻すため、以下の式で逆変換を行う。

### 単一要素のステージ座標変換

各点灯要素 $i$ の `getBoundingClientRect()` を $r_i$、`#deckStage` の `getBoundingClientRect()` を $R$、現在の倍率を $s = \max(\text{currentScale}, 0.01)$ とすると、ステージ基準の矩形は次のように求められる。

$$
x_i = \frac{r_i.\text{left} - R.\text{left}}{s}, \quad
y_i = \frac{r_i.\text{top} - R.\text{top}}{s}, \quad
w_i = \frac{r_i.\text{width}}{s}, \quad
h_i = \frac{r_i.\text{height}}{s}
$$

単一要素の場合の中心座標は次の式と一致する。

$$
\text{bx} = \frac{r.\text{left} - R.\text{left}}{s} + \frac{r.\text{width}}{2s}, \quad
\text{by} = \frac{r.\text{top} - R.\text{top}}{s} + \frac{r.\text{height}}{2s}
$$

### 複数要素同時点灯時の和集合バウンディングボックス

同一ステップに複数の `.spot-item` が一致した場合、全点灯要素の和集合矩形を求める。

$$
\text{minX} = \min_i x_i, \quad
\text{minY} = \min_i y_i, \quad
\text{maxX} = \max_i (x_i + w_i), \quad
\text{maxY} = \max_i (y_i + h_i)
$$

$$
W = \text{maxX} - \text{minX}, \quad H = \text{maxY} - \text{minY}
$$

$$
\text{bx} = \text{minX} + \frac{W}{2}, \quad
\text{by} = \text{minY} + \frac{H}{2}
$$

ビーム半径 `--br` は和集合矩形の半対角線長に余白を加え、`[220px, 1200px]` の範囲へクランプする。

$$
\text{br}_{\text{auto}} = \text{clamp}\!\left(\text{round}\!\left(\sqrt{(W/2)^2 + (H/2)^2} \times 1.35 + 80\right),\ 220,\ 1200\right)
$$

要素に `data-spot-radius` が指定されている場合はその値を優先する（複数要素同時点灯時は和集合を覆うため `max(customRadius, br_auto)` を採用）。

### 特殊状態のビームパラメータ

コントローラーは円形スポット用の `--bx`, `--by`, `--br`, `--bo` に加え、和集合バウンディングボックスを表す `--bl`（左端）, `--bt`（上端）, `--bw`（幅）, `--bh`（高さ）を同時に更新する。また、`zoom` / `glide` / `lift` などのスライド遷移 transform が掛かっている最中でも座標がズレないよう、基準矩形には `slideEl.getBoundingClientRect()` とその実効スケールを用いる。

| 状態 | `--bx` | `--by` | `--br` | `--bo` | `--bl` / `--bt` / `--bw` / `--bh` |
|---|---|---|---|---|---|
| 通常照射（`step >= 1`） | 算出値 `px` | 算出値 `px` | 算出値 `px` | `1` | 和集合矩形の `minX`, `minY`, `W`, `H` |
| 全消灯（`step === 0`） | `960px` | `540px` | `220px` | `0` | `960px`, `540px`, `0px`, `0px` |
| 全体明転（`.is-overview`） | `960px` | `540px` | `1100px` | `0.45` | `120px`, `96px`, `1680px`, `896px` |

---

## 5. キーボード操作・インタラクション一覧

| 操作 | 機能 |
|---|---|
| `ArrowRight` / `ArrowDown` / `Space` / `PageDown` / `Enter` | 次のスポットライトステップへ進む（最終ステップなら次のスライドへ。ステップの無いスライドは1キー1枚） |
| `ArrowLeft` / `ArrowUp` / `PageUp` / `Backspace` | 前のスポットライトステップへ戻る（最初のステップなら前のスライドの最終ステップへ） |
| `Shift + ArrowRight` / `Shift + ArrowLeft` | ステップを飛ばして次 / 前のスライドへ直接移動 |
| `Home` / `End` | 最初 / 最後のスライドへ直接移動 |
| `R` | 現在スライドのCSSアニメーションを再再生（`.visible` 付け直し + `offsetWidth` リフロー）し、ステップを初期値へ戻す |
| `O` | 現在スライドの全体表示（`.is-overview`）をトグル |
| `F` | フルスクリーン切替 |
| `E` | インライン編集モード切替（`contenteditable="true"`、`localStorage` 自動保存、`Escape` で終了） |
| `Ctrl + S` / `Cmd + S` | クリーンHTML保存（ランタイムクラス・自動挿入 `.agenda` / `.spot-beam`・`#deckStage` インライン `style` を除去してダウンロード） |
| マウスホイール | 上下スクロールで前/次のステップへ移動（700ms デバウンス付き） |
| タッチスワイプ | 左右50px以上の水平スワイプで次/前のステップへ移動 |
| URLハッシュ (`#1`〜`#N`) | スライド番号を双方向同期（直接URL指定での初期表示・履歴移動に対応） |
| 印刷 (`beforeprint` / `afterprint`) | 印刷前に全スライドを `.is-overview` で可視化し、印刷後に元のスライド・ステップ・拡大率を安全に復元 |

---

## 6. クリーンHTML保存とホバーホットゾーンの設計メモ

- **ホバーホットゾーン制御**: CSS の兄弟セレクタ（`~`）ではなく、`#editHotzone` と `#editToggle` の `mouseenter` / `mouseleave` と `400ms` のタイマーで表示を維持する。これによりカーソルがホットゾーンからボタンへ移動する間にボタンが消える問題を防ぐ。
- **クリーンHTML保存**: `document.documentElement.cloneNode(true)` を複製したうえで、以下を除去してから保存する。
  - `.active`, `.is-active`, `.visible`, `.is-prev`, `.is-lit`, `.is-dim`, `.is-past`, `.is-overview`
  - 自動挿入した `.agenda` ・`.spot-beam` ・`.no`（いずれも `data-auto-generated="true"`）
  - `#deckStage` のインライン `style` および `data-nav-dir`、`.spot-beam`・`#progressFill` のインライン `style`
  - カウントアップ実行中（`data-count-animating="true"`）だった `[data-count-to]` 要素の途中値（最終目標値へ確定）
  - `contenteditable` 属性および `body.is-editing`
- **保存API**: File System Access API（`window.showSaveFilePicker`）を優先し、非対応ブラウザや制約環境では `Blob` + `<a download>` へ自動フォールバックする（ユーザーキャンセル時の `AbortError` は正常終了として扱う）。

---

## 7. 2つの進行スタイル：「手動ステップ送り型」と「時間差演出型」

同じコントローラーで，スライドごとに次の2つを混在できる。

| | 手動ステップ送り型 | 時間差演出型（お手本 `成果報告_東京B` の方式） |
|---|---|---|
| 目印 | `.spot-item` ＋ `data-spot-step` を置く | `.spot-item` を置かない |
| キー操作 | 1キーで1ステップ，最後のステップの次でスライド送り | 1キーで1枚 |
| 視線の誘導 | 発表者のキー操作に合わせて `.spot-beam` が移動 | `.slide.visible` が付いた瞬間から，`--d` / `--i` の遅延で `.lit`・`.r`・`.spot-sweep` / `.ebb` / `.drift` / `.scan` が時間で順に光る |
| 向く場面 | 質疑で戻りながら説明する本編 | 滑らかな動きを見せる成果報告・展示・動画向け |
| 操作バー | `#slideCounter` `#stepCounter` `#progressFill` で現在位置を出す | 無くてよい（検証スクリプトも任意扱い） |

時間差演出型では，1枚の見せ場を **3〜6 秒以内に完成状態へ着地**させ，無限ループ（`infinite`）は使わない。`R` キーでその場の演出を最初から再生し直せる。

### アーキタイプを時間差演出型に変換する

`slide-archetypes.md` の型は手動ステップ送りで書かれている。時間差演出型にするには，各 `.spot-item data-spot-step="N" data-spot-radius="…"` を `lit is-lit` に置き換え，`style="--d:2.2s"` で点灯の遅れを秒で与える（例: 3つの要点を 0.5 秒間隔で `--d:2.2s` `--d:2.7s` `--d:3.2s`）。`is-lit` は点灯枠の見た目（`.xxx.is-lit` のCSS）を静的に当て，`.lit` が `.slide.visible` から `--d` 後に暗→明へ遷移させる。実機確認では，表紙（アーキタイプ1）・統合（4）・積層（6）・結び（10）がこの方式で動き，ステップ型のスライドと同じデッキに混在できた。
