# Fluorite Slides

1920×1080 固定ステージと同一スライド内の順次スポットライトを備えた、**単一 HTML 完結・ゼロ依存**のプレゼンテーション生成スキルです（Claude Code / Codex / Cursor / Antigravity 対応）。

> Fixed 1920x1080 dark-stage HTML presentation skill with sequential in-slide spotlight choreography, live editing, clean single-file export, and hybrid PowerPoint (.pptx) conversion.

![Fluorite Slides Hero Cover](docs/previews/hero-cover.png)

![Fluorite Slides Pattern Gallery](docs/previews/pattern-gallery.png)

---

## 特徴

- **1920×1080 固定ステージ**: `.deck-viewport` / `.deck-stage` による厳密な 16:9 キャンバスを自動スケーリング。画面サイズやプロジェクター解像度に依存せず、レイアウト崩れを構造的に防ぎます。
- **同一スライド順次スポットライト**: `.spot-item` と `data-spot-step`（単一番号・カンマ区切り・`N-M` 閉区間・`N+`）により、スライドを切り替えずに視線と説明の焦点を段階的に誘導します。
- **時間差演出型にも対応**: `.spot-item` を置かないスライドは 1 キー 1 枚で進み、リビール遅延と自動走査の光が時間で視線を導きます。手動ステップ型と時間差演出型を同じデッキに混在可能です。
- **ワンパターンにならない 6 つの設計軸**: 深暗ステージと光という一貫した世界観のまま、以下の組み合わせで多様な表現を作れます（16 プリセット・3 案プレビュー手順は `references/spotlight-presets.md`）。

| 設計軸 | 収録数 | 内容 |
| :--- | :---: | :--- |
| **深暗テーマ (`data-theme`)** | 16 種 | 基本ゴシック 5 ＋ 書体変革 5 ＋ 深色ステージ＆造形 6（全 16 種 WCAG AAA 検証済） |
| **サーフェス造形 (`data-surface`)** | 5 系統 | `optical` / `architect` / `instrument` / `editorial` / `monolith` |
| **ステージ背景質感 (`data-backdrop`)** | 7 種 | `void` / `dot-matrix` / `arch-grid` / `scanlines` / `editorial-columns` / `radial-rings` / `diagonal-hatch` |
| **スポットライトビーム (`data-spot-style`)** | 6 種 | `circle` / `frame` / `band` / `column` / `reticle` / `spotlight-cone` |
| **スライド切替 & モーション** | 7 / 8 / 13 種 | 切替 7 種（`fade`〜`focus`）、リビール 8 種、図形・データモーション 13 種、光の文法 10 種、数値カウントアップ |
| **スライド構図 (Archetypes)** | 38 種 | 言葉 7（表紙 3 系統含む）・構造 17・物 14（数値ユニット可視化 5 種・3D 画面貫通 3 形態含む） |

- **単一 HTML 完結 & ライブ編集**: 外部 JS フレームワーク不要。ブラウザだけで発表・ライブ編集（`E`）・クリーン保存（`Ctrl+S`）・印刷（`@media print`）・`prefers-reduced-motion` まで完結します。
- **HTML → PowerPoint (`.pptx`) ハイブリッド書き出し**: `scripts/export-pptx.py` により、光彩・背景・SVG を高解像度レイヤーで残しつつ、テキストを編集可能な PowerPoint テキストボックスへ変換できます。

---

## インストール（導入方法）

### 方法 1: ワンコマンド導入（推奨・マルチエージェント対応）

`npx skills` を使って Claude Code / Codex / Cursor / Antigravity 等へ一括導入できます。

```bash
npx skills add HR0101/Fluorite-slides
```

### 方法 2: `git clone` で Claude Code へグローバル導入

```bash
git clone https://github.com/HR0101/Fluorite-slides.git
cd Fluorite-slides

# シンボリックリンク（推奨: git pull の更新がそのまま反映されます）
mkdir -p ~/.claude/skills
ln -s "$(pwd)" ~/.claude/skills/fluorite-slides

# コピーして配置する場合
# cp -R "$(pwd)" ~/.claude/skills/fluorite-slides
```

### 方法 3: プロジェクト単位または他エージェントでの導入

リポジトリを clone したディレクトリから、利用中のエージェントのスキル配置先へリンク（またはコピー）します。

```bash
# Claude Code（プロジェクト単位）
mkdir -p /path/to/your-project/.claude/skills
ln -s "$(pwd)" /path/to/your-project/.claude/skills/fluorite-slides

# Codex / Open Agent Skills 規約（グローバル）
mkdir -p ~/.agents/skills
ln -s "$(pwd)" ~/.agents/skills/fluorite-slides

# Antigravity（グローバル）
mkdir -p ~/.gemini/config/skills
ln -s "$(pwd)" ~/.gemini/config/skills/fluorite-slides
```

---

## クイックスタート

### 1. スライドを生成する

エージェント上で次のように依頼すると、スキルが自動的に参照されます。

```text
fluorite-slides を使って、新機能リリース報告のスライドを 8 枚構成で作ってください。
```

### 2. デモをブラウザで開く

ビルドやローカルサーバーは不要です。HTML ファイルをそのままブラウザで開きます。

```bash
# macOS
open examples/fluorite-patterns-showcase.html
open examples/fluorite-numeric-and-pierce-showcase.html
open examples/fluorite-spotlight-demo.html

# Linux
xdg-open examples/fluorite-patterns-showcase.html
xdg-open examples/fluorite-numeric-and-pierce-showcase.html
```

---

## PowerPoint (`.pptx`) への変換

`scripts/export-pptx.py` を使うと、生成した Fluorite HTML デッキを 16:9 PowerPoint ファイルへ書き出せます。Playwright 不要で、Python 3 標準ライブラリ＋`python-pptx`＋ローカルの Chrome / Chromium で動作します。

```bash
# 初回のみ
pip install python-pptx

# 標準: ハイブリッドモード（背景・光彩・SVG は高解像度維持、テキストは編集可能ボックス）
python3 scripts/export-pptx.py examples/fluorite-patterns-showcase.html

# スポットライトの各ステップを連続スライドへ展開して書き出す
python3 scripts/export-pptx.py path/to/deck.html -o deck-steps.pptx --steps

# 見た目 100% 完全一致（画像スライド・提出やフォント差回避向け）
python3 scripts/export-pptx.py path/to/deck.html -o deck-exact.pptx --mode image

# 特定スライドだけ出力・軽量化（scale=1.5）
python3 scripts/export-pptx.py path/to/deck.html --slides 1,3-5 --scale 1.5
```

---

## 検証スクリプト・実レンダリング視覚検査・正本同期

`scripts/validate-deck.py`（13 項目の静的チェック＋正本同期）に加え、`scripts/visual-check.py` で Headless Chrome (CDP) による**実レンダリング上のはみ出し・枠切り欠き・円リング内径干渉・テキスト重なり・数値の意図しない改行**を自動検出できます。

```bash
# 静的検証（13 項目。FAIL があれば終了コード 1）
python3 scripts/validate-deck.py path/to/deck.html
python3 scripts/validate-deck.py templates/deck-template.html examples/*.html

# 実レンダリング視覚検査（はみ出し・重なり・リング干渉・数値改行を自動検出）
python3 scripts/visual-check.py path/to/deck.html
python3 scripts/visual-check.py examples/fluorite-numeric-and-pierce-showcase.html --sheet review.png

# 単体テスト（Node.js コントローラーテスト ＋ Python スクリプト＆異常系視覚テスト）
node --test tests/test_controller.mjs
python3 -m unittest discover -s tests -v

# 正本コピーの一致確認 / 一括同期
python3 scripts/validate-deck.py --sync-check templates/deck-template.html examples/*.html
python3 scripts/validate-deck.py --sync-fix   templates/deck-template.html examples/*.html
```

GitHub Actions（`.github/workflows/ci.yml`）では Push / PR ごとに静的検証・正本同期・JS/Python 単体テストに加え、**Headless Chrome + 日本語フォントによる全デッキの実レンダリング視覚検査**が自動実行されます（失敗時は赤枠付きコンタクトシートをアーティファクト保存）。

### 検証項目一覧（13 項目）

1. **1920×1080 固定ステージ構造**: `.deck-viewport`, `.deck-stage`, `#deckStage`, `1920` / `1080` の存在確認
2. **`section.slide` の存在と枚数**: スライド要素の有無と総枚数のカウント
3. **`.slide` での `display: none` 禁止**: `@media print` 外の `.slide` 切替に `display: none` を使っていないか検証
4. **スポットライト契約**: `.spot-item` + `data-spot-step` の構文（整数 / カンマ区切り / `N-M` / `N+`）とステップ欠番の検出
5. **必須コントローラー要素**: `#editToggle` と編集ホットゾーン（`#editHotzone` / `.edit-hotzone`）の確認
6. **印刷・アクセシビリティ対応**: `@media print` と `prefers-reduced-motion` の存在確認
7. **CSS 関数の直接マイナス否定禁止**: `-clamp(`, `-min(`, `-max(`, `-var(` の誤用チェック（`calc(-1 * ...)` を推奨）
8. **単一 HTML 完結**: 外部 `<script src>` は FAIL、外部 CSS / 外部メディア参照は WARN
9. **汎用 AI 紫グラデーション警告**: 汎用的な紫グラデーション多用に対する警告
10. **JS 400ms ホットゾーン**: `mouseenter` / `mouseleave` と 400ms タイマー制御の確認
11. **`.is-active` の付与整合**: CSS が `.is-active` を発火条件にしている場合の JS 側整合チェック
12. **構図のリズム**: 38 種のアーキタイプに対し、同一型の連続・同一系統の 4 枚連続・6 枚以上で 4 種類未満を警告
13. **AI っぽさ（背景グラデ・演出・ラベル・文字）**: スライド／ステージ背景のグラデーション（オーロラ・メッシュ含む）、2 色以上の色相遷移・紫〜マゼンタ系グラデーション、グラデーション文字、カード等の色付きネオン発光、過剰な `backdrop-filter: blur()`、画面に出るテーマ名・型名・番号付き英語見出し、16px 未満の文字を警告（WARN のみ。単色の深暗テーマや低不透明なスポットライトは許可）

> 「AI っぽさを消す」考え方（強調を 1 つに絞る，発光・グラデーションを使わない，画面に出す文字は実際の言葉だけ，など）は Damir Sokolovsky 氏（[@heydamir](https://x.com/heydamir)）の `unslop`（CC BY 4.0）を参考にしています．

---

## ディレクトリ構成

```text
Fluorite-slides/
├── SKILL.md                            # スキル本体（設計原則・ワークフロー・スポットライト契約）
├── README.md                           # 本ドキュメント
├── CONTRIBUTING.md                     # コントリビュートガイド（拡張手順・品質チェック・PR 規約）
├── LICENSE                             # MIT ライセンス
├── docs/
│   └── previews/                       # README 用プレビュー画像
├── scripts/
│   ├── validate-deck.py                # 生成 HTML の自動検証（13 項目）と正本同期（標準ライブラリのみ）
│   ├── visual-check.py                 # 実レンダリングはみ出し・重なり・リング干渉の自動検査（Chrome CDP）
│   └── export-pptx.py                  # HTML -> PowerPoint (.pptx) ハイブリッド変換（Chrome CDP + python-pptx）
├── tests/
│   ├── test_controller.mjs             # spotlight-controller.js 単体テスト（Node.js 標準テストランナー）
│   └── test_scripts.py                 # validate / export / visual-check（異常系含む）Python 単体テスト
├── references/                         # 正本・参照資料
│   ├── design-guidelines.md            #   単独デザイン＆品質ガイドライン（数値 7 原則・はみ出し防止 8 鉄則・WCAG 基準）
│   ├── viewport-base.css               #   基盤 CSS 正本（造形 5・背景 7・ビーム 6・切替 7・リビール 8）
│   ├── spotlight-engine.md             #   スポットライトエンジン仕様
│   ├── motion-choreography.md          #   光と動きの CSS パターン集
│   ├── slide-archetypes.md             #   スライド構図 1〜10
│   ├── slide-archetypes-2.md           #   スライド構図 11〜22
│   ├── slide-archetypes-3.md           #   スライド構図 23〜32
│   ├── numeric-visuals-and-pierce.md   #   数値ユニット可視化・3D 画面貫通カタログ（33〜38）
│   ├── spotlight-presets.md            #   16 プリセット・6 軸設計地図・3 案プレビュー手順
│   └── spotlight-themes.md             #   16 テーマ・造形 5 系統・背景 7 種・書体埋め込み手順
├── templates/
│   ├── spotlight-controller.js         # コントローラー正本（唯一の実装）
│   └── deck-template.html              # スターターテンプレート（正本を完全コピーで内包）
└── examples/
    ├── fluorite-spotlight-demo.html            # 基本路線フルデモ（9 枚）
    ├── fluorite-patterns-showcase.html         # 拡張デザイン＆モーション・ショーケース（10 枚）
    └── fluorite-numeric-and-pierce-showcase.html # 数値ストーリーテリング＆3D 画面貫通ショーケース（8 枚）
```

> **正本ルール**: `references/viewport-base.css` と `templates/spotlight-controller.js` が正本です。HTML テンプレートやデモのマーカー内（`▼ … の完全コピー ▼` ～ `▲ … ここまで ▲`）は直接編集せず、正本を更新したうえで `python3 scripts/validate-deck.py --sync-fix` で同期してください。

---

## 発表時のキーボード操作

| キー | 動作 |
| :--- | :--- |
| `→` / `↓` / `PageDown` / `Space` / `Enter` | 次のスポットライトステップへ進む（最終ステップなら次スライドへ） |
| `←` / `↑` / `PageUp` / `Backspace` | 前のスポットライトステップへ戻る（先頭ステップなら前スライドへ） |
| `Shift` + `→` / `←` | ステップを飛ばして次 / 前のスライドへ直接移動 |
| `O` | 現在のスライドの全スポットを一括明転（全体表示）／通常表示へトグル |
| `Home` / `End` | 先頭スライド / 最終スライドへ移動 |
| `F` | フルスクリーン切替 |
| `R` | 現在のスライドのアニメーション・カウントアップを再生し直す |
| `E` | ライブ編集モードの切替（画面左上ホットゾーンからも切替可能） |
| `Ctrl+S` / `Cmd+S` | ライブ編集モード中の変更を単一 HTML として保存 |
| `Esc` | ライブ編集モードを終了 |

---

## コントリビュート & ライセンス

新しいテーマ・アーキタイプ・モーション・ツールの追加手順とテスト規約は [CONTRIBUTING.md](CONTRIBUTING.md) および [references/design-guidelines.md](references/design-guidelines.md) を参照してください。

[MIT License](LICENSE)
