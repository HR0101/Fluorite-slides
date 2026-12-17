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
| `references/viewport-base.css` | **基盤CSSの正本**。1920×1080固定ステージ・黒背景トークン・`.r` / `.lit`・アジェンダ・操作バー・スライド番号 `.no`・印刷・`prefers-reduced-motion` | Phase 4（テンプレートに内包済み。直したら `--sync-fix`） |
| `references/spotlight-engine.md` | 同一スライド順次スポットライトエンジン仕様（`data-spot-step`, `data-spot-mode`, `.spot-beam`） | Phase 2 / Phase 4 |
| `references/motion-choreography.md` | 光と動きのCSSパターン集（`.spot-sweep`, `.spot-scan`, `.spot-ebb`, `.spot-drift`, `.mv`, `.fly`, `.rods`, `.melt`, `.cal`, `.tick`, `.stack`）と，§7 光の文法6種（点光・縁光・斜光・地平光・走査光・軌道光） | Phase 2 / Phase 4 |
| `references/slide-archetypes.md` | 10種のスライド型カタログ（1〜10：表紙・目次・3カラム・統合・比較・積層・KPI・ロードマップ・デモ・結び） | Phase 2 / Phase 4 |
| `references/slide-archetypes-2.md` | さらに12種（11〜22：宣言・引用・章扉・比較表・工程フロー・グラフ・ギャラリー・コード・関係図・指標の壁・Q&A・体制）。言葉・構造・物の3系統 | Phase 2 / Phase 4 |
| `references/spotlight-presets.md` | **デッキの「世界」を選ぶ地図**。10プリセット（テーマ＋光の文法＋構図の流れ）・ムードからの選び方・構図のリズム規則・密度モード・感情と演出の対応・3案プレビューの手順 | Phase 1 / Phase 2 / Phase 3 |
| `references/spotlight-themes.md` | 厳選10テーマ（Fluorite Ice / Amber Stage / Emerald Optical / Crimson Keynote / Monochrome Editorial / Noir Editorial / Cyan Terminal / Copper Forge / Moss Observatory / Silver Fog）。色・書体の声・既定の光の文法と，書体の埋め込み手順 | Phase 3 / Phase 4 |
| `templates/deck-template.html` | 単一HTMLスターターテンプレート。**基盤CSSとコントローラーを正本の完全コピーとして内包済み**（マーカー内は手で編集しない） | Phase 4 |
| `templates/spotlight-controller.js` | **コントローラーの正本**（唯一の実装）。ステップ連動スポットライト・アジェンダ・スライド番号・動画・編集・クリーン保存 | Phase 4（テンプレートに内包済み） |
| `examples/fluorite-spotlight-demo.html` | 動作確認用フルデモデッキ | 構造・演出の基準確認時 |
| `scripts/validate-deck.py` | HTMLデッキの自動検証（12項目）と，テンプレート／デモの正本コピーの同期確認（`--sync-check` / `--sync-fix`） | Phase 5（納品前の必須検証） |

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
6. **カラーテーマ**（10種。未指定時は成果報告プリセット＝`fluorite-ice` を基準に，**3案のプレビューで選んでもらう**。`spotlight-presets.md` §6）

---

### Phase 2: ストーリー設計 & スポットライト設計

`references/spotlight-engine.md`、`references/slide-archetypes.md`、`references/motion-choreography.md` を参照し、全スライドの設計図（アウトライン＋スポットライト割り当て表）を固める。

1. **アーキタイプ選定**: 各スライドの役割に応じて `references/slide-archetypes.md`（1〜10）と `references/slide-archetypes-2.md`（11〜22）の計22種から最適な型を選ぶ。**言葉・構造・物の3系統を交互に挟み**、同じ型の連続・同じ系統の4枚連続・6枚以上で4種類未満を避ける（`spotlight-presets.md` §3。検証の12項目目が警告する）。選んだプリセットの「構図の流れ」を出発点にする。
2. **進行スタイルと `data-spot-mode` の選定（スライド単位）**。`.spot-item` を置かないスライドは「時間差演出型」（1キー1枚。`.r` / `.lit` の `--d`・`--i` と `.spot-*` の自動走査で視線を導く）になる。ステップ送りが要るスライドだけ次を使う:
   - `data-spot-mode="manual"`: 発表者の `Arrow` / `Space` 操作に合わせて1ステップずつスポットライトを進める（通常のプレゼン・質疑応答の標準）。
   - `data-spot-mode="auto"`: スライド表示後に一定間隔で自動的にステップを巡回・進行する（タイトル導入、展示ループ、データ推移の自動デモ向け）。
   - `data-spot-mode="hybrid"`: 冒頭の導入演出（Step 1）だけ自動点灯し、Step 2以降は発表者の手動操作に委ねる（テンポと制御性を両立したいキーメッセージ向け）。
3. **ステップ分割ルールと視線誘導**:
   - **1スライドあたり最大 3〜5 ステップ**を厳守する（6ステップ以上になる場合はスライドを分割する）。
   - 視線は **左→右（Z型）**、**上→下（時系列・階層）**、または **全体俯瞰→核心ズーム（結論先行）** のいずれか一貫した動線に揃える。
   - 非フォーカス要素は完全に消すのではなく低輝度（例：`opacity: 0.22〜0.35`）で文脈を残し、アクティブな `data-spot-step` のみ高輝度＋`.spot-beam` で浮き上がらせる。
4. **モーション演出の配分**:
   - すべての要素を同時に動かさない。1スライドにつき主役となるモーション（`.spot-sweep`, `.spot-scan`, `.spot-ebb`, `.spot-drift`, `.mv`, `.fly`, `.rods`, `.melt`, `.cal`, `.tick`, `.stack` 等）は **1〜2系統まで** に絞る。

---

### Phase 3: デザインシステム確定

`references/spotlight-presets.md` と `references/spotlight-themes.md` を参照し、デッキ全体の「世界」を確定する。

1. **3案のプレビューで選んでもらう**（`spotlight-presets.md` §6）。Phase 1 のムード・聞き手・密度から、テーマと光の文法が互いに違うプリセットを3つ（安全案1・表現案2）選び、各案の**表紙1枚**の単一HTML（`previews/preview-a.html` など）を作って見せる。画面にテーマ名・「プレビュー」・要件メモを出さない。ユーザーが明示的にテーマを指定したときは、それを1案に入れて残りを周りに作る。
2. **テーマ（10種）**を確定する。色だけでなく**書体の声**と**既定の光の文法**もテーマごとに違う（一覧は `spotlight-themes.md` のクイックガイド）。
   - ゴシック系（書体は Noto Sans JP）: `fluorite-ice`（既定）/ `amber-stage` / `emerald-optical` / `crimson-keynote` / `monochrome-editorial`
   - 書体の声を変えるもの: `noir-editorial`（明朝）/ `cyan-terminal`（日本語等幅）/ `copper-forge`（極太ゴシック）/ `moss-observatory`（明朝＋ゴシック）/ `silver-fog`（細ゴシック）
3. **光の文法を決める**（`motion-choreography.md` §7）。テーマの既定を使い、1スライドに追加で足すのは1種まで。
4. **ベースキャンバス**: `#08090a` 前後の、わずかな色味を持つ深暗背景（完全な純黒 `#000` にしない）。テーマごとに黒の色味が違う。
5. **厳格なアンチパターン（禁止事項）**:
   - 汎用AIスライドにありがちな紫〜青のグラデーション背景・虹色アクセント・過剰なネオン発光（`box-shadow` の乱発）。
   - 情報を囲うだけの無意味な実線ボーダーやカード枠の乱用（必要な場合も極細ヘアライン `--hair` に留める）。
   - 長文の箇条書き（1項目は簡潔なフレーズに抑え、数値は `font-variant-numeric: tabular-nums`、日本語は `word-break: auto-phrase; line-break: strict;` を適用）。
   - 1デッキの中でテーマを混ぜる（テーマは1デッキ1つ。混ぜたいときは色と書体を別々に選ぶ）。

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
   - `data-chapter` からの上部アジェンダ，表紙以外の右下のスライド番号 `.no`（不要なら `data-no="false"`）
   - `<video>` の再生同期と，読み込めたときの `.ready` 付与（親要素）
   - 400ms JSタイマー制御の編集ホットゾーンとライブ編集（`contenteditable`），`Ctrl+S` クリーン保存
6. **単一HTMLで完結させる**:
   - 書体は，使う文字だけをサブセット化して base64 の `@font-face` で埋め込む（`spotlight-themes.md` §4.1「本番デッキの標準」）。Google Fonts のリンクは予備に留める。
   - 画像は data URI で埋め込む。動画は容量の都合で同梱ファイル参照（`videos/*.mp4`）にし，空き枠 `.hold` を置く。納品時に「HTMLと同じ場所に `videos/` を置く」と案内する。

---

### Phase 5: 検証 & 納品

生成した単一HTMLファイルに対して、必ず自動検証と納品案内を行う。

1. **自動検証スクリプトの実行**:
   ```bash
   python3 scripts/validate-deck.py <出力HTMLファイルパス>
   ```
   - 1920×1080 固定ステージ定義、`display: none` 非使用、`prefers-reduced-motion` / `@media print` 対応、`data-spot-step` 連番整合、単一HTML完結（外部書体・外部素材は WARN）、JS 400ms ホットゾーン、`.is-active` の付与整合、`-clamp()` 等の禁止構文、構図のリズム（同じ型・同じ系統の連続、型の種類の少なさは WARN）の 12 項目に FAIL が無いことを確認する。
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
- [ ] テーマが1デッキ1つで、書体（テーマの書体の声）が埋め込み済みか。3案のプレビューでユーザーが選んだ世界になっているか
