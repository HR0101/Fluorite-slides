# Fluorite-slides 数値ストーリーテリング・3D 画面貫通・はみ出し防止ガイド（33〜38）

「大きな数字を貼るだけ」の単調な KPI スライドから脱却し、**1 個＝現実の 1 単位（ユニット可視化）と光の移動で量感・変化・構造を一瞬で体感させる** 6 つの主力アーキタイプ（33〜38：計 38 種）と、AI 生成で起きやすい**図形・枠からの文字はみ出し／重なりを構造的にゼロにする設計規約**をまとめます。

| 番号 | クラス名 | 系統 | モデル表現 | 向いている伝え方 |
| :---: | :--- | :--- | :--- | :--- |
| 33 | `arch-unit-surge` | 構造 | ユニット縦棒の押し込み＆流入 | 「2 年で約 2 倍」など、増加量そのものを物理本数で体感させる |
| 34 | `arch-tile-tally` | 構造 | 散逸タイル整列＋4 列件数表 | 複数人・複数部署の件数と具体負担を 1 枚＝1 件のタイルで示す |
| 35 | `arch-scale-crowd` | 物 | 部分 vs 全体の桁違い＋ドット群 | 「声に挙がった 40 時間」対「全件 1,600 時間（10 人分）」の規模対比 |
| 36 | `arch-dual-units` | 物 | 対応率タイル点灯＋60 マス抽出 | 全体の何割を解決／削減できるかを 2 領域並べて物理マスで示す |
| 37 | `arch-equation-bar` | 構造 | 巨大数式＋実比例スプリットバー | 「売上 − 手数料 ＝ 入金額」など内訳の割合差を 1 本の帯で割って光らせる |
| 38 | `arch-stack-pierce` | 物 | 3D 積層画面の光軸貫通（貫通／分断／統合分岐） | 複数画面・複数業務が 1 つの共通キーで貫通してつながるシステム全体像 |

---

## 1. 数字の見せ方 7 原則（Numeric Storytelling Grammar）

数字は「テキスト」ではなく**光の量感と物理個数**として設計します。

1. **数字の横に必ず「現実の単位を表す物理図形」を添える（Unit Visualization）**
   - `月4.8万件` なら 48 本の縦棒（`1本＝1,000件`）、`38件の声` なら 38 枚のタイル（`1枚＝1件`）、`1,600時間` なら 10 人分のドット塊（`1点＝1時間、1塊＝160時間`）。
   - 聴衆がグラフの軸目盛りを読まなくても、**見た瞬間の面積と個数で「多い・増えた・半分減った」が直感で伝わる**構造を最優先します。
2. **「数字」と「単位・前後ラベル」は 2.2 倍〜3.5 倍のサイズ比を付ける**
   - 基準例: 主役数字 `150px〜204px` に対し単位 `44px〜52px`、中数字 `50px〜64px` に対し単位 `22px〜26px`。
   - 同じ大きさで `40時間` と書くと塊が鈍くなります。数字本体だけ太字（`700〜900`）・密字間（`letter-spacing: -0.02em〜-0.03em`）にし、単位は細め・`var(--mute)` で一歩引かせます。
3. **旧数値／部分数値は控えめ、新数値／全体数値だけに光を寄せる**
   - 変化を見せる時は **サイズ差＋輝度差＋背面光** の 3 点セットを使います（例: 2024 年 `84px`・`var(--mute)` vs 2026 年 `204px`・`var(--ink)`＋`text-shadow`＋背面斜光 `.dawn`）。
4. **数値ブロックには必ず `font-variant-numeric: tabular-nums` と `white-space: nowrap` を指定する**
   - `月4.8万件` や `1,600時間` や `99.4%` が途中で改行されると一気に素人っぽくなります。数値＋単位の塊は必ず 1 行固定（`white-space: nowrap`）にします。
5. **比較・割合のバー長さは必ず「実データに比例」させる**
   - `15,530円` 中の `308円`（2.0%）ならバー幅も厳密に `1627px : 33px`、`半日（4h）` と `丸一日（8h）` なら `310px : 620px` のように**実数値どおりの幾何比率**で描きます。
6. **数字の根拠・単位定義は画面下端の `.note` に必ず明記する**
   - 例: `1本＝1,000件` / `1点＝1時間、1かたまり＝1人の1か月（160時間）` / `試算値であり実測ではない`。
   - 誠実な単位定義と前提注釈を `bottom: 38px〜48px`、`20px〜22px`、`var(--mute)` で添えることで、数字の説得力が一気に跳ね上がります。
7. **アニメーションは「数字が増える・集まる・分かれる・縮む」物理現象と同期させる**
   - 単なるフェードインではなく、旧 25 本が左へ押し込まれて新 23 本が流れ込む、38 枚がバラバラから 5 行に揃う、1 本の帯から手数料片がパカッと離れて光るなど、**意味のある物理移動**にします。

---

## 2. 図形・枠からの文字はみ出し＆重なり完全防止ガイドライン（AI 必須規約）

HTML スライド生成で最も多い失敗は「カード・リング・ピル・バー・ステージ端から文字がはみ出す／重なる」ことです。生成時および Phase 5 検証時に以下の **8 鉄則** を例外なく守ってください。

### 鉄則 1: 1920×1080 セーフエリアの厳守
- すべてのテキストと主要図形は **`left >= 120px`, `right <= 1800px`（幅 `1680px` 以内）、`top >= 88px`（アジェンダ直下）、`bottom <= 1010px`** に収める。
- ページ番号（`.no`）と衝突しないよう、右下 `x > 1760px && y > 980px` には本文や脚注を置かない。脚注 `.note` は最大幅 `1620px`（`left: 120px; max-width: 1620px`）にする。

### 鉄則 2: 数値＋単位のコンテナ収容早見表（桁数ごとの上限サイズ）
図形の内側に数字を入れるときは、**最大文字幅（`文字数 × font-size × 0.68`、全角単位は `× 1.0`）が内側有効幅の 82% 以下** になるようにサイズを決める。

| コンテナ種別 | 内側有効幅の目安 | 最大文字数目安 | 安全な `font-size` 上限 | 必須 CSS |
| :--- | :---: | :---: | :---: | :--- |
| ドーナツリング内（`r=96`, stroke `12`） | 直径 `180px`（安全幅 `146px`） | 4〜5 文字（`99.4%`） | 数字 `48px〜52px` / 単位 `20px〜22px` | `white-space: nowrap` |
| ピル・タグ・バッジ（`.pill` / `.cc-badge`） | 可変（固定幅禁止） | 14 文字以内 | `14px〜20px` | `width: auto; white-space: nowrap; padding: 6px 16px` |
| ファネル／横棒バー内テキスト | 最小バー幅 `200px` 以上 | 6 文字以内（`4,800`） | `30px〜34px` | バー幅が狭い場合は数値をバー外右横へ逃がす |
| 象限マップ内ピン（`.qd-pin`） | ボード幅 `1080px` 内 | 10 文字以内 | `20px〜21px` | `left` は **`18%〜72%`**、`top` は **`16%〜84%`** の範囲に制限 |
| 左／右ペイン巨大数値（幅 `800px`） | `760px` | `月に約 1,600 時間` | 数字 `140px〜150px` / 単位 `46px〜52px` | `white-space: nowrap` |
| 全幅巨大数値（幅 `1680px`） | `1640px` | `月4.8万件` / `32 ARCHETYPES` | 数字 `190px〜248px` / 単位 `80px〜96px` | `white-space: nowrap` |

### 鉄則 3: 固定高さコンテナに `overflow: hidden` ＋ 長文を絶対に入れない
- カードや行の高さを `height: 180px` のように固定する場合は、**「見出し 1 行＋本文 2 行（計 40〜48 文字以内）」**に文字量を切り詰めるか、`min-height`＋十分な下余白を使う。
- `overflow: hidden` は背景や角丸クリップのためだけに使い、文字切れを隠す用途には使わない。

### 鉄則 4: 子孫セレクタの暴発で数値サイズを潰さない
- `<b><span data-count-to="16">16</span></b><span>深暗テーマ</span>` のような構造で `.stat span { font-size: 19px; }` と書くと、`<b>` の中のカウントアップ `<span>` まで縮小してしまう。
- ラベル用 `<span>` へのスタイル指定は必ず **直接子結合子（`.stat > span`）** か専用クラス（`.stat-label`）を使う。

### 鉄則 5: 絶対配置（`position: absolute`）どうしの衝突を座標計算で防ぐ
- 見出し `.slide-head` が 2 行になると下端は `top(88) + kicker(30) + 2行見出し(130) ≈ 248px` に達する。したがって本体コンテンツは **`top >= 276px`**（1 行見出しでも最低 `250px`）から開始する。
- 右上にバッジ（`.spec-pill` 等）を置く場合は、`.slide-head` に `max-width: 1180px` を付けて水平衝突を構造的に防ぐ。

### 鉄則 6: 重なるモックアップ・カードは透明状態でも文字が重ならない配置にする
- スポットライト減光（`opacity: 0.14`）は要素を完全に消さないため、背後カードと前面カードのテキスト領域が重なると透けてゴースト化する。
- デスクトップ＋モバイルの重ね配置（`arch-devices`）や積層カードでは、**前面要素の不透明背景（`background: var(--slide-bg)`）を明示する**か、**水平領域を完全に分離**する。

### 鉄則 7: 数値と記号・単位の間で改行させない
- `4.8万件`, `1,600時間`, `30分〜1時間`, `15,530円`, `99.4%` などの数値塊には必ず `white-space: nowrap` を付与し、`font-variant-numeric: tabular-nums` で桁位置を揃える。

### 鉄則 8: Phase 5 で `scripts/visual-check.py` を必ず走らせる
- 目視だけに頼らず、生成直後に必ず次を実行して **実レンダリング上のはみ出し・枠切れ・リング干渉・要素重なり・数値の意図しない改行が 0 件（PASS）** であることを機械確認する。

```bash
python3 scripts/visual-check.py path/to/deck.html --sheet preview-check.png
```

---

## 3. 新規アーキタイプ（33〜38）実装カタログ

> 共通の見出し `.slide-head` / `.kicker` は `slide-archetypes-3.md` の共通 CSS と同じです。すべての型で `var(--ink)`, `var(--mute)`, `var(--hair)`, `var(--surface)`, `var(--surface-border)`, `var(--spot-rgb)`, `var(--beam-accent)` を使うため、16 テーマ・5 造形系統のどれとも調和します。

---

### 33. Unit-Rods Surge / ユニット縦棒の押し込み＆流入（構造系統）

#### 用途
「2 年で約 2 倍」「月 2.5 万件 → 月 4.8 万件」のように、**過去から現在への急増・拡大を、1 本＝1,000 件の物理縦棒 48 本の圧縮＆流入モーションで体感させる**スライドです。

#### 推奨設定
- 時間差演出型（`data-spot-mode="auto"`）または 2 ステップ手動（Step 1: 旧 25 本、Step 2: 増分 23 本＋新数値）
- 光の文法: 斜光（`.light-dawn`）＋ユニット縦棒群（`.us-rods`）

#### HTML 構造
```html
<section class="slide arch-unit-surge"
  data-chapter="01"
  data-chapter-label="GROWTH"
  data-spot-mode="auto">

  <div class="light-dawn" style="--d: 1.2s" aria-hidden="true"></div>

  <header class="slide-head r-mask">
    <span class="kicker">01 / VOLUME SURGE</span>
    <h2>問い合わせは 2 年で約 2 倍。<br><em>やり方は、手作業のまま</em></h2>
  </header>

  <div class="us-amt us-old r" style="--d: 0.25s">
    <small>2024 年</small>
    <span class="us-num">月 2.5 万件</span>
  </div>

  <div class="us-amt us-new" aria-label="2026 年 月 4.8 万件">
    <small>2026 年</small>
    <span class="us-num">月 <b data-count-from="2.5" data-count-to="4.8" data-count-decimals="1" data-count-delay="1200">4.8</b> 万件</span>
  </div>

  <!-- 1本＝1,000件（旧 25 本: --k:0..24 / 増分 23 本: --k:25..47） -->
  <div class="us-rods" role="img" aria-label="1本1000件として25本から48本へ増加">
    <b class="old" style="--k:0"></b>
    <!-- ... --k:1 〜 24 は class="old"、--k:25 〜 47 は class="new" を配置 ... -->
    <b class="new" style="--k:47"></b>
  </div>

  <p class="us-note">1 本 ＝ 1,000 件（計 48 本 ＝ 月 4.8 万件）</p>
</section>
```

#### 専用 CSS スニペット
```css
.arch-unit-surge .slide-head h2 {
  font-size: 56px;
  line-height: 1.28;
}
.arch-unit-surge .slide-head h2 em {
  font-style: normal;
  color: var(--mute);
}
.arch-unit-surge .us-amt {
  position: absolute;
  white-space: nowrap;
  font-family: var(--font-display);
  font-weight: 700;
  line-height: 1;
  letter-spacing: -0.025em;
  font-variant-numeric: tabular-nums;
  z-index: 2;
}
.arch-unit-surge .us-amt small {
  display: block;
  font-family: var(--font-mono);
  font-size: 26px;
  font-weight: 500;
  letter-spacing: 0.08em;
  color: var(--mute);
  margin-bottom: 14px;
}
.arch-unit-surge .us-old {
  left: 120px;
  top: 472px;
  font-size: 76px;
  color: var(--mute);
}
.arch-unit-surge .us-new {
  right: 120px;
  top: 356px;
  text-align: right;
  font-size: 168px;
  color: var(--ink);
  text-shadow: 0 0 64px rgba(var(--spot-rgb), 0.42);
  opacity: 0;
  transform: translateY(22px);
  transition: opacity 0.8s var(--ease-expo) 1.5s, transform 0.8s var(--ease-expo) 1.5s;
}
.arch-unit-surge.is-active .us-new {
  opacity: 1;
  transform: none;
}
.arch-unit-surge .us-new b {
  font-size: 196px;
  color: var(--ink);
}
.arch-unit-surge .us-rods {
  position: absolute;
  left: 120px;
  top: 660px;
  width: 1680px;
  height: 224px;
  z-index: 2;
}
.arch-unit-surge .us-rods b {
  position: absolute;
  top: 0;
  left: calc(var(--k) * 35.4px);
  width: 12px;
  height: 224px;
  border-radius: 3px;
  opacity: 0;
}
.arch-unit-surge .us-rods b.old {
  background: linear-gradient(180deg, rgba(var(--spot-rgb), 0.45), rgba(var(--spot-rgb), 0.14));
  transform: translateX(calc(var(--k) * 32px));
}
.arch-unit-surge .us-rods b.new {
  background: linear-gradient(180deg, var(--ink) 0%, var(--beam-accent) 100%);
  box-shadow: 0 0 18px color-mix(in srgb, var(--beam-accent) 32%, transparent);
  transform: translateX(880px);
}
.arch-unit-surge.is-active .us-rods b.old {
  opacity: 1;
  transform: none;
  transition:
    opacity 0.45s ease calc(0.25s + var(--k) * 0.014s),
    transform 1.15s cubic-bezier(0.7, 0, 0.15, 1) 1.05s;
}
.arch-unit-surge.is-active .us-rods b.new {
  opacity: 1;
  transform: none;
  transition:
    opacity 0.4s ease calc(1.25s + (var(--k) - 25) * 0.025s),
    transform 1.05s cubic-bezier(0.2, 0.75, 0.2, 1) calc(1.2s + (var(--k) - 25) * 0.025s);
}
.arch-unit-surge .us-note {
  position: absolute;
  left: 120px;
  bottom: 52px;
  max-width: 1580px;
  font-size: 22px;
  color: var(--mute);
  margin: 0;
  z-index: 2;
}
```

#### デザイン上のコツ
- 縦棒の本数は **30〜60 本**（全幅 `1680px` に収まるピッチ `left: calc(var(--k) * (1680 - 12) / (N - 1))`）に収めると圧巻の密度が出ます。
- 右上の新数値は `right: 120px` で右揃えにし、増分バー群（右側）の真上に光の重心を揃えます。

---

### 34. Scattered-Tiles Row Tally / 散逸タイル整列＋件数表（構造系統）

#### 用途
「5 人から 38 件の声」「部門別の課題件数と現場負担」のように、**定性ヒアリングや多項目のカウントを、1 枚＝1 件の角丸タイルがバラバラの状態から各行へ整列する演出**で定量化する型です。

#### 推奨設定
- `data-spot-mode="manual"` / `data-spot-keep="true"` / `data-spot-overview="true"` / `data-spot-style="band"`（または時間差演出型）
- 光の文法: 水平帯スポット（`band`）＋散逸集約タイル（`@keyframes tt-gather`）

#### HTML 構造
```html
<section class="slide arch-tile-tally"
  data-chapter="02"
  data-chapter-label="VOICES"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="band">

  <header class="slide-head r-mask">
    <span class="kicker">02 / QUANTIFIED PAIN</span>
    <h2>5 人から 38 件の声。困りごとは、数字で表せる</h2>
  </header>

  <div class="tt-list">
    <div class="tt-grp">現場リーダー　24 件</div>
    <div class="tt-row spot-item" data-spot-step="1" data-spot-radius="620">
      <div class="tt-who"><b>中村 主任</b><small>営業部</small></div>
      <div class="tt-tiles" aria-label="10件">
        <i style="--k:0;--sx:-180px;--sy:140px;--sa:-12deg"></i>
        <!-- 計 10 個の <i>（1枚＝1件） -->
      </div>
      <div class="tt-cnt">10<small>件</small></div>
      <div class="tt-detail"><span>照会のたびに Excel を 3 つ開く</span><b>毎朝 20〜30 件</b></div>
    </div>
    <!-- 残り 4 行（合計 4〜5 行まで） -->
  </div>

  <p class="tt-note">1 タイル ＝ ヒアリングで挙がった課題 1 件（計 38 件）</p>
</section>
```

#### 専用 CSS スニペット
```css
.arch-tile-tally .tt-list {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 256px;
  display: flex;
  flex-direction: column;
  z-index: 2;
}
.arch-tile-tally .tt-grp {
  font-family: var(--font-mono);
  font-size: 20px;
  letter-spacing: 0.08em;
  color: var(--mute);
  padding: 18px 0 10px;
}
.arch-tile-tally .tt-grp:first-child {
  padding-top: 0;
}
.arch-tile-tally .tt-row {
  display: grid;
  grid-template-columns: 280px 580px 136px 1fr;
  align-items: center;
  gap: 28px;
  height: 112px;
  border-top: 1px solid var(--hair);
  padding: 0 12px;
}
.arch-tile-tally .tt-who b {
  display: block;
  font-size: 30px;
  line-height: 1.25;
  color: var(--ink);
  white-space: nowrap;
}
.arch-tile-tally .tt-who small {
  display: block;
  font-size: 20px;
  color: var(--mute);
  margin-top: 4px;
}
.arch-tile-tally .tt-tiles {
  display: flex;
  align-items: center;
  gap: 10px;
}
.arch-tile-tally .tt-tiles i {
  display: block;
  width: 40px;
  height: 46px;
  border-radius: 6px;
  background: linear-gradient(180deg, var(--ink) 0%, rgba(var(--spot-rgb), 0.55) 100%);
  box-shadow: 0 0 14px rgba(var(--spot-rgb), 0.18);
  opacity: 0;
}
.arch-tile-tally.is-active .tt-tiles i {
  animation: tt-gather 1.4s cubic-bezier(0.7, 0, 0.15, 1) calc(var(--k, 0) * 0.02s) both;
}
@keyframes tt-gather {
  0% { opacity: 0; transform: translate(var(--sx, 0px), var(--sy, 0px)) rotate(var(--sa, 0deg)); filter: brightness(0.6); }
  25% { opacity: 0.75; transform: translate(var(--sx, 0px), var(--sy, 0px)) rotate(var(--sa, 0deg)); filter: brightness(0.6); }
  100% { opacity: 1; transform: none; filter: none; }
}
.arch-tile-tally .tt-cnt {
  text-align: right;
  font-family: var(--font-display);
  font-size: 46px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
  color: var(--ink);
}
.arch-tile-tally .tt-cnt small {
  font-size: 22px;
  font-weight: 500;
  color: var(--mute);
  margin-left: 4px;
}
.arch-tile-tally .tt-detail span {
  display: block;
  font-size: 22px;
  color: var(--mute);
  line-height: 1.3;
  white-space: nowrap;
}
.arch-tile-tally .tt-detail b {
  display: block;
  font-size: 34px;
  line-height: 1.25;
  color: var(--ink);
  margin-top: 2px;
  white-space: nowrap;
}
.arch-tile-tally .tt-note {
  position: absolute;
  left: 120px;
  bottom: 40px;
  max-width: 1580px;
  font-size: 20px;
  color: var(--mute);
  margin: 0;
  z-index: 2;
}
```

#### デザイン上のコツ
- 1 行あたりのタイル数は **最大 11 枚**（`width: 40px + gap: 10px` × 11 = `540px < 580px`）が安全上限です。12 件を超える場合は `1 タイル ＝ 2 件` にスケーリングして `.tt-note` に明記します。

---

### 35. Scale Contrast & Dot-Crowd / 規模の桁違い対比＋ドット群（物系統）

#### 用途
「局所の負担（月 40 時間）」と「全社へ広げた総負荷（月 1,600 時間 ＝ 約 10 人分）」を 1 本の縦線で並べ、**左は計算式付き内訳、右は 1 点＝1 時間のドット群（10 人分）**で桁違いのスケールを体感させる型です。

#### 推奨設定
- `data-spot-mode="manual"` / `data-spot-start="1"` / `data-spot-keep="true"` / `data-spot-overview="true"` / `data-spot-style="column"`
- 光の文法: 垂直光柱（`column`）＋主役数値ブルーム（`text-shadow`）

#### HTML 構造
```html
<section class="slide arch-scale-crowd"
  data-chapter="03"
  data-chapter-label="SCALE"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="column">

  <header class="slide-head r-mask">
    <span class="kicker">03 / HIDDEN SCALE</span>
    <h2>いまの手作業にかかる時間は、全社で約 10 人分</h2>
  </header>

  <div class="sc-grid">
    <div class="sc-col sc-left spot-item" data-spot-step="1" data-spot-radius="540">
      <p class="sc-label">声に挙がった作業だけで</p>
      <div class="sc-hero">月に約<b data-count-to="40">40</b><span>時間</span></div>
      <p class="sc-sub">1 人の丸 5 日分</p>
      <div class="sc-rows">
        <div class="sc-row"><b>月次の集計</b><span>半日 ＋ 丸一日</span><em>12 時間</em></div>
        <div class="sc-row"><b>毎朝の状況確認</b><span>1 日 30 分 × 20 日</span><em>10 時間</em></div>
        <div class="sc-row"><b>台帳の照合</b><span>1 日 30 分 × 20 日</span><em>10 時間</em></div>
        <div class="sc-row"><b>期限の手計算</b><span>1 日 20 分 × 20 日</span><em>6.7 時間</em></div>
        <div class="sc-row"><b>他部署への電話</b><span>週 5 件 × 5 分 × 4 週</span><em>1.7 時間</em></div>
      </div>
    </div>

    <div class="sc-divider" aria-hidden="true"></div>

    <div class="sc-col sc-right spot-item" data-spot-step="2" data-spot-radius="560">
      <p class="sc-label">全件へ広げた総負荷</p>
      <div class="sc-hero is-glow">月に約<b data-count-to="1600" data-count-sep=",">1,600</b><span>時間</span></div>
      <p class="sc-sub">約 10 人が 1 か月働く時間に相当</p>
      <p class="sc-formula">1 件 2 分（照合 1 分 ＋ 計算 1 分）× 月 4.8 万件</p>
      <!-- 10 人分のドット塊（各 8 列 × 20 行 ＝ 160 点 ＝ 1 人 160 時間） -->
      <div class="sc-crowd" role="img" aria-label="1600時間を10人分のドット塊で可視化">
        <i style="--n:0"></i><i style="--n:1"></i><i style="--n:2"></i><i style="--n:3"></i><i style="--n:4"></i>
        <i style="--n:5"></i><i style="--n:6"></i><i style="--n:7"></i><i style="--n:8"></i><i style="--n:9"></i>
      </div>
    </div>
  </div>

  <p class="sc-note">左：ヒアリング下限値による試算（半日＝4h、丸一日＝8h、20 営業日）。右：1 点＝1 時間、1 かたまり＝1 人の 1 か月（160 時間）。</p>
</section>
```

#### 専用 CSS スニペット
```css
.arch-scale-crowd .sc-grid {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 248px;
  bottom: 128px;
  display: grid;
  grid-template-columns: 1fr 1px 1fr;
  gap: 52px;
  z-index: 2;
}
.arch-scale-crowd .sc-divider {
  background: var(--hair);
}
.arch-scale-crowd .sc-col {
  display: flex;
  flex-direction: column;
}
.arch-scale-crowd .sc-label {
  font-size: 26px;
  color: var(--mute);
  margin: 0 0 8px;
}
.arch-scale-crowd .sc-hero {
  font-family: var(--font-display);
  font-size: 46px;
  font-weight: 700;
  line-height: 1.05;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
  margin-bottom: 10px;
}
.arch-scale-crowd .sc-hero b {
  font-size: 138px;
  letter-spacing: -0.03em;
  margin: 0 10px;
}
.arch-scale-crowd .sc-hero.is-glow b {
  color: var(--ink);
  text-shadow: 0 0 56px rgba(var(--spot-rgb), 0.52), 0 0 130px rgba(var(--spot-rgb), 0.28);
}
.arch-scale-crowd .sc-hero span {
  font-size: 46px;
}
.arch-scale-crowd .sc-sub {
  font-size: 30px;
  font-weight: 700;
  color: var(--ink);
  margin: 0 0 36px;
}
.arch-scale-crowd .sc-rows {
  display: flex;
  flex-direction: column;
}
.arch-scale-crowd .sc-row {
  display: grid;
  grid-template-columns: 240px 1fr 128px;
  align-items: center;
  height: 62px;
  border-top: 1px solid var(--hair);
  white-space: nowrap;
}
.arch-scale-crowd .sc-row b { font-size: 25px; color: var(--ink); }
.arch-scale-crowd .sc-row span { font-size: 21px; color: var(--mute); }
.arch-scale-crowd .sc-row em {
  font-style: normal;
  font-size: 28px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  text-align: right;
  color: var(--ink);
}
.arch-scale-crowd .sc-formula {
  font-family: var(--font-mono);
  font-size: 22px;
  color: var(--mute);
  margin: 0 0 34px;
  white-space: nowrap;
}
.arch-scale-crowd .sc-crowd {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 10px;
  margin-top: 8px;
}
.arch-scale-crowd .sc-crowd i {
  display: block;
  width: 68px;
  height: 170px;
  background: radial-gradient(circle, var(--ink) 2.6px, transparent 3px) 0 0 / 8.5px 8.5px;
  opacity: 0;
  transform: translateY(14px);
  transition: opacity 0.45s ease calc(0.15s + var(--n) * 0.06s), transform 0.55s var(--ease-expo) calc(0.15s + var(--n) * 0.06s);
}
.arch-scale-crowd .sc-right.is-lit .sc-crowd i,
.arch-scale-crowd .sc-right.is-past .sc-crowd i,
.arch-scale-crowd.is-overview .sc-crowd i {
  opacity: 1;
  transform: none;
}
.arch-scale-crowd .sc-note {
  position: absolute;
  left: 120px;
  bottom: 40px;
  max-width: 1580px;
  font-size: 20px;
  line-height: 1.5;
  color: var(--mute);
  margin: 0;
  z-index: 2;
}
```

---

### 36. Dual Coverage Tiles & Sift Matrix / 対応率タイル＋60 マス抽出（物系統）

#### 用途
「社内向け：38 件中 33 件に対応」と「顧客向け：60 件中 29 件を削減」のように、**2 つの達成率・削減率を物理タイルと 10×6 マス群で左右に並べる**成果報告の要スライドです。

#### 推奨設定
- `data-spot-mode="manual"` / `data-spot-start="1"` / `data-spot-keep="true"` / `data-spot-overview="true"` / `data-spot-style="frame"`

#### HTML 構造（要旨）
- 左ペイン `.du-left`（`data-spot-step="1"`）：小見出し＋`38 件中 33 件に対応`＋横 2 段（19 列×2 行＝38 枚）の光タイル群（`.du-tiles i.is-on`）＋内訳リスト 5〜6 行。
- 右ペイン `.du-right`（`data-spot-step="2"`）：小見出し＋`60 件中 29 件を減らせる`＋10 列×6 行＝60 マス（`.du-grid60`：白系 20 マス `.is-a` ＋ 淡アクセント 9 マス `.is-b` ＋ 未点灯枠 31 マス）＋2 項目の凡例と結論 2 行。
- 下端 `.du-note` に `左：1 マス＝1 件。右：対象 60 件のカテゴリ別内訳` を明記。

#### 専用 CSS スニペット
```css
.arch-dual-units .du-wrap {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 266px;
  bottom: 118px;
  display: grid;
  grid-template-columns: 1fr 1px 1fr;
  gap: 52px;
  z-index: 2;
}
.arch-dual-units .du-sep { background: var(--hair); }
.arch-dual-units .du-col { display: flex; flex-direction: column; }
.arch-dual-units .du-tag {
  font-family: var(--font-mono);
  font-size: 20px;
  letter-spacing: 0.08em;
  color: var(--mute);
  margin: 0 0 8px;
}
.arch-dual-units .du-hd {
  font-size: 40px;
  font-weight: 700;
  line-height: 1.25;
  color: var(--ink);
  margin: 0 0 26px;
  white-space: nowrap;
}
.arch-dual-units .du-hd em {
  font-style: normal;
  color: var(--beam-accent);
}
.arch-dual-units .du-tiles {
  display: grid;
  grid-template-columns: repeat(19, 1fr);
  gap: 8px;
  margin-bottom: 28px;
}
.arch-dual-units .du-tiles i {
  display: block;
  height: 36px;
  border-radius: 5px;
  border: 1.5px solid rgba(var(--spot-rgb), 0.25);
}
.arch-dual-units .du-tiles i.is-on {
  border-color: var(--ink);
  background: linear-gradient(180deg, var(--ink), rgba(var(--spot-rgb), 0.62));
  box-shadow: 0 0 16px rgba(var(--spot-rgb), 0.34);
}
.arch-dual-units .du-list {
  display: flex;
  flex-direction: column;
}
.arch-dual-units .du-list p {
  display: grid;
  grid-template-columns: 196px 1fr;
  align-items: center;
  height: 54px;
  border-top: 1px solid var(--hair);
  font-size: 23px;
  font-weight: 600;
  color: var(--ink);
  margin: 0;
  white-space: nowrap;
}
.arch-dual-units .du-list p span {
  font-size: 20px;
  font-weight: 500;
  color: var(--mute);
}
.arch-dual-units .du-matrix-row {
  display: grid;
  grid-template-columns: 452px 1fr;
  gap: 32px;
  align-items: start;
  margin-bottom: 28px;
}
.arch-dual-units .du-grid60 {
  display: grid;
  grid-template-columns: repeat(10, 38px);
  gap: 8px;
}
.arch-dual-units .du-grid60 i {
  display: block;
  width: 38px;
  height: 38px;
  border-radius: 6px;
  border: 1.5px solid rgba(var(--spot-rgb), 0.22);
}
.arch-dual-units .du-grid60 i.is-a {
  border-color: var(--ink);
  background: linear-gradient(180deg, var(--ink), rgba(var(--spot-rgb), 0.68));
}
.arch-dual-units .du-grid60 i.is-b {
  border-color: var(--beam-accent);
  background: color-mix(in srgb, var(--beam-accent) 72%, var(--slide-bg));
}
.arch-dual-units .du-legend {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding-top: 8px;
}
.arch-dual-units .du-legend div {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 24px;
  font-weight: 700;
  color: var(--ink);
  white-space: nowrap;
}
.arch-dual-units .du-sw {
  width: 24px;
  height: 24px;
  border-radius: 5px;
  flex: none;
}
.arch-dual-units .du-sw.is-a { background: linear-gradient(180deg, var(--ink), rgba(var(--spot-rgb), 0.68)); }
.arch-dual-units .du-sw.is-b { background: var(--beam-accent); }
.arch-dual-units .du-takeaway {
  font-size: 26px;
  line-height: 1.6;
  color: var(--ink);
  margin: 0;
}
.arch-dual-units .du-note {
  position: absolute;
  left: 120px;
  bottom: 40px;
  max-width: 1580px;
  font-size: 20px;
  color: var(--mute);
  margin: 0;
  z-index: 2;
}
```

---

### 37. Equation & Proportional Split Bar / 巨大数式＋実比例スプリットバー（構造系統）

#### 用途
「売上 15,530 円 − 手数料 308 円 ＝ 入金額 15,222 円」や「総工数 − 自動化分 ＝ 残作業」のように、**引き算・構成比の納得感を、巨大な数式と実比例 1 本バーの切り離し発光**で伝える型です。

#### 推奨設定
- `data-spot-mode="manual"` / `data-spot-start="1"` / `data-spot-keep="true"` / `data-spot-overview="true"` / `data-spot-style="frame"`

#### HTML 構造
```html
<section class="slide arch-equation-bar"
  data-chapter="04"
  data-chapter-label="BREAKDOWN"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="frame">

  <header class="slide-head r-mask">
    <span class="kicker">04 / TRANSPARENT BREAKDOWN</span>
    <h2>内訳が見えれば、この問い合わせは不要だった</h2>
  </header>

  <p class="eb-context r">事例：「8 月の入金額が売上と合わない」　回答まで <b>2 日</b></p>

  <div class="eb-eq">
    <div class="eb-term spot-item" data-spot-step="1" data-spot-radius="420">
      <small>8 月の売上</small><b>15,530<span>円</span></b>
    </div>
    <div class="eb-op" aria-hidden="true">−</div>
    <div class="eb-term is-accent spot-item" data-spot-step="2" data-spot-radius="380">
      <small>手数料（2.0%）</small><b>308<span>円</span></b>
    </div>
    <div class="eb-op" aria-hidden="true">＝</div>
    <div class="eb-term is-result spot-item" data-spot-step="3" data-spot-radius="440">
      <small>入金額</small><b>15,222<span>円</span></b>
    </div>
  </div>

  <!-- 実比例バー（幅 1680px を 97% : 2% で分割し、右端切片が離れて発光） -->
  <div class="eb-bar-stage" aria-label="15530円のうち308円が手数料として分離">
    <div class="eb-bar-main"></div>
    <div class="eb-bar-slice"></div>
    <span class="eb-cap eb-cap-left">入金額（98.0%）</span>
    <span class="eb-cap eb-cap-right">手数料（2.0%）</span>
  </div>

  <div class="eb-foot">
    <span class="eb-foot-h">セルフ確認できる 4 項目</span>
    <div class="eb-items">
      <div class="eb-item">契約内容</div>
      <div class="eb-item">入金の予定</div>
      <div class="eb-item is-on">売上と入金額の内訳</div>
      <div class="eb-item">問い合わせの状況</div>
    </div>
  </div>
</section>
```

#### 専用 CSS スニペット
```css
.arch-equation-bar .eb-context {
  position: absolute;
  left: 120px;
  top: 256px;
  font-size: 30px;
  color: var(--mute);
  margin: 0;
  z-index: 2;
}
.arch-equation-bar .eb-context b { color: var(--ink); }
.arch-equation-bar .eb-eq {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 344px;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  z-index: 2;
}
.arch-equation-bar .eb-term {
  white-space: nowrap;
  padding: 12px 18px;
  border-radius: var(--radius-sm);
}
.arch-equation-bar .eb-term small {
  display: block;
  font-size: 24px;
  font-weight: 500;
  color: var(--mute);
  margin-bottom: 10px;
}
.arch-equation-bar .eb-term b {
  font-family: var(--font-display);
  font-size: 96px;
  line-height: 1;
  font-weight: 700;
  letter-spacing: -0.025em;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}
.arch-equation-bar .eb-term b span {
  font-size: 46px;
  font-weight: 600;
  margin-left: 6px;
}
.arch-equation-bar .eb-term.is-accent b {
  color: var(--beam-accent);
}
.arch-equation-bar .eb-op {
  font-size: 72px;
  font-weight: 700;
  line-height: 1.15;
  color: var(--mute);
  padding-bottom: 12px;
}
.arch-equation-bar .eb-bar-stage {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 562px;
  height: 112px;
  z-index: 2;
}
.arch-equation-bar .eb-bar-main {
  position: absolute;
  left: 0;
  top: 0;
  width: 1618px;
  height: 58px;
  border-radius: 8px 0 0 8px;
  background: linear-gradient(90deg, rgba(var(--spot-rgb), 0.24), rgba(var(--spot-rgb), 0.58));
}
.arch-equation-bar .eb-bar-slice {
  position: absolute;
  right: 0;
  top: 0;
  width: 40px;
  height: 58px;
  border-radius: 0 8px 8px 0;
  background: var(--beam-accent);
  transform: translateX(-22px);
  transition: transform 0.85s cubic-bezier(0.7, 0, 0.15, 1) 0.45s, box-shadow 0.85s ease 0.55s;
}
.arch-equation-bar.is-active .eb-bar-slice {
  transform: none;
  box-shadow: 0 0 56px 14px color-mix(in srgb, var(--beam-accent) 55%, transparent);
}
.arch-equation-bar .eb-cap {
  position: absolute;
  top: 76px;
  font-size: 24px;
  color: var(--mute);
  white-space: nowrap;
}
.arch-equation-bar .eb-cap-left { left: 0; }
.arch-equation-bar .eb-cap-right { right: 0; color: var(--beam-accent); font-weight: 700; }
.arch-equation-bar .eb-foot {
  position: absolute;
  left: 120px;
  right: 120px;
  top: 758px;
  border-top: 1px solid var(--hair);
  padding-top: 24px;
  z-index: 2;
}
.arch-equation-bar .eb-foot-h {
  display: block;
  font-size: 24px;
  color: var(--mute);
  margin-bottom: 22px;
}
.arch-equation-bar .eb-items {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 28px;
}
.arch-equation-bar .eb-item {
  font-size: 32px;
  font-weight: 700;
  color: var(--mute);
  padding-left: 22px;
  border-left: 3px solid var(--hair);
  white-space: nowrap;
}
.arch-equation-bar .eb-item.is-on {
  color: var(--ink);
  border-left-color: var(--beam-accent);
  text-shadow: 0 0 34px rgba(var(--spot-rgb), 0.45);
}
```

---

### 38. 3D Isometric Light-Axis Pierce / 3D 積層画面の光軸貫通（物系統・看板型）

#### 用途
`Fluorite-slides` を象徴する**看板アーキタイプ**です。斜め 3D に重なった 3 枚の製品画面（実スクショ画像でも、純 HTML/CSS で組んだ編集可能 UI モックでも動作）を、上端の光源（共通キー：`加盟店 ID`、`ユーザー ID`、`統一スキーマ` 等）から降りる **1 本の光軸が 1 層目 → 2 層目 → 3 層目と貫通**します。貫通した瞬間に楕円リングが灯り、貫通点から放射状に画面が明るく照らされ、左側の引き出し線とラベルが順に点灯します。

#### 3 つのストーリー形態（同じ部品で 3 場面に使い分け可能）
1. **貫通（`is-pierce` / 既定）**: バラけていた 3 画面が揃い、上端キーから光軸が 3 層を貫通。左に各層の役割を引き出し線で表示（システム全体像・統合紹介の主役）。
2. **分断（`is-broken`）**: 3 画面がバラけ、光軸が破線で途中消滅して下層に届かない（課題提起スライド）。
3. **統合分岐（`is-merge`）**: 貫通済みの 3 画面を左へ小さく統合配置し、右へ SVG ベジェ曲線で 3〜4 部門の業務変化へ分岐する（まとめ・導入効果スライド）。

#### 推奨スポットライト設定
- `data-spot-mode="manual"` / `data-spot-start="1"` / `data-spot-keep="true"` / `data-spot-overview="true"` / `data-spot-style="frame"`（または時間差演出型 `data-spot-mode="auto"`）

#### HTML 構造（貫通モード・ゼロ画像純 HTML モック UI 版）
> 実製品のスクリーンショット画像がある場合は、`.sp-pane` の中身を `<img src="data:image/png;base64,..." alt="">` または `background-image` に差し替えるだけで、同じ `@property --sp-r` の放射マスク照射がそのまま効きます。

```html
<section class="slide arch-stack-pierce"
  data-chapter="05"
  data-chapter-label="SYSTEM"
  data-spot-mode="manual"
  data-spot-start="1"
  data-spot-keep="true"
  data-spot-overview="true"
  data-spot-style="frame">

  <div class="sp-halo" aria-hidden="true"></div>

  <header class="slide-head r-mask">
    <span class="kicker">05 / UNIFIED ARCHITECTURE</span>
    <h2>3 つの業務が、<br>共通キー 1 つで貫通する</h2>
  </header>

  <!-- 左：各層と引き出し線で結ばれるラベル群 -->
  <div class="sp-labels">
    <div class="sp-label spot-item" data-spot-step="1" data-spot-radius="420" style="top: 392px">
      <h3>加盟店管理</h3>
      <p>契約・入金ステータス（100 店）</p>
      <span class="sp-lead" aria-hidden="true"></span>
    </div>
    <div class="sp-label spot-item" data-spot-step="2" data-spot-radius="420" style="top: 576px">
      <h3>問い合わせ管理</h3>
      <p>受付・対応履歴を即時参照（60 件）</p>
      <span class="sp-lead" aria-hidden="true"></span>
    </div>
    <div class="sp-label spot-item" data-spot-step="3" data-spot-radius="420" style="top: 760px">
      <h3>売上ダッシュボード</h3>
      <p>取引集計と異常検知（3,668 件）</p>
      <span class="sp-lead" aria-hidden="true"></span>
    </div>
  </div>

  <!-- 右：3D アイソメトリック積層ステージ＋貫通光軸 -->
  <div class="sp-stage" aria-hidden="true">
    <!-- 最下層 (Layer 3) -> 中層 (Layer 2) -> 最上層 (Layer 1) の順に重ねて光軸が物理的に貫通するように描画 -->
    <div class="sp-layer" style="top: 676px; --k: 2; --dx: 160px; --dy: 36px; --dr: 4deg">
      <div class="sp-card">
        <div class="sp-ui-bar"><i></i><i></i><i></i><span>REVENUE DASHBOARD</span></div>
        <div class="sp-ui-bars"><span></span><span></span><span></span><span></span><span></span></div>
      </div>
    </div>
    <div class="sp-ring" style="top: 742px; --k: 2"></div>
    <div class="sp-ax" style="top: 558px; height: 184px; --k: 2"></div>

    <div class="sp-layer" style="top: 492px; --k: 1; --dx: -150px; --dy: 12px; --dr: -5deg">
      <div class="sp-card">
        <div class="sp-ui-bar"><i></i><i></i><i></i><span>INQUIRY TICKETS</span></div>
        <div class="sp-ui-rows"><span></span><span class="is-key"></span><span></span></div>
      </div>
    </div>
    <div class="sp-ring" style="top: 558px; --k: 1"></div>
    <div class="sp-ax" style="top: 374px; height: 184px; --k: 1"></div>

    <div class="sp-layer" style="top: 308px; --k: 0; --dx: 120px; --dy: -40px; --dr: 3deg">
      <div class="sp-card">
        <div class="sp-ui-bar"><i></i><i></i><i></i><span>MERCHANT LEDGER</span></div>
        <div class="sp-ui-rows"><span class="is-key"></span><span></span><span></span></div>
      </div>
    </div>
    <div class="sp-ring" style="top: 374px; --k: 0"></div>
    <div class="sp-ax" style="top: 112px; height: 262px; --k: 0"></div>

    <!-- 最上部の光源オーブと共通キー名 -->
    <div class="sp-src"></div>
    <div class="sp-key-pill">加盟店 ID</div>
  </div>

  <p class="sp-foot">営業部・CS 部・コールセンター・管理層が、同一キーから同じ最新情報を参照</p>
</section>
```

#### 専用 CSS スニペット
```css
.arch-stack-pierce .sp-halo {
  position: absolute;
  left: 740px;
  top: -180px;
  width: 980px;
  height: 980px;
  background: radial-gradient(
    circle,
    color-mix(in srgb, var(--beam-accent) 22%, transparent) 0%,
    rgba(var(--spot-rgb), 0.08) 38%,
    transparent 70%
  );
  pointer-events: none;
  z-index: 0;
}
.arch-stack-pierce .sp-labels {
  position: absolute;
  inset: 0;
  z-index: 3;
}
.arch-stack-pierce .sp-label {
  position: absolute;
  left: 120px;
  width: 490px;
  padding: 18px 24px;
  border-radius: var(--radius-sm);
}
.arch-stack-pierce .sp-label h3 {
  font-size: 36px;
  line-height: 1.25;
  margin: 0 0 8px;
  color: var(--ink);
}
.arch-stack-pierce .sp-label p {
  font-size: 22px;
  line-height: 1.45;
  margin: 0;
  color: var(--mute);
}
.arch-stack-pierce .sp-lead {
  position: absolute;
  left: 470px;
  top: 52px;
  width: 280px;
  height: 2px;
  background: linear-gradient(90deg, rgba(var(--spot-rgb), 0.35), var(--beam-accent));
  transform: scaleX(0);
  transform-origin: right center;
  transition: transform 0.6s var(--ease-expo) 0.15s;
  pointer-events: none;
}
.arch-stack-pierce .sp-label.is-lit .sp-lead,
.arch-stack-pierce .sp-label.is-past .sp-lead,
.arch-stack-pierce.is-overview .sp-lead {
  transform: scaleX(1);
}

/* 3D 貫通ステージ（x=1220px を貫通光軸の中心とする） */
.arch-stack-pierce .sp-stage {
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
}
.arch-stack-pierce .sp-layer {
  position: absolute;
  left: 1240px;
  width: 0;
  height: 0;
  opacity: 0;
  transform: translate(var(--dx, 0px), var(--dy, 0px)) rotate(var(--dr, 0deg));
  filter: drop-shadow(0 3px 0 rgba(var(--spot-rgb), 0.25)) drop-shadow(0 10px 0 rgba(0, 0, 0, 0.72)) drop-shadow(0 24px 28px rgba(0, 0, 0, 0.78));
  transition:
    opacity 0.55s ease calc(0.15s + var(--k) * 0.12s),
    transform 1.05s cubic-bezier(0.65, 0, 0.15, 1) calc(0.2s + var(--k) * 0.12s);
}
.arch-stack-pierce.is-active .sp-layer {
  opacity: 1;
  transform: none;
}
.arch-stack-pierce .sp-card {
  position: absolute;
  left: -380px;
  top: -215px;
  width: 760px;
  height: 430px;
  border-radius: 16px;
  transform: rotateX(62deg) rotateZ(-35deg);
  background:
    radial-gradient(circle 280px at 310px 305px, color-mix(in srgb, var(--beam-accent) 26%, transparent) 0%, transparent 72%),
    linear-gradient(155deg, rgba(var(--spot-rgb), 0.16) 0%, rgba(16, 20, 30, 0.94) 55%, rgba(8, 10, 16, 0.98) 100%);
  border: 1.5px solid rgba(var(--spot-rgb), 0.36);
  padding: 24px 28px;
  display: flex;
  flex-direction: column;
  gap: 22px;
  overflow: hidden;
}
.arch-stack-pierce .sp-ui-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(var(--spot-rgb), 0.18);
}
.arch-stack-pierce .sp-ui-bar i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: rgba(var(--spot-rgb), 0.34);
}
.arch-stack-pierce .sp-ui-bar span {
  margin-left: 12px;
  font-family: var(--font-mono);
  font-size: 16px;
  letter-spacing: 0.16em;
  color: var(--ink);
  opacity: 0.85;
}
.arch-stack-pierce .sp-ui-rows {
  display: flex;
  flex-direction: column;
  gap: 18px;
  flex: 1;
}
.arch-stack-pierce .sp-ui-rows span {
  height: 54px;
  border-radius: 8px;
  background: rgba(var(--spot-rgb), 0.08);
  border: 1px solid rgba(var(--spot-rgb), 0.14);
}
.arch-stack-pierce .sp-ui-rows span.is-key {
  background: color-mix(in srgb, var(--beam-accent) 24%, transparent);
  border-color: color-mix(in srgb, var(--beam-accent) 72%, transparent);
}
.arch-stack-pierce .sp-ui-bars {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  align-items: end;
  gap: 20px;
  flex: 1;
  padding: 16px 24px 8px;
}
.arch-stack-pierce .sp-ui-bars span {
  border-radius: 6px 6px 0 0;
  background: linear-gradient(180deg, var(--beam-accent), rgba(var(--spot-rgb), 0.25));
}
.arch-stack-pierce .sp-ui-bars span:nth-child(1) { height: 42%; }
.arch-stack-pierce .sp-ui-bars span:nth-child(2) { height: 64%; }
.arch-stack-pierce .sp-ui-bars span:nth-child(3) { height: 55%; }
.arch-stack-pierce .sp-ui-bars span:nth-child(4) { height: 82%; }
.arch-stack-pierce .sp-ui-bars span:nth-child(5) { height: 96%; }

/* 光源オーブ・垂直貫通光軸・貫通楕円リング */
.arch-stack-pierce .sp-src {
  position: absolute;
  left: 1240px;
  top: 112px;
  width: 0;
  height: 0;
}
.arch-stack-pierce .sp-src::before {
  content: "";
  position: absolute;
  left: -110px;
  top: -110px;
  width: 220px;
  height: 220px;
  border-radius: 50%;
  background: radial-gradient(circle, #fffdf5e6 0%, color-mix(in srgb, var(--beam-accent) 55%, transparent) 22%, transparent 68%);
}
.arch-stack-pierce .sp-src::after {
  content: "";
  position: absolute;
  left: -12px;
  top: -12px;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 0 0 3px var(--beam-accent), 0 0 32px 8px var(--beam-accent);
}
.arch-stack-pierce .sp-key-pill {
  position: absolute;
  left: 1278px;
  top: 84px;
  font-family: var(--font-display);
  font-size: 46px;
  font-weight: 700;
  line-height: 1.2;
  color: var(--beam-accent);
  white-space: nowrap;
  text-shadow: 0 0 28px color-mix(in srgb, var(--beam-accent) 45%, transparent);
}
.arch-stack-pierce .sp-ax {
  position: absolute;
  left: 1237px;
  width: 6px;
  background: linear-gradient(180deg, #ffffff, var(--beam-accent));
  box-shadow: 0 0 0 1.5px rgba(8, 9, 13, 0.5), 0 0 22px 4px color-mix(in srgb, var(--beam-accent) 68%, transparent);
  clip-path: inset(0 -40px 100% -40px);
  transition: clip-path 0.55s cubic-bezier(0.5, 0, 0.8, 0.6) calc(0.65s + var(--k) * 0.42s);
}
.arch-stack-pierce.is-active .sp-ax {
  clip-path: inset(0 -40px 0 -40px);
}
.arch-stack-pierce .sp-ring {
  position: absolute;
  left: 1240px;
  width: 0;
  height: 0;
  opacity: 0;
  transition: opacity 0.35s ease calc(1.05s + var(--k) * 0.42s);
}
.arch-stack-pierce.is-active .sp-ring {
  opacity: 1;
}
.arch-stack-pierce .sp-ring::before {
  content: "";
  position: absolute;
  left: -58px;
  top: -27px;
  width: 116px;
  height: 54px;
  border-radius: 50%;
  border: 4px solid var(--beam-accent);
  background: color-mix(in srgb, var(--beam-accent) 22%, transparent);
  box-shadow: 0 0 18px 2px color-mix(in srgb, var(--beam-accent) 60%, transparent);
}
.arch-stack-pierce .sp-ring::after {
  content: "";
  position: absolute;
  left: -13px;
  top: -6px;
  width: 26px;
  height: 12px;
  border-radius: 50%;
  background: var(--beam-accent);
}
.arch-stack-pierce .sp-foot {
  position: absolute;
  left: 120px;
  bottom: 48px;
  max-width: 820px;
  font-size: 24px;
  color: var(--mute);
  margin: 0;
  z-index: 3;
}
```

#### 分断・統合分岐へのバリエーション展開
- **分断（`.is-broken`）**: `.sp-layer` を `transform: translate(var(--dx), var(--dy)) rotate(var(--dr))` のまま残し、`.sp-ax` を `repeating-linear-gradient(var(--beam-accent) 0 22px, transparent 22px 36px)` の破線にすることで「共通キーがあるのに途中で切れている」課題スライドになります。
- **統合分岐（`.is-merge`）**: `.sp-stage` を左側（`transform: translate(-540px, 110px) scale(0.66)`）へ縮小統合し、右側に 3〜4 本の SVG ベジェ曲線（`.trace`）と部門別メリット（`営業部 / CS 部 / 管理層 / 顧客`）を並べると、プレゼン終盤の最強のまとめスライドになります。

#### 印刷・`prefers-reduced-motion` フォールバック（33〜38 共通）
```css
@media print, (prefers-reduced-motion: reduce) {
  .arch-unit-surge .us-new,
  .arch-unit-surge .us-rods b,
  .arch-tile-tally .tt-tiles i,
  .arch-scale-crowd .sc-crowd i,
  .arch-stack-pierce .sp-layer,
  .arch-stack-pierce .sp-ring {
    opacity: 1 !important;
    transform: none !important;
    animation: none !important;
  }
  .arch-stack-pierce .sp-ax {
    clip-path: inset(0 -40px 0 -40px) !important;
  }
  .arch-stack-pierce .sp-lead,
  .arch-equation-bar .eb-bar-slice {
    transform: none !important;
  }
}
```
