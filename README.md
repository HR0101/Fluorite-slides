# fluorite-slides

1920×1080 固定ステージと同一スライド内の順次スポットライトを備えた、単一 HTML 完結のプレゼンテーション生成スキル（Claude Code 対応）です。

## 特徴

- **1920×1080 固定ステージ**: `.deck-viewport` / `.deck-stage` による厳密な 16:9 レイアウトを自動スケーリングし、画面サイズやプロジェクター解像度に依存せず崩れない表示を維持します。
- **同一スライド順次スポットライト**: `.spot-item` と `data-spot-step`（単一番号・カンマ区切り・`N+` 形式）により、スライドを切り替えずに視線と説明の焦点を段階的に誘導します。
- **時間差演出型にも対応**: `.spot-item` を置かないスライドは1キー1枚で進み、`.r` / `.lit` の遅延と自動走査の光（`.spot-sweep` など）が時間で順に視線を導きます（成果報告・展示向け）。両方式を同じデッキに混在できます。
- **ワンパターンにならない 4 つの軸**: 黒背景と光という世界観は固定したまま、①テーマ10種（色だけでなく書体の声を変える：ゴシック・明朝・日本語等幅・極太・細字）、②光の文法6種（点光・縁光・斜光・地平光・走査光・軌道光）、③構図22種（言葉・構造・物の3系統）、④密度（話す用／読む用）を組み合わせます。組み合わせ済みの10プリセットと、3案のプレビューで選ぶ流れは `references/spotlight-presets.md` にあります。
- **光と動きの演出**: CSS 変数とキーフレームによる明暗の導線・段階的トランジションを備え、`prefers-reduced-motion` や `@media print` にも対応します。
- **単一 HTML 完結**: 外部 JS ライブラリに依存せず、1 つの `.html` ファイルだけで発表・共有・印刷・ライブ編集まで完結します。書体は使う文字だけをサブセット化して埋め込み、ネットの無い会場でも崩れません（手順は `references/spotlight-themes.md` §4.1）。

## Claude Code への導入

### 方法 1: グローバル導入（全プロジェクトで利用）

`~/.claude/skills/fluorite-slides/` にシンボリックリンクを作成するか、ディレクトリをコピーします。

```bash
# シンボリックリンク（推奨: リポジトリ更新がそのまま反映されます）
mkdir -p ~/.claude/skills
ln -s /Users/Rhara/Projects/Fluorite-slides ~/.claude/skills/fluorite-slides

# またはコピーして配置
mkdir -p ~/.claude/skills
cp -R /Users/Rhara/Projects/Fluorite-slides ~/.claude/skills/fluorite-slides
```

### 方法 2: プロジェクト単位での導入

対象リポジトリ内の `.claude/skills/fluorite-slides/` に配置します。

```bash
mkdir -p .claude/skills
cp -R /Users/Rhara/Projects/Fluorite-slides .claude/skills/fluorite-slides
# シンボリックリンクにする場合:
# ln -s /Users/Rhara/Projects/Fluorite-slides .claude/skills/fluorite-slides
```

## 使い方

Claude Code 上でスライド作成を依頼すると、スキルが自動的に参照されます。

```text
fluorite-slides を使って、新機能リリース報告のスライドを 8 枚構成で作ってください。
```

生成後は付属の検証スクリプトで不変条件をチェックし、ブラウザで開いて発表します。

## ディレクトリ構成

```text
Fluorite-slides/
├── SKILL.md                  # スキル本体（設計原則・ワークフロー・スポットライト契約）
├── README.md                 # 本ドキュメント
├── scripts/
│   └── validate-deck.py      # 生成HTMLの自動検証（12項目）と正本コピーの同期確認（Python 3 標準ライブラリのみ）
├── references/               # 正本・参照資料
│   ├── viewport-base.css     #   基盤CSSの正本
│   ├── spotlight-engine.md   #   スポットライトエンジン仕様
│   ├── motion-choreography.md#   光と動きのCSSパターン集
│   ├── slide-archetypes.md   #   スライド型 1〜10
│   ├── slide-archetypes-2.md #   スライド型 11〜22（宣言・引用・章扉・比較表・工程フロー・グラフ・ギャラリー・コード・関係図・指標の壁・Q&A・体制）
│   ├── spotlight-presets.md  #   10プリセット・ムードからの選び方・構図のリズム・密度・3案プレビュー
│   └── spotlight-themes.md   #   10テーマとフォント設計（書体の埋め込み手順を含む）
├── templates/
│   ├── spotlight-controller.js # コントローラーの正本（唯一の実装）
│   └── deck-template.html    #   スターター（基盤CSS・コントローラーを完全コピーで内包）
└── examples/
    └── fluorite-spotlight-demo.html # 動作確認用フルデモ（9枚）
```

### 正本と内包コピー

`references/viewport-base.css` と `templates/spotlight-controller.js` が正本です。`deck-template.html` と `fluorite-spotlight-demo.html` は、これらを完全コピーとして内包します（`▼ … の完全コピー ▼` ～ `▲ … ここまで ▲` のマーカー内）。正本を直したら、次のコマンドでコピーを更新します。

```bash
python3 scripts/validate-deck.py --sync-check templates/deck-template.html examples/fluorite-spotlight-demo.html  # 一致確認（不一致なら終了コード1）
python3 scripts/validate-deck.py --sync-fix   templates/deck-template.html examples/fluorite-spotlight-demo.html  # 正本の内容で書き戻す
```

## デモの開き方

外部ビルドやローカルサーバーは不要です。生成された HTML ファイル（またはデモ用 HTML）をそのままブラウザで開きます。

```bash
# macOS の場合
open examples/fluorite-spotlight-demo.html

# 任意の生成デッキを開く場合
open path/to/your-deck.html
```

## 検証スクリプトの実行方法

`scripts/validate-deck.py` は Python 3 標準ライブラリのみで動作し、外部パッケージのインストールは不要です。複数ファイルを一度に検証できます。

```bash
# 単一ファイルを検証
python3 scripts/validate-deck.py path/to/deck.html

# 複数ファイルを一括検証
python3 scripts/validate-deck.py deck1.html deck2.html
```

- **終了コード**: 全ファイルで `FAIL` が 0 件なら `0`（PASS）、1 件以上 `FAIL` があれば `1`（FAIL）を返します。
- **出力レベル**: 各チェック項目ごとに `PASS` / `WARN` / `FAIL` を表示します。

### 検証項目一覧

1. **1920×1080 固定ステージ構造**: `.deck-viewport`, `.deck-stage`, `#deckStage`, `1920` / `1080` の存在確認
2. **`section.slide` の存在と枚数**: スライド要素の有無と総枚数のカウント
3. **`.slide` での `display: none` 禁止**: `@media print` 外の `.slide` ルールで `display: none` を使っていないか検証
4. **スポットライト契約**: `.spot-item` + `data-spot-step` の構文（整数 / カンマ区切り / `N+`）とスライド内ステップ欠番の警告（スポット要素が無い時間差演出型は問題なし）
5. **必須コントローラー要素**: `#editToggle` と編集ホットゾーン（`#editHotzone` または `.edit-hotzone`）が必須。`#slideCounter` / `#stepCounter` / `#progressFill` は任意
6. **印刷・アクセシビリティ対応**: `@media print` と `prefers-reduced-motion` の存在確認
7. **CSS 関数の直接マイナス否定禁止**: `-clamp(`, `-min(`, `-max(` の誤用チェック（`calc(-1 * ...)` を推奨）
8. **単一HTML完結**: 外部 `<script src>` は FAIL。外部スタイルシート（Webフォント）は書体が埋め込み済みなら PASS、未埋め込みなら WARN。`<img>` / `<video>` の外部ファイル参照も WARN
9. **汎用 AI 紫グラデーション警告**: `#7c3aed`, `#a855f7` 等の汎用紫グラデーション多用に対するスタイル警告
10. **JS 400ms ホットゾーン**: `mouseenter` と 400ms の `setTimeout` による制御の確認
11. **`.is-active` の付与整合**: CSS が `.slide.is-active` / `.arch-xxx.is-active` を発火条件にしているのに JS が付与していない場合は FAIL
12. **構図のリズム**: 同じ型の連続、同じ系統（言葉・構造・物）の4枚以上の連続、6枚以上で型が4種類未満、のいずれかを WARN（`arch-*` を使わないデッキは対象外）

## 発表時のキーボード操作

| キー | 動作 |
| :--- | :--- |
| `→` / `↓` / `PageDown` / `Space` / `Enter` | 次のスポットライトステップへ進む（最終ステップなら次スライドへ。ステップの無いスライドは1キー1枚） |
| `←` / `↑` / `PageUp` / `Backspace` | 前のスポットライトステップへ戻る（先頭ステップなら前スライドへ） |
| `Shift` + `→` / `←` | ステップを飛ばして次 / 前のスライドへ直接移動 |
| `O` | 現在のスライドの全スポットを一括明転（全体表示）／通常表示へトグル |
| `Home` / `End` | 先頭スライド / 最終スライドへ移動 |
| `F` | フルスクリーン切替 |
| `R` | 現在のスライドのアニメーションを再生し直す |
| `E` | ライブ編集モードの切替（画面左上 `#editHotzone` のボタンからも切替可能） |
| `Ctrl+S` / `Cmd+S` | ライブ編集モード中の変更を単一 HTML として保存 |
| `Esc` | ライブ編集モードを終了 |
