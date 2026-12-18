# Fluorite Spotlight Themes & Typography Guide

深暗ステージ × スポットライト演出に特化した **16 の厳選ダークテーマ**、**5 つのサーフェス造形系統（`data-surface`）**、**7 つの背景質感（`data-backdrop`）**、および 1920×1080 固定ステージ向け日本語・英語タイポグラフィ設計ガイド。
すべてのテーマは `viewport-base.css` の `:root` トークンを上書きする `[data-theme="..."]` CSS ブロックとして、そのままコピー＆ペーストして利用できる。

---

## 1. 光学カラー設計の原則（Anti-Slop ルール）

Fluorite の視覚設計は「暗闇のステージに物理的な光線を当てる」光学モデルに基づく。いわゆる AI 生成スライドに頻出する汎用デザイン（AI Slop）を徹底的に排除する。

### 禁止事項（DO NOT USE）
- **グラデーション背景・オーロラ／メッシュ背景**: スライドやステージ全体（`body` / `.deck-stage` / `.slide`）への `linear-gradient` / `conic-gradient`、および多色・高不透明度の `radial-gradient` カラーウォッシュ。背景は単色の深暗色とし、光はスポットライト（`.spot-beam` / `.light-*`）の弱い単色減衰だけに留める。
- **2 色以上の色相遷移グラデーション・グラデーション文字**: `#6366f1`、`#8b5cf6`、`#a855f7`、`#ec4899` などの紫〜マゼンタ系や、青→紫・シアン→ピンク等の多色グラデーション、および `background-clip: text` によるグラデーション文字。塗りは単色または同色の透明度減衰にする。
- **過度なグラスモーフィズムと色付きネオン発光**: 強すぎる `backdrop-filter: blur()` や、カード・グラフ・パネル外周を囲む派手な有彩色 `box-shadow` / `drop-shadow` ネオン発光。
- **既定での装飾背景の乱用**: 方眼・ドット・走査線など（`data-backdrop`）は既定 `void` とし、ユーザーが明示的に求めた場合のみ使用する。
- **多色アクセントの同時使用**: 1 枚のスライド内で複数の有彩色アクセントを競合させない。光の色相はテーマの単一光源（`--spot-rgb`）＋要所の光軸（`--beam-accent`）の最大 2 系統までに抑える。
- **CSS 負値関数の無括弧記述**: `-clamp(...)` や `-var(...)` はブラウザで無効化されるため、負値を使う場合は必ず `calc(-1 * ...)` でラップする。

### 推奨する光学表現
- **単色の深暗背景（微細な色温度差は許容）**: `#050505`〜`#0e0f10`（無彩色・濃紺・深緑・深臙脂・墨黒など単色フラット）の帯域で光源色と同系統の極微細な色温度を与え、グラデーションを敷かずに黒浮きと不自然な分離を防ぐ。
- **上辺ヘアラインの反射光**: サーフェス（`--surface`）はベタ塗りの枠線ではなく、上辺の細いハイライト（`0 -1px 0 0 rgba(255, 255, 255, 0.35)` 〜 `0.65`）と上端からの弱い放射グラデーションで「上から光が当たっている質感」を表現する。
- **明転と暗転の落差で視線を誘導する**: 枠線や背景色で強調する代わりに、非フォーカス要素を `--dim-opacity: 0.14` に落とし、フォーカス要素だけを `opacity: 1` とスポットライトで浮かび上がらせる。

---

## 2. 共通 CSS トークン契約（`viewport-base.css` 連携）

各テーマは `<html data-theme="...">` または `<body data-theme="...">`、あるいは個別 `.slide[data-theme="..."]` に指定することで `viewport-base.css` の `:root` 変数を安全に上書きする。

| トークン | 役割 | 設計基準 |
| :--- | :--- | :--- |
| `--bg-void` | ステージ外周（レターボックス余白）の背景色 | `--slide-bg` より一段暗く、ステージ境界を自然に沈める |
| `--slide-bg` | 1920×1080 ステージ本体の背景色 | 輝度 0.5% 以下の極暗背景（`#050505`〜`#0a0708`） |
| `--ink` | 主要テキスト・見出し色（明転時） | `--slide-bg` に対して WCAG コントラスト比 **18:1 以上** |
| `--mute` | 補足テキスト・ラベル・軸目盛り色 | `--slide-bg` に対して WCAG AAA（**7:1 以上**）を確保 |
| `--dim-opacity` | 暗転（非フォーカス）要素の不透明度 | 原則 `0.14`（背景合成後コントラスト比約 `1.36:1`〜`1.40:1`） |
| `--hair` | 1px 罫線・区切り線・カード枠線 | 視界を邪魔しない極低不透明度（約 `0.11`〜`0.14`） |
| `--surface` | カード・ウィンドウプレート・コード領域の面色 | `--slide-bg` よりわずかに明るい暗面（`+5`〜`+10` 明度差） |
| `--spot-rgb` | スポットライト光源の RGB カンマ区切り値 | `rgba(var(--spot-rgb), alpha)` で任意の強度を生成 |
| `--spot-core` | スポットライト中心部の発光色（強） | 光源直下・フォーカス中心のハイライト（alpha `0.24`〜`0.30`） |
| `--spot-mid` | スポットライト中間減衰域の発光色（中） | 放射 45%〜50% 付近の柔らかい広がり（alpha `0.11`〜`0.16`） |
| `--spot-edge` | スポットライト外縁部の余光色（弱） | 背景へ溶け込む直前の微光（alpha `0.04`〜`0.06`） |
| `--beam-accent` | 要所の光軸・重要 KPI・アクティブ指標のアクセント色 | 1 スライドあたり面積比 5% 未満の要所のみに限定使用 |

### スポットライト描画の基本パターン

```css
.spotlight-backdrop {
  background:
    radial-gradient(
      closest-side,
      var(--spot-core) 0%,
      var(--spot-mid) 45%,
      var(--spot-edge) 75%,
      transparent 100%
    );
}

.stage-surface {
  background:
    radial-gradient(
      120% 80% at 50% 0%,
      var(--spot-edge) 0%,
      transparent 65%
    ),
    var(--surface);
  border: 1px solid var(--hair);
  box-shadow: 0 -1px 0 0 rgba(var(--spot-rgb), 0.35);
}

.lit {
  opacity: var(--dim-opacity);
  transition: opacity 480ms cubic-bezier(0.22, 1, 0.36, 1);
}

.lit.visible,
.lit.is-active {
  opacity: 1;
}
```

---

## 3. 厳選 16 ダークテーマ定義

テーマは「色」だけでなく，**書体の声・既定の光の文法・サーフェス造形（`data-surface`）・背景質感（`data-backdrop`）**の組み合わせで選ぶ（選び方は `spotlight-presets.md`）．テーマ 1〜5 は書体が Noto Sans JP（ゴシック）で共通，6〜10 は書体の声そのものを変え，**11〜16 は濃紺・深臙脂・スレート・深海ティール・墨金・グラファイトの深色ステージと造形・背景質感まで含めて世界観を切り替える**．各テーマは `--glow-cool`（縁光・光のたまりの色）・`--glow-gold`（強調の 1 色）・`--glow-gold-soft` も持ち，アーキタイプの金色や縁光がテーマに追従する．

### Theme 1: Fluorite Ice（デフォルト・`fluorite-ice`）

Linear 風の極限ミニマル設計。`#08090a` の漆黒に光学アイスホワイト（`223, 232, 255`）の冷徹なスポットライトを落とし、最重要の光軸やハイライト数値のみ `#ffd23f` で一点突破する。迷った場合はまず本テーマを採用する。

- **適した用途**: プロダクト紹介、技術アーキテクチャ解説、四半期成果報告、汎用ビジネスプレゼン
- **光軸運用**: 通常はアイスホワイト光のみで完結させ、`--beam-accent`（`#ffd23f`）は 1 スライドにつき 1 箇所の決定的指標・矢印・現在地マーカーに限定する。

```css
:root,
[data-theme="fluorite-ice"] {
  --bg-void: #040506;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #0f1013;
  --spot-rgb: 223, 232, 255;
  --spot-core: rgba(223, 232, 255, 0.28);
  --spot-mid: rgba(223, 232, 255, 0.14);
  --spot-edge: rgba(223, 232, 255, 0.05);
  --beam-accent: #ffd23f;
  --glow-cool: #cfdcff;
  --glow-gold: #ffd23f;
  --glow-gold-soft: #ffe48f;
}
```

---

### Theme 2: Amber Stage（`amber-stage`）

`#090807` の深炭背景に、劇場のタングステン灯を思わせる温かみのあるアンバー光（`255, 210, 125`）を照射するテーマ。冷たすぎない上質な重厚感があり、意思決定層向けの報告や空間・クラフト系の発表に最適。

- **適した用途**: エグゼクティブ報告、経営会議、建築・空間デザイン、ブランドストーリー、デザインレビュー
- **光軸運用**: 光源自体に十分な色温度があるため、`--beam-accent`（`#ffb94d`）はタイムラインの節目や重要結論の下線・ラベルなど静かな強調に留める。

```css
[data-theme="amber-stage"] {
  --bg-void: #050404;
  --slide-bg: #090807;
  --ink: #faf6f0;
  --mute: #a89f93;
  --dim-opacity: 0.14;
  --hair: rgba(255, 236, 204, 0.12);
  --surface: #13110e;
  --spot-rgb: 255, 210, 125;
  --spot-core: rgba(255, 210, 125, 0.26);
  --spot-mid: rgba(255, 210, 125, 0.13);
  --spot-edge: rgba(255, 210, 125, 0.05);
  --beam-accent: #ffb94d;
  --glow-cool: #ffe2b0;
  --glow-gold: #ffb94d;
  --glow-gold-soft: #ffd08a;
}
```

---

### Theme 3: Emerald Optical（`emerald-optical`）

`#060a09` の極暗フォレストブラックに、精密光学機器のレーザーやオシロスコープを連想させるエメラルド光（`110, 235, 190`）を組み合わせたテーマ。高い可読性と分析的なシャープさを両立する。

- **適した用途**: ソフトウェアエンジニアリング、インフラ／SRE、セキュリティ監査、データ分析・ベンチマーク発表
- **光軸運用**: コードブロックのアクティブ行、スループット改善幅、正常系・通過ゲートの指標に `--beam-accent`（`#4ce0a8`）を充てる。

```css
[data-theme="emerald-optical"] {
  --bg-void: #030605;
  --slide-bg: #060a09;
  --ink: #f2faf7;
  --mute: #8fa8a0;
  --dim-opacity: 0.14;
  --hair: rgba(180, 245, 220, 0.12);
  --surface: #0b1210;
  --spot-rgb: 110, 235, 190;
  --spot-core: rgba(110, 235, 190, 0.24);
  --spot-mid: rgba(110, 235, 190, 0.12);
  --spot-edge: rgba(110, 235, 190, 0.045);
  --beam-accent: #4ce0a8;
  --glow-cool: #c4f5e2;
  --glow-gold: #4ce0a8;
  --glow-gold-soft: #9af0cf;
}
```

---

### Theme 4: Crimson Keynote（`crimson-keynote`）

`#0a0708` の深黒に、彩度を抑えたディープレッド／コーラル光（`255, 115, 130`）と高コントラストな白文字を組み合わせたキーノート向けテーマ。緊張感と推進力を出しつつ、警告色のような刺々しさを避けている。

- **適した用途**: プロダクトローンチ、スタートアップピッチ、課題提起・変革提案、重要マイルストーン発表
- **光軸運用**: 課題のボトルネック、転換点となる数値、CTA（行動喚起）のフォーカスリングに `--beam-accent`（`#ff6476`）をピンポイントで使用する。

```css
[data-theme="crimson-keynote"] {
  --bg-void: #050304;
  --slide-bg: #0a0708;
  --ink: #faf5f6;
  --mute: #a8969a;
  --dim-opacity: 0.14;
  --hair: rgba(255, 210, 216, 0.12);
  --surface: #140e10;
  --spot-rgb: 255, 115, 130;
  --spot-core: rgba(255, 115, 130, 0.25);
  --spot-mid: rgba(255, 115, 130, 0.12);
  --spot-edge: rgba(255, 115, 130, 0.045);
  --beam-accent: #ff6476;
  --glow-cool: #ffd0d6;
  --glow-gold: #ff6476;
  --glow-gold-soft: #ff9aa6;
}
```

---

### Theme 5: Monochrome Editorial（`monochrome-editorial`）

`#050505` の無彩色ブラックに純白光（`255, 255, 255`）のみを用いるストイックな設計。色相ノイズを完全にゼロにすることで、数式・図版・写真・引用文そのものの輪郭とコントラストを際立たせる。

- **適した用途**: 論文発表、ゼミ輪講、数理・理論解説、写真／映像ポートフォリオ、タイポグラフィ主体の発表
- **光軸運用**: `--beam-accent` も純白（`#ffffff`）とし、強調は色相ではなく「輝度差・ウェイト差・余白・暗転（`--dim-opacity: 0.14`）」のみで制御する。

```css
[data-theme="monochrome-editorial"] {
  --bg-void: #000000;
  --slide-bg: #050505;
  --ink: #fafafa;
  --mute: #9c9c9c;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.13);
  --surface: #0e0e0e;
  --spot-rgb: 255, 255, 255;
  --spot-core: rgba(255, 255, 255, 0.24);
  --spot-mid: rgba(255, 255, 255, 0.11);
  --spot-edge: rgba(255, 255, 255, 0.04);
  --beam-accent: #ffffff;
  --glow-cool: #ffffff;
  --glow-gold: #ffffff;
  --glow-gold-soft: #e6e6e6;
}
```

### Theme 6: Noir Editorial（`noir-editorial`）

温かみのある黒（`#0b0a09`）に，紙の白に近い暖色の光（`240, 228, 208`）を斜めから当てる．明朝体の大きな文字が主役で，雑誌・展覧会の図録のような静けさと重みを出す．

- **適した用途**: 講演・ブランドストーリー・研究の物語・写真や展示の紹介・引用中心の発表
- **書体の声**: 明朝（Shippori Mincho）．見出し 700，本文 400．
- **既定の光の文法**: 斜光（`.light-dawn` / `.spot-sweep`）＋縁光
- **得意な構図**: 11 宣言 / 12 引用 / 13 章扉 / 17 ギャラリー / 2 目次
- **光軸運用**: `--beam-accent`（`#d6b46a`）は下線・出典・章番号のように「言葉に付く印」にだけ使い，面には使わない．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: Shippori Mincho Bold（700）／本文: Shippori Mincho Regular（400）．`ofl/shipporimincho/`

```css
[data-theme="noir-editorial"] {
  --bg-void: #050403;
  --slide-bg: #0b0a09;
  --ink: #f4efe6;
  --mute: #a39b8e;
  --dim-opacity: 0.14;
  --hair: rgba(244, 239, 230, 0.12);
  --surface: #141210;
  --spot-rgb: 240, 228, 208;
  --spot-core: rgba(240, 228, 208, 0.26);
  --spot-mid: rgba(240, 228, 208, 0.13);
  --spot-edge: rgba(240, 228, 208, 0.05);
  --beam-accent: #d6b46a;
  --glow-cool: #f1e6d0;
  --glow-gold: #d6b46a;
  --glow-gold-soft: #e8cf9b;
  --font-display: 'Deck Display', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
}
```

---

### Theme 7: Cyan Terminal（`cyan-terminal`）

青みを帯びた黒（`#060a0c`）に，冷たいシアン白の光（`120, 222, 255`）が走査線のように通るテーマ．等幅の日本語書体で，端末・ログ・仕様書の質感に寄せる．発光は抑え，線と余白で見せる．

- **適した用途**: 開発者向け発表・障害報告・ハッカソン・データ基盤・手順書
- **書体の声**: 日本語等幅（M PLUS 1 Code）．見出し 700，本文 400．
- **既定の光の文法**: 走査光（`.spot-scan` / レール上の光の粒）＋点光
- **得意な構図**: 15 工程フロー / 18 コード / 16 グラフ / 20 指標の壁 / 4 統合
- **光軸運用**: `--beam-accent`（`#6be4ff`）は現在地・実行中の行・合格の印に限定する．警告の金色は別トークン（`--glow-gold`）にせず，このテーマでは同じシアンに統一する．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し・本文とも M PLUS 1 Code（可変．重みは `"100 700"` を渡して 1 つの `@font-face` で賄う）．`ofl/mplus1code/`

```css
[data-theme="cyan-terminal"] {
  --bg-void: #030506;
  --slide-bg: #060a0c;
  --ink: #eaf6f8;
  --mute: #86a0a6;
  --dim-opacity: 0.14;
  --hair: rgba(150, 230, 255, 0.14);
  --surface: #0b1215;
  --spot-rgb: 120, 222, 255;
  --spot-core: rgba(120, 222, 255, 0.26);
  --spot-mid: rgba(120, 222, 255, 0.13);
  --spot-edge: rgba(120, 222, 255, 0.05);
  --beam-accent: #6be4ff;
  --glow-cool: #c8f1ff;
  --glow-gold: #6be4ff;
  --glow-gold-soft: #a5ecff;
  --font-display: 'Deck Display', 'M PLUS 1 Code', ui-monospace, 'SFMono-Regular', monospace;
  --font-body: 'Deck Body', 'M PLUS 1 Code', ui-monospace, 'SFMono-Regular', monospace;
}
```

---

### Theme 8: Copper Forge（`copper-forge`）

煤けた黒（`#0a0807`）に，熱した銅のような橙の光（`255, 160, 100`）を縁に当てるテーマ．極太のゴシックと大きな数字で，力強さと実績を押し出す．

- **適した用途**: 製造・ハードウェア・スタートアップのピッチ・実績報告・採用説明
- **書体の声**: 極太ゴシック（Zen Kaku Gothic New）．見出し 900，本文 500．
- **既定の光の文法**: 縁光（`.lg-rim`）＋柱光（`.lg-column`）
- **得意な構図**: 20 指標の壁 / 3 3カラム / 7 KPI / 14 比較表 / 22 体制
- **光軸運用**: `--beam-accent`（`#ff8a4c`）は最重要の 1 数値か 1 語にだけ使う．面積を取らない．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: Zen Kaku Gothic New Black（900）／本文: Zen Kaku Gothic New Medium（500）．`ofl/zenkakugothicnew/`

```css
[data-theme="copper-forge"] {
  --bg-void: #050303;
  --slide-bg: #0a0807;
  --ink: #f6eee8;
  --mute: #a8978b;
  --dim-opacity: 0.14;
  --hair: rgba(255, 230, 210, 0.12);
  --surface: #14100d;
  --spot-rgb: 255, 160, 100;
  --spot-core: rgba(255, 160, 100, 0.26);
  --spot-mid: rgba(255, 160, 100, 0.13);
  --spot-edge: rgba(255, 160, 100, 0.05);
  --beam-accent: #ff8a4c;
  --glow-cool: #ffd9bd;
  --glow-gold: #ff8a4c;
  --glow-gold-soft: #ffb48a;
  --font-display: 'Deck Display', 'Zen Kaku Gothic New', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'Zen Kaku Gothic New', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 9: Moss Observatory（`moss-observatory`）

深い緑がかった黒（`#070a08`）に，苔と若葉のような黄緑の光（`196, 226, 140`）が軌道を描くテーマ．細い明朝の見出しと軽いゴシックの本文で，天文台や標本室のような観測の静けさを出す．

- **適した用途**: 研究発表・自然科学・サステナビリティ報告・観測データ・教育
- **書体の声**: 明朝＋ゴシック（Noto Serif JP 見出し，Noto Sans JP 本文）．
- **既定の光の文法**: 軌道光（`.lg-orbit`）＋点光
- **得意な構図**: 19 関係図 / 5 比較 / 16 グラフ / 12 引用 / 6 積層
- **光軸運用**: `--beam-accent`（`#c8e07a`）は観測点・現在の値・凡例の強調に限る．エメラルド（Theme 3）より黄みが強く，青みを混ぜない．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: Noto Serif JP（可変．重み `"200 900"`）／本文: Noto Sans JP（可変．重み `"100 900"`）．`ofl/notoserifjp/` `ofl/notosansjp/`

```css
[data-theme="moss-observatory"] {
  --bg-void: #030504;
  --slide-bg: #070a08;
  --ink: #eef3ea;
  --mute: #94a08f;
  --dim-opacity: 0.14;
  --hair: rgba(210, 235, 170, 0.13);
  --surface: #0d120e;
  --spot-rgb: 196, 226, 140;
  --spot-core: rgba(196, 226, 140, 0.26);
  --spot-mid: rgba(196, 226, 140, 0.13);
  --spot-edge: rgba(196, 226, 140, 0.05);
  --beam-accent: #c8e07a;
  --glow-cool: #e2f0bf;
  --glow-gold: #c8e07a;
  --glow-gold-soft: #dcee9f;
  --font-display: 'Deck Display', 'Noto Serif JP', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Noto Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 10: Silver Fog（`silver-fog`）

ほとんど無彩色の黒（`#090a0c`）に，霧のような銀白の光（`200, 208, 222`）を低い位置に広げるテーマ．細いゴシックと大きな余白で，金融・建築・公的機関のような落ち着いた場にも使える．金色は使わない．

- **適した用途**: 建築・デザインのレビュー・金融／公的機関の報告・取締役会・正式な場の発表
- **書体の声**: 細ゴシック（IBM Plex Sans JP）．見出し 200，本文 400．
- **既定の光の文法**: 地平光（`.light-horizon`）＋縁光
- **得意な構図**: 13 章扉 / 1 表紙 / 10 結び / 11 宣言 / 2 目次 / 14 比較表
- **光軸運用**: 強調色を持たない（`--beam-accent` は光の色と同じ銀白）．強調は太さ・大きさ・余白だけで行う．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: IBM Plex Sans JP ExtraLight（200）／本文: IBM Plex Sans JP Regular（400）．`ofl/ibmplexsansjp/`

```css
[data-theme="silver-fog"] {
  --bg-void: #040506;
  --slide-bg: #090a0c;
  --ink: #eceef2;
  --mute: #9aa1ad;
  --dim-opacity: 0.14;
  --hair: rgba(210, 218, 232, 0.12);
  --surface: #101216;
  --spot-rgb: 200, 208, 222;
  --spot-core: rgba(200, 208, 222, 0.26);
  --spot-mid: rgba(200, 208, 222, 0.13);
  --spot-edge: rgba(200, 208, 222, 0.05);
  --beam-accent: #e9eef7;
  --glow-cool: #dfe5f0;
  --glow-gold: #e9eef7;
  --glow-gold-soft: #cbd3e0;
  --font-display: 'Deck Display', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 11: Cobalt Blueprint（`cobalt-blueprint`）

深いミッドナイトネイビー（`#060b14`）の建築設計図ステージに、製図を思わせる冷徹な青白光（`150, 200, 255`）と鋭角の照準レティクルを重ねるテーマ。建築・インフラ・ハードウェア仕様・システム構成の設計書感を極限まで高める。

- **適した用途**: システム設計、建築・空間計画、インフラ構成図、ハードウェア仕様、技術提案書
- **書体の声**: 幾何学ゴシック＋等幅（IBM Plex Sans JP 600 / 400 + JetBrains Mono）
- **既定の造形・背景・ビーム**: `data-surface="architect"` / `data-backdrop="arch-grid"` / `data-spot-style="reticle"`
- **既定の光の文法**: 照準光（`reticle`）＋走査光（`.spot-scan`）
- **得意な構図**: 23 エディトリアル表紙 / 26 2×2象限 / 30 因果ツリー / 6 3D積層 / 15 工程フロー
- **光軸運用**: `--beam-accent`（`#7cc4ff`）は四隅照準ブラケット・主要パス・選択ノードのみに使用し、面塗りには使わない。
- **埋め込む書体**: IBM Plex Sans JP SemiBold（600）・Regular（400）。`ofl/ibmplexsansjp/`

```css
[data-theme="cobalt-blueprint"] {
  --bg-void: #03060b;
  --slide-bg: #060b14;
  --ink: #eef4fc;
  --mute: #8ea3bf;
  --dim-opacity: 0.14;
  --hair: rgba(150, 200, 255, 0.16);
  --surface: #0b1424;
  --spot-rgb: 150, 200, 255;
  --spot-core: rgba(150, 200, 255, 0.24);
  --spot-mid: rgba(150, 200, 255, 0.11);
  --spot-edge: rgba(150, 200, 255, 0.05);
  --beam-accent: #7cc4ff;
  --glow-cool: #b8dcff;
  --glow-gold: #7cc4ff;
  --glow-gold-soft: #b2dcff;
  --font-display: 'Deck Display', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 12: Burgundy Salon（`burgundy-salon`）

極暗の深臙脂・ボルドー（`#0d0608`）を劇場の幕に見立て、シャンパンローズの白光（`248, 218, 210`）と抑えたシャンパンゴールド（`#e8c488`）を上から落とすテーマ。枠やカードを使わず、明朝体の組版と垂直ガイドラインだけで気品と物語性を表現する。

- **適した用途**: 経営ビジョン、ブランド発表、文化・芸術・ラグジュアリー、記念講演、周年振り返り
- **書体の声**: 端正な明朝（Shippori Mincho 600 / 400）
- **既定の造形・背景・ビーム**: `data-surface="editorial"` / `data-backdrop="editorial-columns"` / `data-spot-style="spotlight-cone"`
- **既定の光の文法**: 斜光（`.light-dawn`）＋円錐スポット（`spotlight-cone`）＋下線光
- **得意な構図**: 23 エディトリアル表紙 / 11 宣言 / 12 引用 / 28 縦タイムライン / 17 ギャラリー
- **光軸運用**: `--beam-accent`（`#e8c488`）は年号・引用の左罫・見出し下線など細い線の強調に留める。
- **埋め込む書体**: Shippori Mincho SemiBold（600）・Regular（400）。`ofl/shipporimincho/`

```css
[data-theme="burgundy-salon"] {
  --bg-void: #070304;
  --slide-bg: #0d0608;
  --ink: #f7eff0;
  --mute: #b2989e;
  --dim-opacity: 0.14;
  --hair: rgba(248, 218, 210, 0.14);
  --surface: #170c10;
  --spot-rgb: 248, 218, 210;
  --spot-core: rgba(248, 218, 210, 0.24);
  --spot-mid: rgba(248, 218, 210, 0.11);
  --spot-edge: rgba(248, 218, 210, 0.045);
  --beam-accent: #e8c488;
  --glow-cool: #f5dcd4;
  --glow-gold: #e8c488;
  --glow-gold-soft: #f2d9ae;
  --font-display: 'Deck Display', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
}
```

---

### Theme 13: Slate Instrument（`slate-instrument`）

航空計器やプロ用測定器に着想を得た、深いガンメタルスレート（`#0a0d11`）＋計器ホワイト光（`212, 224, 238`）＋アビエーションアンバー（`#f5b841`）のテーマ。視認性・数値の判読性・フレーム吸着の気持ちよさに特化する。

- **適した用途**: 運用報告、KPI・事業レビュー、SRE / 監視体制、プロダクト分析、金融・投資報告
- **書体の声**: 可読性最優先ゴシック＋等幅数値（BIZ UDPGothic / Noto Sans JP + JetBrains Mono）
- **既定の造形・背景・ビーム**: `data-surface="instrument"` / `data-backdrop="dot-matrix"` / `data-spot-style="frame"`
- **既定の光の文法**: 枠追従光（`frame`）＋縁光（`.lg-rim`）
- **得意な構図**: 24 数値表紙 / 25 折れ線推移 / 20 指標の壁 / 29 構成比リング / 14 比較表
- **光軸運用**: `--beam-accent`（`#f5b841`）は最重要 KPI・転換点マーカー・選択行のインジケータに限定する。
- **埋め込む書体**: BIZ UDPGothic Bold（700）・Regular（400）または Noto Sans JP。`ofl/bizudpgothic/`

```css
[data-theme="slate-instrument"] {
  --bg-void: #050709;
  --slide-bg: #0a0d11;
  --ink: #f0f4f8;
  --mute: #93a0b0;
  --dim-opacity: 0.14;
  --hair: rgba(212, 224, 238, 0.14);
  --surface: #12171e;
  --spot-rgb: 212, 224, 238;
  --spot-core: rgba(212, 224, 238, 0.25);
  --spot-mid: rgba(212, 224, 238, 0.12);
  --spot-edge: rgba(212, 224, 238, 0.045);
  --beam-accent: #f5b841;
  --glow-cool: #d4e0ee;
  --glow-gold: #f5b841;
  --glow-gold-soft: #f9d17b;
  --font-display: 'Deck Display', 'BIZ UDPGothic', 'Noto Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'BIZ UDPGothic', 'Noto Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 14: Deep Teal Lab（`deep-teal-lab`）

深海や光学研究室を思わせる極暗ティール（`#050c0e`）に、冷澄なティール白光（`130, 232, 228`）とバイオシアン光軸（`#5ce1d6`）を合わせたテーマ。同心円目盛り（`radial-rings`）や波紋光（`.lg-ripple`）と相性が極めて高い。

- **適した用途**: AI / ML 実験報告、バイオ・医療研究、気象・環境テック、データサイエンス、アルゴリズム解説
- **書体の声**: クリーン細ゴシック（IBM Plex Sans JP 500 / 400）
- **既定の造形・背景・ビーム**: `data-surface="optical"` / `data-backdrop="radial-rings"` / `data-spot-style="circle"`
- **既定の光の文法**: 波紋光（`.lg-ripple`）＋軌道光（`.lg-orbit`）
- **得意な構図**: 29 構成比リング / 25 折れ線推移 / 19 関係図 / 26 2×2象限 / 30 因果ツリー
- **光軸運用**: `--beam-accent`（`#5ce1d6`）は実測曲線・有意差マーカー・観測コアに限定する。
- **埋め込む書体**: IBM Plex Sans JP Medium（500）・Regular（400）。`ofl/ibmplexsansjp/`

```css
[data-theme="deep-teal-lab"] {
  --bg-void: #020608;
  --slide-bg: #050c0e;
  --ink: #ecf8f7;
  --mute: #87a9a8;
  --dim-opacity: 0.14;
  --hair: rgba(130, 232, 228, 0.14);
  --surface: #0a171b;
  --spot-rgb: 130, 232, 228;
  --spot-core: rgba(130, 232, 228, 0.24);
  --spot-mid: rgba(130, 232, 228, 0.11);
  --spot-edge: rgba(130, 232, 228, 0.045);
  --beam-accent: #5ce1d6;
  --glow-cool: #b8f2ee;
  --glow-gold: #5ce1d6;
  --glow-gold-soft: #96ece5;
  --font-display: 'Deck Display', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 15: Sumi Gold Craft（`sumi-gold-craft`）

わずかに温もりを帯びた墨黒（`#0c0b0a`）に、和紙越しの行灯のような柔らかな白光（`242, 234, 218`）と抑えた金箔色（`#e2be6d`）を添える和モダン工芸テーマ。帯スキャン（`band`）と余白中心のエディトリアル造形により、静謐で説得力のある空気を作る。

- **適した用途**: デザイン哲学、クラフト・ものづくり、日本発ブランド紹介、文化事業、エグゼクティブ向け提案
- **書体の声**: 風格ある和文明朝（Zen Old Mincho 700 / 400）
- **既定の造形・背景・ビーム**: `data-surface="editorial"` / `data-backdrop="void"` / `data-spot-style="band"`
- **既定の光の文法**: 地平光（`.light-horizon`）＋下線光（`.lg-underline`）＋帯スキャン（`band`）
- **得意な構図**: 23 エディトリアル表紙 / 11 宣言 / 12 引用 / 28 縦タイムライン / 10 結び
- **光軸運用**: `--beam-accent`（`#e2be6d`）は 1 スライド 1 本の線または 1 語のみ。金箔を散らさず「一点の印」として置く。
- **埋め込む書体**: Zen Old Mincho Bold（700）・Regular（400）。`ofl/zenoldmincho/`

```css
[data-theme="sumi-gold-craft"] {
  --bg-void: #060605;
  --slide-bg: #0c0b0a;
  --ink: #f5f0e6;
  --mute: #a69e90;
  --dim-opacity: 0.14;
  --hair: rgba(242, 234, 218, 0.13);
  --surface: #151412;
  --spot-rgb: 242, 234, 218;
  --spot-core: rgba(242, 234, 218, 0.24);
  --spot-mid: rgba(242, 234, 218, 0.11);
  --spot-edge: rgba(242, 234, 218, 0.045);
  --beam-accent: #e2be6d;
  --glow-cool: #ede3cf;
  --glow-gold: #e2be6d;
  --glow-gold-soft: #eed498;
  --font-display: 'Deck Display', 'Zen Old Mincho', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Zen Old Mincho', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
}
```

---

### Theme 16: Graphite Mono Bold（`graphite-mono-bold`）

純黒より一段だけ明るいチャコールグラファイト（`#0e0f10`）に、極太ディスプレイゴシックと鋭い純白光（`244, 246, 248`）をぶつけ、決定的な 1 点だけをシグナルライム（`#c6f135`）で射抜く高エネルギー・ピッチ向けテーマ。斜めマイクロハッチング（`diagonal-hatch`）と重厚なモノリス造形で圧倒的な記憶残存を生む。

- **適した用途**: スタートアップピッチ、デモデイ、プロダクト刷新、デザインスプリント、ハッカソン決勝
- **書体の声**: 極太ディスプレイゴシック（Zen Kaku Gothic New 900 / 500）＋等幅ラベル
- **既定の造形・背景・ビーム**: `data-surface="monolith"` / `data-backdrop="diagonal-hatch"` / `data-spot-style="frame"`
- **既定の光の文法**: 枠追従光（`frame`）＋プリズム光（`.lg-prism`）＋柱光
- **得意な構図**: 24 数値表紙 / 31 光学スプリット比較 / 27 ファネル / 32 マルチデバイス / 20 指標の壁
- **光軸運用**: `--beam-accent`（`#c6f135`）は極めて視認性が高いため、**面積比 3% 未満（1 数値・1 トップライン・1 CTA のみ）**を厳守する。
- **埋め込む書体**: Zen Kaku Gothic New Black（900）・Medium（500）。`ofl/zenkakugothicnew/`

```css
[data-theme="graphite-mono-bold"] {
  --bg-void: #070809;
  --slide-bg: #0e0f10;
  --ink: #f5f6f7;
  --mute: #a2a6ad;
  --dim-opacity: 0.14;
  --hair: rgba(244, 246, 248, 0.14);
  --surface: #17191c;
  --spot-rgb: 244, 246, 248;
  --spot-core: rgba(244, 246, 248, 0.24);
  --spot-mid: rgba(244, 246, 248, 0.11);
  --spot-edge: rgba(244, 246, 248, 0.045);
  --beam-accent: #c6f135;
  --glow-cool: #e8ecf2;
  --glow-gold: #c6f135;
  --glow-gold-soft: #dbf878;
  --font-display: 'Deck Display', 'Zen Kaku Gothic New', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'Zen Kaku Gothic New', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### 3.5 サーフェス造形系統（`data-surface`）とステージ背景質感（`data-backdrop`）

色と書体（`data-theme`）とは独立に、**「面と枠の造形（5 系統）」**と**「ステージ背景の極薄テクスチャ（7 種）」**を `<html>` または個別 `<section class="slide">` に指定できる（実装は `viewport-base.css` に内包済み）。

#### サーフェス造形 5 系統（`data-surface`）

| 値 | 角丸 (`--radius-card`) | 枠・面の設計 | 合うテーマ・用途 |
| :--- | :--- | :--- | :--- |
| `optical`（既定） | `18px` | 繊細なガラス面＋上辺 1px スペキュラ反射 | `fluorite-ice`, `deep-teal-lab`, 汎用プロダクト |
| `architect` | `2px` | 鋭角コーナー＋左端 3px 光軸バー＋精密 1px 外線 | `cobalt-blueprint`, `silver-fog`, 設計・建築・金融 |
| `instrument` | `6px` | 計器パネル面＋高輝度上辺エッジ＋コンパクト角丸 | `slate-instrument`, `cyan-terminal`, `emerald-optical` |
| `editorial` | `0px` | 背景塗り・囲み枠を排除し、上下の極細水平罫と余白のみ | `noir-editorial`, `burgundy-salon`, `sumi-gold-craft` |
| `monolith` | `12px` | 深い影とコントラスト面＋上辺 2px アクセントバー | `graphite-mono-bold`, `copper-forge`, `crimson-keynote` |

#### ステージ背景質感 7 種（`data-backdrop`）

| 値 | パターン（すべて純 CSS・`--spot-rgb` 自動追従） | 合う場面 |
| :--- | :--- | :--- |
| `void`（既定） | テクスチャなしの単色深暗キャンバス | 原則すべてのデッキの既定。写真・引用・3D 積層など主役を際立たせる |
| `dot-matrix` | 28px 間隔の極細ドット格子＋周辺ビネット | 任意オプション：指標の壁・ダッシュボード（明示指定時のみ） |
| `arch-grid` | 120px 主線＋24px 副線の建築方眼＋周辺ビネット | 任意オプション：設計図・2×2 象限・システム構成（明示指定時のみ） |
| `scanlines` | 5px ピッチの極薄水平マイクロ走査線 | 任意オプション：端末・コード・ログ解説（明示指定時のみ） |
| `editorial-columns` | 120px 余白と 3 分割の極細垂直ガイド線のみ | 任意オプション：雑誌風表紙・正式報告（明示指定時のみ） |
| `radial-rings` | 右上寄り中心の極薄同心円目盛り＋十字軸 | 任意オプション：観測・研究発表・軌道図（明示指定時のみ） |
| `diagonal-hatch` | 45 度 18px 間隔の控えめな斜めマイクロハッチング | 任意オプション：Before/After 比較・ハードウェア（明示指定時のみ） |

> **組み合わせの節度**: 1 デッキ内で使う `data-surface` は **1 系統**、`data-backdrop` は **既定 `void`** とし、装飾テクスチャはユーザーが明示的に求めたときだけ 1 種に限って使う。背景テクスチャの視認性は「意識して見れば気づく程度」の極低輝度に抑えてあるため、手動で不透明度を上げすぎない。

---

### テーマ選定クイックガイド

| テーマ ID | 光源色 (`--spot-rgb`) | 光軸 (`--beam-accent`) | 書体の声 | 既定の光の文法 | 推奨造形 / 背景 | 推奨シーン |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fluorite-ice` | `223, 232, 255` | `#ffd23f` | ゴシック（Noto Sans JP） | 点光＋縁光 | `optical` / `void` | 汎用デフォルト、Linear 風ミニマル、成果報告 |
| `amber-stage` | `255, 210, 125` | `#ffb94d` | ゴシック（Noto Sans JP） | 斜光 | `optical` / `void` | エグゼクティブ報告、建築、デザインレビュー |
| `emerald-optical` | `110, 235, 190` | `#4ce0a8` | ゴシック（Noto Sans JP） | 走査光 | `instrument` / `void` | エンジニアリング、セキュリティ、データ分析 |
| `crimson-keynote` | `255, 115, 130` | `#ff6476` | ゴシック（Noto Sans JP） | 縁光＋柱光 | `monolith` / `void` | プロダクトローンチ、ピッチ、課題提起 |
| `monochrome-editorial` | `255, 255, 255` | `#ffffff` | ゴシック（Noto Sans JP） | 点光 | `editorial` / `void` | 論文発表、ゼミ輪講、写真ポートフォリオ |
| `noir-editorial` | `240, 228, 208` | `#d6b46a` | 明朝（Shippori Mincho） | 斜光＋縁光 | `editorial` / `void` | 講演、ブランドストーリー、引用中心の発表 |
| `cyan-terminal` | `120, 222, 255` | `#6be4ff` | 日本語等幅（M PLUS 1 Code） | 走査光＋点光 | `instrument` / `void` | 開発者向け、障害報告、手順書 |
| `copper-forge` | `255, 160, 100` | `#ff8a4c` | 極太ゴシック（Zen Kaku Gothic New） | 縁光＋柱光 | `monolith` / `void` | 製造・ハード、スタートアップのピッチ、実績 |
| `moss-observatory` | `196, 226, 140` | `#c8e07a` | 明朝＋ゴシック（Noto Serif/Sans JP） | 軌道光＋点光 | `optical` / `void` | 研究発表、自然科学、サステナビリティ |
| `silver-fog` | `200, 208, 222` | `#e9eef7` | 細ゴシック（IBM Plex Sans JP） | 地平光＋縁光 | `architect` / `void` | 建築・金融・公的機関、取締役会 |
| `cobalt-blueprint` | `150, 200, 255` | `#7cc4ff` | 幾何学ゴシック（IBM Plex Sans JP） | 照準光＋走査光 | `architect` / `void` | システム設計、建築、インフラ構成図 |
| `burgundy-salon` | `248, 218, 210` | `#e8c488` | 明朝（Shippori Mincho） | 円錐光＋斜光 | `editorial` / `void` | 経営ビジョン、ブランド発表、文化・講演 |
| `slate-instrument` | `212, 224, 238` | `#f5b841` | 計器ゴシック（BIZ UDPGothic） | 枠追従光＋縁光 | `instrument` / `void` | KPI レビュー、運用監視、事業分析 |
| `deep-teal-lab` | `130, 232, 228` | `#5ce1d6` | 細ゴシック（IBM Plex Sans JP） | 波紋光＋軌道光 | `optical` / `void` | AI/ML 実験、バイオ・医療、環境テック |
| `sumi-gold-craft` | `242, 234, 218` | `#e2be6d` | 和文明朝（Zen Old Mincho） | 地平光＋帯スキャン | `editorial` / `void` | 工芸・日本発ブランド、デザイン哲学 |
| `graphite-mono-bold` | `244, 246, 248` | `#c6f135` | 極太ゴシック（Zen Kaku Gothic New） | 枠追従光＋プリズム光 | `monolith` / `void` | デモデイ、リブランディング、高熱量ピッチ |

---

## 4. 日本語・英語タイポグラフィ設計ガイド

### 4.1 フォントペアリングとオフライン耐性

単一 HTML スライドは学会会場や会議室のオフライン環境でも即座に表示できる必要がある。Google Fonts は**任意（非ブロッキング読み込み）**とし、未接続時でも字幅・ウェイト・縦リズムが崩れないシステムフォントフォールバックを必ず定義する。

#### 任意の Google Fonts 非同期読み込み（`<head>` 内）
描画をブロックせず、オフライン時は即座にローカルフォントへフォールバックする記述パターン:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link
  rel="stylesheet"
  media="print"
  onload="this.media='all'"
  href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Noto+Sans+JP:wght@400;500;700&display=swap"
>
<noscript>
  <link
    rel="stylesheet"
    href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Noto+Sans+JP:wght@400;500;700&display=swap"
  >
</noscript>
```

#### 本番デッキの標準：使う文字だけを書体ごと埋め込む（完全オフライン）
上の Google Fonts リンクは**予備**です。ネットの無い会場でも書体が崩れないよう，納品するデッキでは「デッキ内で使う文字だけを残した woff2」を base64 の `@font-face` として `<style>` 先頭へ埋め込みます（1ウェイトあたり数十〜数百 KB）。

1. 書体は再配布できるライセンスのものを使う（IBM Plex Sans JP・Noto Sans JP などの OFL）。**macOS 内蔵のヒラギノなどは埋め込み不可**。
2. `fonttools` と `brotli` を入れる（`pip install fonttools brotli`）。
3. 次のスクリプトで，デッキで表示される文字だけを残して `@font-face` を出力する（本文・`data-chapter-label` などの属性値・CSS の `content:`・半角英数記号を対象。`.ttc` は第5引数にフォント番号）。可変フォント（Noto Sans JP など）は，重みに `"100 900"` のように範囲を渡すと1つの `@font-face` で全ウェイトを賄える。

```python
"""python3 embed-font.py deck.html SomeFont-Bold.otf 700 'Deck Sans' > font.css
可変フォントは重みに "100 900" のような範囲を渡す"""
import base64, io, re, sys
from html.parser import HTMLParser
from fontTools import subset
from fontTools.ttLib import TTFont

ASCII = ''.join(chr(c) for c in range(0x20, 0x7F))  # JS が後から入れる数字・英字（STEP 1 / 4 など）の保険

class Text(HTMLParser):
  def __init__(self): super().__init__(); self.chars = set(); self.skip = 0
  def handle_starttag(self, t, a):
    if t in ('style', 'script'): self.skip += 1
    for _, v in a:  # data-chapter-label（アジェンダが JS で作る）や aria-label など，属性にだけある文字
      if v: self.chars.update(v)
  def handle_endtag(self, t):
    if t in ('style', 'script') and self.skip: self.skip -= 1
  def handle_data(self, d):
    if not self.skip: self.chars.update(d)

def main(deckPath, fontPath, weight, family, fontNumber=0):
  source = open(deckPath, encoding='utf-8').read()
  parser = Text(); parser.feed(source)
  for m in re.finditer(r"content:\s*(?:\"([^\"]*)\"|'([^']*)')", re.sub(r'base64,[A-Za-z0-9+/=]+', '', source)):
    parser.chars.update((m.group(1) or '') + (m.group(2) or ''))  # CSS の content: "…" の文字（content: "" は空なので何も足さない）
  text = ''.join(sorted(c for c in parser.chars if not c.isspace())) + ASCII
  options = subset.Options(); options.flavor = 'woff2'; options.layout_features = ['*']
  font = TTFont(fontPath, fontNumber=int(fontNumber))
  sub = subset.Subsetter(options); sub.populate(text=text); sub.subset(font)
  buf = io.BytesIO(); font.flavor = 'woff2'; font.save(buf)
  b64 = base64.b64encode(buf.getvalue()).decode('ascii')
  print(f"@font-face{{font-family:'{family}';font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2')}}")

if __name__ == '__main__':
  if len(sys.argv) < 5: sys.exit(__doc__)
  main(*sys.argv[1:])
```

4. 出力した `@font-face` を `<style>` の先頭に貼り，`--font-body` などの先頭に `'Deck Sans'` を足す。**本文を編集（`E` キー）して文字を足したら，手順3をやり直す**（足した文字だけ書体が変わるのを防ぐ）。
5. `validate-deck.py` の項目8が，埋め込み済みなら「Webフォントのリンクは予備のみ」で PASS，未埋め込みなら WARN を出す。

#### フォントスタック定義（欧文優先 → 和文フォールバック）
欧文・数字に `Inter` を優先適用し、日本語グリフのみ `Noto Sans JP` / `Hiragino Kaku Gothic ProN` へ自然にフォールバックさせることで、日英混植時の数字バランスと見出しの締まりを両立する。

```css
:root {
  --font-sans:
    "Inter",
    "Noto Sans JP",
    "Hiragino Kaku Gothic ProN",
    "Hiragino Sans",
    "Yu Gothic UI",
    "Meiryo",
    system-ui,
    -apple-system,
    sans-serif;

  --font-display:
    "Inter",
    "Noto Sans JP",
    "Hiragino Kaku Gothic ProN",
    "Hiragino Sans",
    system-ui,
    sans-serif;

  --font-mono:
    "JetBrains Mono",
    "SF Mono",
    "Cascadia Mono",
    "Menlo",
    "Consolas",
    "Noto Sans JP",
    monospace;
}
```

### 4.2 1920×1080 固定ステージの推奨サイズ階層

1920×1080 固定ステージ（`transform: scale(...)` でビューポートへフィット）では、`vw`/`vh` ではなく確定した `px` 値で設計することで、画面サイズが変わっても改行位置と文字比率が完全に保たれる。

| 役割 | 推奨サイズ | ウェイト | 行間 (`line-height`) | 字間 (`letter-spacing`) | 用途・備考 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **カバータイトル** | `76px`〜`96px` | `700` | `1.08`〜`1.15` | `-0.03em` | 表紙・セクション扉の主見出し（2行以内） |
| **スライド見出し** | `48px`〜`60px` | `700` | `1.15`〜`1.22` | `-0.02em` | 各スライドの主張・結論タイトル（1〜2行） |
| **本文** | `24px`〜`28px` | `400`〜`500` | `1.55`〜`1.68` | `0`〜`0.01em` | 解説テキスト・箇条書き（1行 28〜36 文字目安） |
| **キャプション / ラベル** | `16px`〜`18px` | `500`〜`600` | `1.40`〜`1.50` | `0.04em`〜`0.08em` | 注釈・出典・セクションタグ・図表ラベル（16px 未満は原則禁止） |
| **KPI 数字** | `84px`〜`120px` | `600`〜`700` | `0.95`〜`1.05` | `-0.04em` | 成果指標・ベンチマーク値（必ず `tabular-nums` を指定） |

### 4.3 日本語・数字組版の必須 CSS ルール

```css
.slide {
  font-family: var(--font-sans);
  font-size: 26px;
  line-height: 1.6;
  color: var(--ink);
  word-break: auto-phrase;
  line-break: strict;
  overflow-wrap: anywhere;
  font-kerning: normal;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}

.slide h1,
.slide .cover-title {
  font-family: var(--font-display);
  font-size: 84px;
  font-weight: 700;
  line-height: 1.12;
  letter-spacing: -0.03em;
  text-wrap: balance;
}

.slide h2,
.slide .slide-title {
  font-family: var(--font-display);
  font-size: 52px;
  font-weight: 700;
  line-height: 1.18;
  letter-spacing: -0.02em;
  text-wrap: balance;
}

.slide .caption,
.slide .eyebrow {
  font-size: 17px;
  font-weight: 500;
  line-height: 1.45;
  letter-spacing: 0.06em;
  color: var(--mute);
}

.slide .kpi-value,
.slide td.num,
.slide .slide-number {
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1, "lnum" 1;
}

.slide .kpi-value {
  font-family: var(--font-display);
  font-size: 104px;
  font-weight: 700;
  line-height: 1;
  letter-spacing: -0.04em;
}
```

- **和文の自然な改行**: `word-break: auto-phrase;`（対応ブラウザで文節改行）と `line-break: strict;`（禁則処理の厳格化）を併用する。
- **見出しのバランス**: `text-wrap: balance;` により、2 行見出しの最終行に 1〜2 文字だけが孤立するのを防ぐ。
- **数字の等幅揃え**: KPI、表の数値列、ページ番号には必ず `font-variant-numeric: tabular-nums;` を適用し、桁ズレとアニメーション時の横揺れを防ぐ。

---

## 5. WCAG 2.1 コントラスト設計と視線誘導

Fluorite のコントラスト設計は、「**明転時の絶対的な可読性（14:1 以上）**」と「**暗転時の意図的な低コントラスト（`--dim-opacity: 0.14`）**」の二層構造で成り立つ。

### 5.1 全 16 テーマの WCAG 2.1 実測コントラスト比

| テーマ ID | 背景 (`--slide-bg`) | 明転本文 (`--ink`) | 補助文字 (`--mute`) | 光軸 (`--beam-accent`) | 暗転時 (`opacity: 0.14` 合成色) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fluorite-ice` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#ffd23f` (**13.80:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `amber-stage` | `#090807` | `#faf6f0` (**18.59:1** / AAA) | `#a89f93` (**7.67:1** / AAA) | `#ffb94d` (**11.72:1** / AAA) | `#2b2928` (**1.38:1** 意図的暗転) |
| `emerald-optical` | `#060a09` | `#f2faf7` (**18.76:1** / AAA) | `#8fa8a0` (**7.84:1** / AAA) | `#4ce0a8` (**11.88:1** / AAA) | `#272c2a` (**1.40:1** 意図的暗転) |
| `crimson-keynote` | `#0a0708` | `#faf5f6` (**18.59:1** / AAA) | `#a8969a` (**7.16:1** / AAA) | `#ff6476` (**7.01:1** / AAA) | `#2c2829` (**1.38:1** 意図的暗転) |
| `monochrome-editorial` | `#050505` | `#fafafa` (**19.53:1** / AAA) | `#9c9c9c` (**7.42:1** / AAA) | `#ffffff` (**20.38:1** / AAA) | `#272727` (**1.36:1** 意図的暗転) |
| `noir-editorial` | `#0b0a09` | `#f4efe6` (**17.27:1** / AAA) | `#a39b8e` (**7.19:1** / AAA) | `#d6b46a` (**9.98:1** / AAA) | `#2c2a28` (**1.38:1** 意図的暗転) |
| `cyan-terminal` | `#060a0c` | `#eaf6f8` (**18.02:1** / AAA) | `#86a0a6` (**7.19:1** / AAA) | `#6be4ff` (**13.41:1** / AAA) | `#262b2d` (**1.39:1** 意図的暗転) |
| `copper-forge` | `#0a0807` | `#f6eee8` (**17.43:1** / AAA) | `#a8978b` (**7.10:1** / AAA) | `#ff8a4c` (**8.56:1** / AAA) | `#2b2826` (**1.37:1** 意図的暗転) |
| `moss-observatory` | `#070a08` | `#eef3ea` (**17.66:1** / AAA) | `#94a08f` (**7.28:1** / AAA) | `#c8e07a` (**13.64:1** / AAA) | `#272b28` (**1.38:1** 意図的暗転) |
| `silver-fog` | `#090a0c` | `#eceef2` (**17.05:1** / AAA) | `#9aa1ad` (**7.62:1** / AAA) | `#e9eef7` (**17.01:1** / AAA) | `#292a2c` (**1.38:1** 意図的暗転) |
| `cobalt-blueprint` | `#060b14` | `#eef4fc` (**17.81:1** / AAA) | `#8ea3bf` (**7.64:1** / AAA) | `#7cc4ff` (**10.51:1** / AAA) | `#262c34` (**1.40:1** 意図的暗転) |
| `burgundy-salon` | `#0d0608` | `#f7eff0` (**17.73:1** / AAA) | `#b2989e` (**7.53:1** / AAA) | `#e8c488` (**12.12:1** / AAA) | `#2e2728` (**1.37:1** 意図的暗転) |
| `slate-instrument` | `#0a0d11` | `#f0f4f8` (**17.62:1** / AAA) | `#93a0b0` (**7.32:1** / AAA) | `#f5b841` (**10.95:1** / AAA) | `#2a2d31` (**1.41:1** 意図的暗転) |
| `deep-teal-lab` | `#050c0e` | `#ecf8f7` (**18.15:1** / AAA) | `#87a9a8` (**7.76:1** / AAA) | `#5ce1d6` (**12.39:1** / AAA) | `#252d2f` (**1.40:1** 意図的暗転) |
| `sumi-gold-craft` | `#0c0b0a` | `#f5f0e6` (**17.31:1** / AAA) | `#a69e90` (**7.41:1** / AAA) | `#e2be6d` (**11.07:1** / AAA) | `#2d2b29` (**1.39:1** 意図的暗転) |
| `graphite-mono-bold` | `#0e0f10` | `#f5f6f7` (**17.73:1** / AAA) | `#a2a6ad` (**7.85:1** / AAA) | `#c6f135` (**14.65:1** / AAA) | `#2e2f30` (**1.43:1** 意図的暗転) |

### 5.2 二層コントラストによる視線誘導メカニズム

1. **明転時（フォーカス中・`opacity: 1`）**:
   - 全テーマで `--ink` は **17.05:1〜19.53:1**（設計下限 `14:1` を大幅に超過）、`--mute` もすべて **7.10:1〜7.84:1**（WCAG AAA 基準 `7:1` 以上）を満たす。
   - 照明の落ちた発表会場でも、逆に明るい会議室のプロジェクター環境でも、文字のエッジが潰れず遠距離から即座に判読できる。
   - スポットライト直下（`--spot-core` が背景に重なる領域）でも、`--spot-core` の不透明度を `0.24`〜`0.28` に制限しているため、`--ink` とのコントラスト比は依然として **10:1 以上（AAA）** を維持する。
2. **暗転時（非フォーカス・`--dim-opacity: 0.14`）**:
   - 未登場または説明済み要素を `opacity: 0.14` へ落とすと、背景合成後のコントラスト比は **1.36:1〜1.40:1** になる。
   - 「そこに要素が存在する構造（文脈・全体像）」だけは観客の周辺視野に残しつつ、文字を読もうとする意識を自動的に遮断し、明転している要素（`18.5:1+`）との **約 13 倍以上のコントラスト落差** によって強制的に視線を一点へ誘導する。
3. **アクセシビリティ・印刷時のセーフティ**:
   - `--dim-opacity: 0.14` はあくまで**プレゼンテーション進行中の演出状態**であり、最終状態・配布 PDF・印刷時（`@media print`）には `.lit { opacity: 1 !important; }` で全要素を明転状態へ復帰させること。
   - `@media (prefers-reduced-motion: reduce)` 環境では明転トランジション時間を短縮し、視線誘導の明暗コントラスト自体は維持する。
