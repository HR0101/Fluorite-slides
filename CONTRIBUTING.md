# Fluorite Slides へのコントリビュートガイド

Fluorite Slides の拡張・改善・バグ修正に参加する際の手順と品質ルールをまとめます。

---

## 1. リポジトリの正本ルール（最重要）

本リポジトリでは、基盤 CSS とスポットライト制御 JS の**唯一の正本**を次の 2 ファイルに集約しています。

- 基盤 CSS 正本: `references/viewport-base.css`
- コントローラー JS 正本: `templates/spotlight-controller.js`

`templates/deck-template.html` および `examples/*.html` には、マーカーコメント（`▼ … の完全コピー ▼` ～ `▲ … ここまで ▲`）の内側へこれらが完全コピーとして内包されています。

**HTML 内のマーカー箇所を手で直接編集しないでください。** 正本を編集したあと、次のコマンドで全コピーを一括同期します。

```bash
python3 scripts/validate-deck.py --sync-fix templates/deck-template.html examples/*.html
python3 scripts/validate-deck.py --sync-check templates/deck-template.html examples/*.html
```

---

## 2. 機能拡張のレシピ

### 2.1 新しいテーマを追加する
1. `references/design-guidelines.md` §4.2 の WCAG AAA 基準（`--ink` / `--mute` / `--beam-accent` いずれも対 `--slide-bg` で 7:1 以上）を算出して確認する。
2. `references/spotlight-themes.md` にトークン定義・用途・WCAG コントラスト表の行を追加する。
3. `references/spotlight-presets.md` の対応プリセット・一覧表へ反映する。

### 2.2 新しいアーキタイプ（スライド構図）を追加する
1. `references/design-guidelines.md` の全ルール（セーフエリア・安全収容サイズ・トークン参照・`@media print` / `prefers-reduced-motion`）を満たす HTML と専用 CSS を設計する。
2. 該当カタログ（`references/slide-archetypes-3.md` または `references/numeric-visuals-and-pierce.md`）へ追記する。
3. `scripts/validate-deck.py` の `ARCH_FAMILY` へ新しいクラス名（`arch-*`）と系統（`words` / `structure` / `things`）を登録する。
4. デモまたはショーケース HTML で実動作させ、`validate-deck.py` と `visual-check.py` の両方を PASS させる。

### 2.3 新しいモーション・ビーム・切替を追加する
1. エンジン共通機能は `references/viewport-base.css`（正本）と `templates/spotlight-controller.js`（正本）に追加し、必ず `--sync-fix` で全テンプレート・デモへ反映する。
2. 個別スライドで使う CSS パターンは `references/motion-choreography.md` にまとめ、`@media print` と `prefers-reduced-motion` のフォールバックを必ず書く。
3. `templates/spotlight-controller.js` に公開関数や計算ロジックを足した場合は、`tests/test_controller.mjs` に単体テストを追加する。

---

## 3. リポジトリ規約

- **絵文字（Emoji）禁止**: コミットメッセージ・Markdown・HTML・CSS・JS・Python のいずれにも絵文字を入れないでください（CI の共通チェック `enable-no-emoji` が監視しています）。
- **個人環境パスの混入禁止**: `/Users/...` や `/home/...` などのローカル絶対パスをドキュメント・スクリプトへ直書きしないでください。
- **ゼロ依存原則の維持**: 生成されるプレゼン HTML は外部 JS/CSS フレームワークに依存せず単一ファイルで完結すること。また `scripts/validate-deck.py` と `scripts/visual-check.py` の通常チェックは Python 3 標準ライブラリのみで動く状態を維持します（`python-pptx` は `export-pptx.py` 実行時のみ、Pillow は `--sheet` 生成時のみ任意依存）。
- **CSS 関数の直接マイナス否定禁止**: `-clamp(...)` / `-min(...)` / `-max(...)` / `-var(...)` は使わず `calc(-1 * ...)` で書きます。

---

## 4. Pull Request 提出前の必須チェック

ローカルで次のコマンドをすべて実行し、グリーンであることを確認してから PR を作成してください。

```bash
# 1. 全デッキの静的検証（13 項目）
python3 -I scripts/validate-deck.py templates/deck-template.html examples/*.html

# 2. 正本と内包コピーの同期検証
python3 -I scripts/validate-deck.py --sync-check templates/deck-template.html examples/*.html

# 3. スクリプト構文チェック
python3 -m py_compile scripts/validate-deck.py scripts/visual-check.py scripts/export-pptx.py

# 4. コントローラー JS 単体テスト（Node.js 標準テストランナー）
node --test tests/test_controller.mjs

# 5. Python 単体テスト（validate / export / visual-check 異常系含む）
python3 -m unittest discover -s tests -v

# 6. Headless Chrome による全デッキ実レンダリング視覚検査（はみ出し・重なり・リング干渉 0 件）
python3 scripts/visual-check.py templates/deck-template.html examples/*.html
```

---

## 5. コミット・PR の目安

- 変更は機能単位（基盤 CSS/JS・テーマ/プリセット・アーキタイプ・ツール/テスト・ドキュメント）でわかりやすく分割してください。
- 新しい構図や視覚表現を追加する PR には、`python3 scripts/visual-check.py <deck.html> --sheet preview.png` で生成した確認画像を PR 本文に添えるとレビューがスムーズです。
