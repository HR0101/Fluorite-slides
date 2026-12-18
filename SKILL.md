---
name: fluorite-slides
description: |
  黒背景（#08090a）の1920x1080固定ステージ上で、動きのある演出と「同一スライド内の見せたい箇所を順番にスポットライトで光らせる」単一HTMLプレゼンテーション（ゼロ依存・ライブ編集・クリーン保存対応）を作成するスキル。
  トリガー: 「fluorite-slides」「黒背景のスライドを作って」「スポットライト演出付きスライド」「順番に光るプレゼン」「動きのある単一HTMLスライド」「発表用HTMLデッキ」「既存スライドをスポットライト強化して」「PPT/HTMLを黒背景スライドに変換して」
  Triggers: "fluorite-slides", "dark background HTML slides", "sequential spotlight presentation", "animated single-HTML slide deck", "spotlight reveal deck", "convert slides to dark spotlight HTML", "enhance slides with spotlight".
---

# Fluorite Slides — 黒背景・順次スポットライト単一HTMLプレゼンテーション作成スキル

`#08090a` の深い黒ステージ（1920×1080 固定）上で、**光と明暗コントラストによる視線誘導**と**動きのあるアニメーション**を組み合わせ、同一スライド内の注目箇所を順番にスポットライトで照らし出すゼロ依存・単一HTMLプレゼンテーションを生成する。

---

## 1. 基本設計思想（Core Principles）

1. **光と暗闇で階層を作る（Light Over Borders）**
   - 情報階層は枠線や派手な背景色ではなく、**明度差（非フォーカス領域の減光 vs スポットライト領域の明転）**と**余白**で表現する。
   - 汎用AI的な紫グラデーション・ネオン過多・装飾のための不要な罫線・カード枠の乱用は禁止する。
2. **同一スライド内の順次スポットライト（In-Slide Sequential Spotlight）**
   - 1枚のスライドに情報を詰め込んで一気に見せるのではなく、`data-spot-step` と `.spot-beam` により**「今話している1点」だけを光らせ**、話し手のペースまたは自動演出で視線を誘導する。
3. **1920×1080 固定ステージの絶対維持（Fixed Broadcast Stage）**
   - あらゆる画面サイズ・モバイル端末でもリフローさせず、`.deck-viewport` + `.deck-stage` を `transform: translate(...) scale(...)` で等倍スケーリングし、レイアウト崩れを構造的に防ぐ。
4. **ゼロ依存・単一ファイル完結（Zero-Dependency Single HTML）**
   - 外部JSフレームワーク・ビルドツール不要。すべてのCSS・JS・SVGを1つの `.html` ファイルに内包し、ブラウザだけで発表・ライブ編集・クリーン保存（`Ctrl+S`）・印刷まで完結させる。

---

## 2. ディレクトリ構成と Progressive Disclosure（参照ファイル一覧）

必要なフェーズで該当ファイルのみを読み込み、コンテキストを最小限に保ちながら一貫した品質を担保する。

| ファイルパス | 役割・内容 | 主な読み込みタイミング |
|---|---|---|
| `references/viewport-base.css` | **基盤CSSの正本**。1920×1080固定ステージ・深暗トークン・サーフェス造形5系統（`data-surface`）・背景質感7種（`data-backdrop`）・ビーム形状6種（`data-spot-style`）・スライド切替7種（`data-transition`）・リビール8種（`.r`, `.r-mask`, `.r-wipe`, `.r-focus`, `.r-track`, `.r-scale`, `.r-slide-x`, `.lit`）・アジェンダ・操作バー・`.no`・印刷・`prefers-reduced-motion` | Phase 4（テンプレートに内包済み。直したら `--sync-fix`） |
| `references/spotlight-engine.md` | 同一スライド順次スポットライトエンジン仕様（`data-spot-step`, `data-spot-mode`, `data-spot-style`, `data-transition`, `data-surface`, `data-backdrop`, `data-count-to`, `.spot-beam`） | Phase 2 / Phase 4 |
| `references/motion-choreography.md` | 光と動きのCSSパターン集（リビール8種、自動走査4種、図形・データモーション13種：`.mv`, `.fly`, `.rods`, `.melt`, `.cal`, `.tick`, `.trace`, `.ring-fill`, `.fan`, `.signal`, `.sift`, `.radar`, `.curtain-split`, `.stack`）、§7 光の文法10種、§8 エンジン連動モーション（切替7種・ビーム6種・カウントアップ） | Phase 2 / Phase 4 |
| `references/slide-archetypes.md` | 10種のスライド型カタログ（1〜10：表紙・目次・3カラム・統合・比較・積層・KPI・ロードマップ・デモ・結び） | Phase 2 / Phase 4 |
| `references/slide-archetypes-2.md` | さらに12種（11〜22：宣言・引用・章扉・比較表・工程フロー・棒グラフ・ギャラリー・コード・関係図・指標の壁・Q&A・体制） | Phase 2 / Phase 4 |
| `references/slide-archetypes-3.md` | さらに10種（23〜32：エディトリアル表紙・数値表紙・折れ線推移・2×2象限・ファネル・縦タイムライン・構成比リング・因果ツリー・光学スプリット比較・マルチデバイス） | Phase 2 / Phase 4 |
| `references/design-guidelines.md` | **単独デザイン＆品質ガイドライン**（数字の見せ方 7 原則・図形はみ出し防止 8 鉄則・安全収容サイズ早見表・WCAG AAA 基準・トークン契約） | Phase 2 / Phase 4 / 拡張時（必読） |
| `references/numeric-visuals-and-pierce.md` | **数値ストーリーテリング＆3D 画面貫通アーキタイプカタログ 33〜38**（ユニット縦棒急増・散逸タイル件数表・規模ドット群・対応率＆60マス抽出・数式＋実比例バー・3D 積層画面の光軸貫通）。計 38 種（言葉 7・構造 17・物 14） | Phase 2 / Phase 4（数値・システム紹介時は必読） |
| `references/spotlight-presets.md` | **デッキの「世界」を選ぶ地図**。6軸（テーマ16×造形5×背景7×光の文法10×ビーム6×切替7×構図32）を束ねた16プリセット・ムード選定・構図のリズム規則・密度モード・感情と演出の対応・3案プレビュー手順 | Phase 1 / Phase 2 / Phase 3 |
| `references/spotlight-themes.md` | 厳選16テーマ（基本5＋書体変革5＋深色ステージ＆造形6：`cobalt-blueprint` / `burgundy-salon` / `slate-instrument` / `deep-teal-lab` / `sumi-gold-craft` / `graphite-mono-bold`）、サーフェス造形5系統、背景質感7種、書体埋め込み手順 | Phase 3 / Phase 4 |
| `templates/deck-template.html` | 単一HTMLスターターテンプレート。**基盤CSSとコントローラーを正本の完全コピーとして内包済み**（マーカー内は手で編集しない） | Phase 4 |
| `templates/spotlight-controller.js` | **コントローラーの正本**（唯一の実装）。ステップ連動スポットライト（円中心＋矩形ボックス座標）・方向連動スライド遷移・宣言的数値カウントアップ・アジェンダ・スライド番号・動画・編集・クリーン保存 | Phase 4（テンプレートに内包済み） |
| `examples/fluorite-spotlight-demo.html` | 動作確認用フルデモデッキ（基本路線・9枚） | 構造・演出の基準確認時 |
| `examples/fluorite-patterns-showcase.html` | 拡張デザイン＆モーション・ショーケース（新テーマ・造形・背景質感・ビーム形状・切替・新アーキタイプ23〜32の10枚デモ） | 拡張パターンの実動作確認時 |
| `examples/fluorite-numeric-and-pierce-showcase.html` | 数値ストーリーテリング＆3D 画面貫通ショーケース（アーキタイプ 33〜38・貫通／分断／統合分岐の 8 枚デモ） | 数値可視化・貫通演出の基準確認時 |
| `scripts/validate-deck.py` | HTMLデッキの自動検証（13項目・全38アーキタイプ対応）と，テンプレート／デモの正本コピーの同期確認（`--sync-check` / `--sync-fix`） | Phase 5（納品前の必須検証） |
| `scripts/visual-check.py` | Headless Chrome (CDP) による**実レンダリングはみ出し・枠切れ・リング内径干渉・テキスト重なり・数値改行の自動検査**＋レビューシート生成（`--sheet`） | Phase 5（納品前の視覚品質ゲート） |
| `scripts/export-pptx.py` | 生成した Fluorite HTML デッキを PowerPoint（`.pptx`）へ書き出すハイブリッド変換ツール（Chrome CDP + `python-pptx`、`--mode hybrid|image` / `--steps` 対応） | 納品・共有時の任意書き出し |

---

## 3. 絶対に破ってはならない不変条件（Non-Negotiable Invariants）

生成・変換・強化のいずれのモードでも、以下の5条件を**例外なく**遵守する。1つでも違反があれば納品不可とし、Phase 5 で必ず修正する。

1. **1920×1080 固定ステージの維持（リフロー禁止）**
   - 外枠 `.deck-viewport` と内部固定キャンバス `.deck-stage`（`width: 1920px; height: 1080px;`）を必ず維持し、JavaScript で `k = Math.min(innerWidth / 1920, innerHeight / 1080)` を算出して中央配置スケーリングする。
   - モバイルや狭小ウィンドウでも `@media` による縦積みリフローやレスポンシブ再配置は一切行わない。
2. **スライド切替に `display: none` を使わない**
   - 非表示スライドの制御には必ず `visibility: hidden; opacity: 0; pointer-events: none;` を用い、アクティブ時に `visibility: visible; opacity: 1; pointer-events: auto;` へ遷移させる。
   - `display: none` を使うとアニメーション再発火・レイアウト計測・スポットライト座標計算（`.spot-beam` のバウンディング取得）が破綻するため厳禁とする。
3. **`prefers-reduced-motion` と `@media print` の完全対応**
   - `@media (prefers-reduced-motion: reduce)` では移動・点滅・スイープ系アニメーションを無効化し、状態切替のみを即時反映する。
   - `@media print` ではすべてのスライドを1ページ1枚（16:9）で展開し、**すべてのスポットライト対象要素（`[data-spot-step]`）を強制的に明転表示（`opacity: 1`、減光解除）**し、UIコントロール・編集オーバーレイ・`.spot-beam` の装飾残骸を非表示にする。
4. **編集ホットゾーンは CSS `~` ではなく JS 400ms タイマー制御**
   - 画面端の編集トグルやツールバー表示トリガー（ホットゾーン）は、CSS の一般兄弟結合子（`~`）や `:hover` のみで組まない（カーソル離脱時のちらつき・クリック不能の原因になる）。
   - 必ず `mouseenter` / `mouseleave` と **400ms の遅延タイマー（`setTimeout` / `clearTimeout`）**を用いた JavaScript で開閉制御する。
5. **CSS 関数の直接マイナス否定の禁止**
   - `-clamp(...)`、`-min(...)`、`-max(...)`、`-var(--x)` のような直接マイナス前置はブラウザ互換性バグやパース失敗を引き起こすため禁止する。
   - 負の値が必要な場合は必ず `calc(-1 * clamp(...))` や `calc(-1 * var(--x))` のように `calc(-1 * ...)` 形式で記述する。
6. **図形・枠からの文字はみ出し／衝突の厳禁と数値タイポ規律**
   - 数値を見せるスライドでは「大きい数字だけ」で終わらせず、`references/design-guidelines.md` §2 に従い **ユニット図形（1 本・1 枚・1 点 ＝ 現実の 1 単位）＋数字と単位の 2.2〜3.5 倍サイズ比＋`tabular-nums`＋`white-space: nowrap`＋単位注釈（`.note`）** で設計する。
   - ドーナツリング・ピル・カード・バー・象限ボード等の図形内に文字を収めるときは安全収容サイズ表（`references/design-guidelines.md` §3）を守り、`overflow: hidden` で文字を隠さない。納品前に `scripts/visual-check.py` で**はみ出し・リング干渉・衝突・数値の途中改行が 0 件**であることを必ず検証する。

---

## 4. 制作ワークフロー（Phase 1〜5）

### Phase 1: モード判定 & 要件ヒアリング

まずユーザーの依頼内容を次の3モードのいずれかに判定する。

- **Mode A — 新規作成（From Scratch）**: テーマ・メモ・構成案から黒背景スポットライトデッキを新規構築する。
- **Mode B — 既存 HTML / PowerPoint 変換（Convert）**: 既存の `.html` / `.pptx` / PDF / Markdown 構成を取り込み、1920×1080 固定黒ステージ＋順次スポットライト構造へ再設計する。
- **Mode C — 既存スライドのスポットライト強化（Spotlight Upgrade）**: 既存の単一HTMLスライドの骨格やテキストを活かしつつ、`data-spot-step`・`.spot-beam`・光と動きの演出を組み込む。

入力情報が不足している場合は、以下を簡潔に確認する（明示済みまたは推測で進められる項目は合理的デフォルトを採用し、質問を最小限に留める）：
1. **目的・想定聴衆**（成果報告、技術LT、ピッチ、研究発表、プロダクトデモなど）
2. **想定枚数・発表時間**（例：10〜15枚 / 5〜10分）
3. **発表スタイル**（登壇者が手動でステップ送り / 展示・動画向けの自動再生 / 導入自動＋本編手動のハイブリッド / **時間差演出型＝1キー1枚で，光と動きが時間で順に進む**。`spotlight-engine.md` §7 参照。成果報告のように動きを見せたいときの既定）
4. **密度**（話す用＝1枚1主張で大きく / 読む用＝1枚で完結し情報を詰める。`spotlight-presets.md` §4）
5. **ムードと聞き手**（信頼・端正／驚き・熱量／静けさ・思索／精密・安心。`spotlight-presets.md` §2）。これと用途から**プリセット候補を3つ**選ぶ
6. **カラーテーマ・造形**（16種＋サーフェス5系統＋背景質感7種。未指定時は成果報告プリセット＝`fluorite-ice` を基準に，**3案のプレビューで選んでもらう**。`spotlight-presets.md` §6）

---

### Phase 2: ストーリー設計 & スポットライト設計

`references/spotlight-engine.md`、`references/slide-archetypes.md`、`references/motion-choreography.md` を参照し、全スライドの設計図（アウトライン＋スポットライト割り当て表）を固める。

1. **アーキタイプ選定**: 各スライドの役割に応じて `references/slide-archetypes.md`（1〜10）、`references/slide-archetypes-2.md`（11〜22）、`references/slide-archetypes-3.md`（23〜32）、`references/numeric-visuals-and-pierce.md`（33〜38：数値ユニット可視化＆3D 画面貫通）の計 **38種** から最適な型を選ぶ。数字のインパクトを見せる場面は `33〜37`、複数画面・複数業務が 1 つの軸でつながる全体像は **`38. arch-stack-pierce`** を優先採用する。**言葉・構造・物の3系統を交互に挟み**、同じ型の連続・同じ系統の4枚連続・6枚以上で4種類未満を避ける（`spotlight-presets.md` §3。検証の12項目目が警告する）。選んだプリセットの「構図の流れ」を出発点にする。
2. **進行スタイルと `data-spot-mode` の選定（スライド単位）**。`.spot-item` を置かないスライドは「時間差演出型」（1キー1枚。`.r` / `.lit` の `--d`・`--i` と `.spot-*` の自動走査で視線を導く）になる。ステップ送りが要るスライドだけ次を使う:
   - `data-spot-mode="manual"`: 発表者の `Arrow` / `Space` 操作に合わせて1ステップずつスポットライトを進める（通常のプレゼン・質疑応答の標準）。
   - `data-spot-mode="auto"`: スライド表示後に一定間隔で自動的にステップを巡回・進行する（タイトル導入、展示ループ、データ推移の自動デモ向け）。
   - `data-spot-mode="hybrid"`: 冒頭の導入演出（Step 1）だけ自動点灯し、Step 2以降は発表者の手動操作に委ねる（テンポと制御性を両立したいキーメッセージ向け）。
3. **ステップ分割ルールと視線誘導**:
   - **1スライドあたり最大 3〜5 ステップ**を厳守する（6ステップ以上になる場合はスライドを分割する）。
   - 視線は **左→右（Z型）**、**上→下（時系列・階層）**、または **全体俯瞰→核心ズーム（結論先行）** のいずれか一貫した動線に揃える。
   - 非フォーカス要素は完全に消すのではなく低輝度（例：`opacity: 0.22〜0.35`）で文脈を残し、アクティブな `data-spot-step` のみ高輝度＋`.spot-beam` で浮き上がらせる。
4. **モーション・切替・ビームの配分**:
   - すべての要素を同時に動かさない。1スライドにつき主役となるモーション（リビール8種、自動走査4種、図形・データモーション13種：`.mv`, `.fly`, `.rods`, `.melt`, `.cal`, `.tick`, `.trace`, `.ring-fill`, `.fan`, `.signal`, `.sift`, `.radar`, `.curtain-split`, `.stack`、および `data-count-to` 等）は **1〜2系統まで** に絞る。
   - スポットライトビーム形状（`data-spot-style`: `circle` / `frame` / `band` / `column` / `reticle` / `spotlight-cone`）とスライド切替（`data-transition`: `fade` / `zoom` / `glide` / `lift` / `iris` / `wipe` / `focus`）はデッキ全体で基本 1 系統に揃え、山場（章扉・比較・クライマックス）のみ個別スライドで切り替える。

---

### Phase 3: デザインシステム確定

`references/spotlight-presets.md` と `references/spotlight-themes.md` を参照し、デッキ全体の「世界」を確定する。

1. **3案のプレビューで選んでもらう**（`spotlight-presets.md` §6）。Phase 1 のムード・聞き手・密度から、テーマ・造形（`data-surface`）・表紙の型（1 / 23 / 24）・光の文法が互いに違うプリセットを3つ（安全案1・表現案2）選び、各案の**表紙1枚**の単一HTML（`previews/preview-a.html` など）を作って見せる。画面にテーマ名・「プレビュー」・要件メモを出さない。ユーザーが明示的にテーマを指定したときは、それを1案に入れて残りを周りに作る。
2. **テーマ（16種）・造形（5系統）・背景質感（7種）**を確定する（一覧は `spotlight-themes.md`）。
   - ゴシック系（Noto Sans JP）: `fluorite-ice`（既定）/ `amber-stage` / `emerald-optical` / `crimson-keynote` / `monochrome-editorial`
   - 書体の声を変えるもの: `noir-editorial`（明朝）/ `cyan-terminal`（日本語等幅）/ `copper-forge`（極太ゴシック）/ `moss-observatory`（明朝＋ゴシック）/ `silver-fog`（細ゴシック）
   - 深色ステージ＆造形一体型: `cobalt-blueprint`（濃紺設計図）/ `burgundy-salon`（深臙脂サロン）/ `slate-instrument`（スレート計器）/ `deep-teal-lab`（深海ラボ）/ `sumi-gold-craft`（墨と金箔）/ `graphite-mono-bold`（グラファイト極太）
   - 造形 (`data-surface`): `optical` / `architect` / `instrument` / `editorial` / `monolith`
   - 背景質感 (`data-backdrop`): 既定は `void`（なし）。`dot-matrix` / `arch-grid` / `scanlines` / `editorial-columns` / `radial-rings` / `diagonal-hatch` は方眼・ドットなどの装飾なので，ユーザーが求めたときだけ使う
3. **光の文法（10種）・ビーム形状（6種）・スライド切替（7種）を決める**（`motion-choreography.md` §7・§8）。テーマの既定を使い、1スライドに追加で足す光の文法は1種まで。
4. **ベースキャンバス**: `#050505`〜`#0e0f10` の、テーマごとの**単色深暗背景**（漆黒・濃紺・深緑・深臙脂・墨・スレート。純黒 `#000` にしない）。背景にグラデーションやオーロラ塗りを敷かず、光はスポットライト（`.spot-beam` / `.light-*`）の単色減衰だけに留める。
5. **厳格なアンチパターン（禁止事項）**:
   - 汎用AIスライドにありがちなグラデーション背景（`linear-gradient` / オーロラ・メッシュ背景）・虹色アクセント・過剰なネオン発光（`box-shadow` / `drop-shadow` の乱発）・過度なグラスモーフィズム（強すぎる `backdrop-filter: blur()`）。
   - 情報を囲うだけの無意味な実線ボーダーやカード枠の乱用（必要な場合も極細ヘアライン `--hair` に留める）。
   - 長文の箇条書き（1項目は簡潔なフレーズに抑え、数値は `font-variant-numeric: tabular-nums`、日本語は `word-break: auto-phrase; line-break: strict;` を適用）。
   - 1デッキの中でテーマを混ぜる（テーマは1デッキ1つ。混ぜたいときは色と書体を別々に選ぶ）。
   - **AI っぽさ**: スライド／ステージのグラデーション背景・2色以上の色相遷移グラデーション・グラデーション文字（`background-clip: text`）・カードやグラフの色付きネオン発光枠・過剰な `backdrop-filter: blur()`・既定でのグリッドやドット背景装飾・画面に出るテーマ名や型名（`cobalt-blueprint / architect` のようなラベル）・番号付きの英語見出し（`25 / LINE TREND TRACE`）・広い字間の小さい大文字ラベル・16px 未満の文字・宣伝調のコピー。強調は 1 スライドに 1 か所の単色面または線で示す（検証の 13 項目目が警告する）。
   - 「AI っぽさを消す」考え方（強調を 1 つに絞る，発光・グラデーションを使わない，画面に出す文字は実際の言葉だけ，など）は Damir Sokolovsky 氏（[@heydamir](https://x.com/heydamir)）の `unslop`（CC BY 4.0）を参考にしています．

---

### Phase 4: 単一HTML生成

`templates/deck-template.html` は，基盤CSS（`viewport-base.css`）とコントローラー（`spotlight-controller.js`）を**正本の完全コピーとして内包済み**である。このファイルを複製し，次の順で仕上げる。

1. **スライドを差し替える**: `<main class="deck-stage">` の中の `<section class="slide">` を，Phase 2 の設計図どおりに書く。各 `<section>` に `data-spot-mode`・`data-chapter` / `data-chapter-label` を付け，ステップ送りのスライドには `data-spot-step="1"〜"N"` の `.spot-item` を置く。
2. **テーマを確定する**: `references/spotlight-themes.md` の変数で，基盤の `:root` の**後ろ**に書く追加ブロックだけを上書きする（基盤のマーカー内は触らない）。
3. **使うアーキタイプ・モーションのCSSだけ**（`slide-archetypes.md` の「専用 CSS スニペット」/ `motion-choreography.md`）を，テンプレートの `=== 4. CUSTOM SLIDE STYLES ===` 以降に貼る。テンプレート付属のサンプルスライド用ルール（`.cover-*` `.grid-3col` など）は，サンプルスライドと一緒に**削除してよい**（参照するスライドが無くなる）。トークンは正本の `--ink` / `--mute` / `--hair` / `--spot-rgb` を使う。`--glow-*` `--edge-light` `--ease-expo` と `.tick`（チェックマーク）は基盤に入っているので，アーキタイプ資料の「共通ベース CSS」は貼らない。`.r` は `--d`（秒）か `--i`（整数）で遅延を指定できる。
   - **アーキタイプを時間差演出型にするとき**は，`.spot-item data-spot-step="N" data-spot-radius="…"` を `lit is-lit` に置き換え，`style="--d:2.2s"` のように点灯の遅れを時間で与える（`is-lit` は点灯枠の見た目，`lit` が時間差の点灯）。`data-spot-mode` は `auto` のままでよい。`.spot-item` が1つも無いスライドは1キー1枚で進む。
4. **基盤・コントローラーを直す必要があるとき**は，`references/viewport-base.css` / `templates/spotlight-controller.js`（正本）を直し，`python3 scripts/validate-deck.py --sync-fix templates/deck-template.html examples/*.html` でコピーを更新する。デッキ側のコピーを手で直さない。
5. **コントローラーが提供するもの**（自前で書かない）:
   - ステージの 1920×1080 等倍スケーリング，ステップ送り / スライドスキップ / リプレイ / 全体表示
   - ビーム形状切替（`data-spot-style`: 円点光・矩形フレーム追従・水平/垂直バンド・照準レティクル・円錐光）と方向連動スライド切替（`data-transition`）
   - 宣言的数値カウントアップ（`data-count-to`、`R` キーリプレイ・印刷時確定・クリーン保存対応）
   - `data-chapter` からの上部アジェンダ，表紙以外の右下のスライド番号 `.no`（不要なら `data-no="false"`）
   - `<video>` の再生同期と，読み込めたときの `.ready` 付与（親要素）
   - 400ms JSタイマー制御の編集ホットゾーンとライブ編集（`contenteditable`），`Ctrl+S` クリーン保存
6. **単一HTMLで完結させる**:
   - 書体は，使う文字だけをサブセット化して base64 の `@font-face` で埋め込む（`spotlight-themes.md` §4.1「本番デッキの標準」）。Google Fonts のリンクは予備に留める。
   - 画像は data URI で埋め込む。動画は容量の都合で同梱ファイル参照（`videos/*.mp4`）にし，空き枠 `.hold` を置く。納品時に「HTMLと同じ場所に `videos/` を置く」と案内する。

---

### Phase 5: 検証 & 納品

生成した単一HTMLファイルに対して、必ず自動検証と納品案内を行う。

1. **自動検証スクリプト＋実レンダリング視覚検査の実行**:
   ```bash
   python3 scripts/validate-deck.py <出力HTMLファイルパス>
   python3 scripts/visual-check.py <出力HTMLファイルパス>
   ```
   - `validate-deck.py` で 13 項目（1920×1080 固定ステージ、`display: none` 非使用、`prefers-reduced-motion` / `@media print`、`data-spot-step` 連番整合、単一HTML完結、JS 400ms ホットゾーン、`.is-active` 整合、禁止構文、構図のリズム、AI っぽさ）に FAIL が無いことを確認する。
   - `visual-check.py` で Headless Chrome 上の実レンダリング検査（ステージ外はみ出し・枠外逸脱・`overflow: hidden` 切り欠き・円リング内径への文字干渉・テキスト同士の衝突・数値塊の途中改行）が **FAIL 0 件** であることを確認する（Chrome 利用可能環境で必須。`--sheet review.png` で一覧目視も可能）。
   - 外部書体の WARN は「書体を埋め込む」で解消する。動画の外部ファイル参照の WARN は，同梱が前提なので意図どおりなら残してよい。
   - エラー・警告が出た場合は原因を修正し、再検証でグリーンになるまで繰り返す。
   - テンプレートやデモを触ったときは `python3 scripts/validate-deck.py --sync-check templates/deck-template.html examples/*.html` も実行する。
2. **操作ガイドの添付（納品時に必ず案内）**:
   納品メッセージに以下のキーボード操作一覧を簡潔に添える。

| キー操作 | 動作 |
|---|---|
| `→` / `↓` / `Space` / `Enter` | 次のスポットライトステップへ進む（最終ステップなら次スライドへ。ステップの無いスライドは1キー1枚） |
| `←` / `↑` / `Backspace` | 前のスポットライトステップへ戻る（先頭ステップなら前スライドへ） |
| `Shift + →` / `Shift + ←` | ステップを飛ばして次・前のスライドへ直接スキップ |
| `R` | 現在のスライドのアニメーションとスポットライトを最初からリプレイ |
| `O` | 全体表示（現在のスライドの全スポットライトを一括明転／通常表示へトグル） |
| `F` | フルスクリーン表示の切替 |
| `E` | ライブテキスト編集モードの切替（画面端ホットゾーンからも操作可） |
| `Ctrl + S`（macOS: `Cmd + S`） | 編集内容を反映したクリーンな単一HTMLファイルを保存 |

---

## 5. 最終チェックリスト（納品前セルフ監査）

- [ ] 単一の `.html` ファイルのみで完結しており、外部JS/CSSフレームワークに依存していないか（書体・画像は埋め込み済みか。動画は `videos/` を同梱する案内をしたか）
- [ ] `.deck-viewport` + `.deck-stage`（1920×1080）が維持され、リフロー用メディアクエリが存在しないか
- [ ] スライド切替に `display: none` を使っていないか
- [ ] すべてのスライドでステップ数が 3〜5 以内に収まり、`data-spot-mode` が意図通りに設定されているか
- [ ] `@media print` で全 `[data-spot-step]` が明転表示され、`prefers-reduced-motion` にも対応しているか
- [ ] 編集ホットゾーンが CSS `~` ではなく JS 400ms タイマーで実装されているか
- [ ] CSS 関数の直接マイナス否定（`-clamp()` 等）が 0 件か
- [ ] `scripts/validate-deck.py` の実行結果がすべて PASS しているか（構図のリズムの WARN は、意図的でなければ型を入れ替えて解消したか）
- [ ] `scripts/visual-check.py` でステージはみ出し・枠切り欠き・リング干渉・テキスト衝突・数値改行が 0 件か
- [ ] 数値スライドに適切なユニット図形・数字/単位のサイズ比（2.2〜3.5倍）・`tabular-nums`・`white-space: nowrap`・単位注釈（`.note`）が備わっているか
- [ ] テーマが1デッキ1つで、書体（テーマの書体の声）が埋め込み済みか。3案のプレビューでユーザーが選んだ世界になっているか
