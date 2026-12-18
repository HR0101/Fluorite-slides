# Fluorite Spotlight Themes & Typography Guide

深暗ステージ × スポットライト演出に特化した **16 の厳選ダークテーマ**、**5 つのサーフェス造形系統（`data-surface`）**、**7 つの背景質感（`data-backdrop`）**、および 1920×1080 固定ステージ向け日本語・英語タイポグラフィ設計ガイド。
すべてのテーマは `viewport-base.css` の `:root` トークンを上書きする `[data-theme="..."]` CSS ブロックとして、そのままコピー＆ペーストして利用できる。

---

## 1. 光学カラー設計の原則（Anti-Slop ルール）

Fluorite の視覚設計は「暗闇のステージに物理的な光線を当てる」光学モデルに基づく。いわゆる AI 生成スライドに頻出する汎用デザイン（AI Slop）を徹底的に排除する。

### 禁止事項（DO NOT USE）
- **ネオンパープル／ピンクのグラデーション（Neon Purple/Pink Slop）**: `#6366f1`、`#8b5cf6`、`#a855f7`、`#ec4899` などの汎用インディゴ・マゼンタ系グラデーション、および紫〜シアン間の派手なグラデーション文字。
- **背景の色味と色付きの発光**: 紺・えんじ・深緑・茶などの背景、背景全面の色付きウォッシュ、色付きの発光枠・ネオン縁。発光は中立の白だけにする。
- **過度なグラスモーフィズムと発光シャドウ**: 強すぎる `backdrop-filter: blur()` や、カード外周をぐるりと囲む派手な `box-shadow` ネオン発光。
- **多色アクセントの同時使用**: 1 枚のスライド内で複数の有彩色アクセントを競合させない。光の色相はテーマの単一光源（`--spot-rgb`）＋要所の光軸（`--beam-accent`）の最大 2 系統までに抑える。
- **CSS 負値関数の無括弧記述**: `-clamp(...)` や `-var(...)` はブラウザで無効化されるため、負値を使う場合は必ず `calc(-1 * ...)` でラップする。

### 推奨する光学表現
- **無彩色の深暗背景**: 背景・面・線・文字は全テーマ共通の無彩色ランプ（`--slide-bg: #08090a`、`--surface: #101112`、`--hair: rgba(255,255,255,0.11)`）を使い、色味を与えない。背景が青・緑・えんじ・茶に見えるデッキは AI 感が出る。色はスポットの白と、光が当たる 1 か所の強調色（`--beam-accent`）だけに使う。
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
| `--dim-opacity` | 暗転（非フォーカス）要素の不透明度 | 原則 `0.14`（背景合成後コントラスト比約 `1.39:1`） |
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

テーマは「色」だけでなく，**書体の声・既定の光の文法・サーフェス造形（`data-surface`）・背景質感（`data-backdrop`）**の組み合わせで選ぶ（選び方は `spotlight-presets.md`）．**全 16 テーマは背景・面・線・文字・スポットの色を共通の無彩色ランプにそろえている**（お手本と同じ黒）．テーマごとに違うのは，書体の声・造形・既定の光の文法・強調色（`--beam-accent`，彩度を抑えた 1 色）だけで，アーキタイプの強調がこの 1 色に追従する．

### Theme 1: Fluorite Ice（デフォルト・`fluorite-ice`）

Linear 風の極限ミニマル設計。無彩色の黒（`#08090a`）に白いスポットライトを落とし、最重要の光軸やハイライト数値のみ `#ffd23f` で一点突破する。迷った場合はまず本テーマを採用する。

- **適した用途**: プロダクト紹介、技術アーキテクチャ解説、四半期成果報告、汎用ビジネスプレゼン
- **光軸運用**: 通常は白い光のみで完結させ、`--beam-accent`（`#ffd23f`）は 1 スライドにつき 1 箇所の決定的指標・矢印・現在地マーカーに限定する。

```css
:root,
[data-theme="fluorite-ice"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.28);
  --spot-mid: rgba(240, 242, 245, 0.14);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #ffd23f;
  --glow-cool: #e6e9ee;
  --glow-gold: #ffd23f;
  --glow-gold-soft: #ffe282;
}
```

---

### Theme 2: Amber Stage（`amber-stage`）

無彩色の黒（`#08090a`）に白い光を落とし、強調だけを落ち着いたアンバー（`#e6b565`）で示す。色は 1 か所だけに使い、意思決定層向けの報告や空間・クラフト系の発表に向く。

- **適した用途**: エグゼクティブ報告、経営会議、建築・空間デザイン、ブランドストーリー、デザインレビュー
- **光軸運用**: 光源自体に十分な色温度があるため、`--beam-accent`（`#e6b565`）はタイムラインの節目や重要結論の下線・ラベルなど静かな強調に留める。

```css
[data-theme="amber-stage"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.26);
  --spot-mid: rgba(240, 242, 245, 0.13);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #e6b565;
  --glow-cool: #e6e9ee;
  --glow-gold: #e6b565;
  --glow-gold-soft: #efcf9b;
}
```

---

### Theme 3: Emerald Optical（`emerald-optical`）

無彩色の黒（`#08090a`）に白い光を落とし、強調だけを抑えたグリーン（`#7fcfa6`）で示す。高い可読性と分析的なシャープさを両立する。

- **適した用途**: ソフトウェアエンジニアリング、インフラ／SRE、セキュリティ監査、データ分析・ベンチマーク発表
- **光軸運用**: コードブロックのアクティブ行、スループット改善幅、正常系・通過ゲートの指標に `--beam-accent`（`#7fcfa6`）を充てる。

```css
[data-theme="emerald-optical"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.24);
  --spot-mid: rgba(240, 242, 245, 0.12);
  --spot-edge: rgba(240, 242, 245, 0.045);
  --beam-accent: #7fcfa6;
  --glow-cool: #e6e9ee;
  --glow-gold: #7fcfa6;
  --glow-gold-soft: #ace0c5;
}
```

---

### Theme 4: Crimson Keynote（`crimson-keynote`）

無彩色の黒（`#08090a`）に白い光を落とし、強調だけを彩度を抑えたコーラル（`#e87f8b`）で示すキーノート向けテーマ。緊張感と推進力を出しつつ、警告色のような刺々しさを避けている。

- **適した用途**: プロダクトローンチ、スタートアップピッチ、課題提起・変革提案、重要マイルストーン発表
- **光軸運用**: 課題のボトルネック、転換点となる数値、CTA（行動喚起）のフォーカスリングに `--beam-accent`（`#e87f8b`）をピンポイントで使用する。

```css
[data-theme="crimson-keynote"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.25);
  --spot-mid: rgba(240, 242, 245, 0.12);
  --spot-edge: rgba(240, 242, 245, 0.045);
  --beam-accent: #e87f8b;
  --glow-cool: #e6e9ee;
  --glow-gold: #e87f8b;
  --glow-gold-soft: #f0acb4;
}
```

---

### Theme 5: Monochrome Editorial（`monochrome-editorial`）

無彩色の黒（`#08090a`）に白い光のみを用いるストイックな設計。色相ノイズを完全にゼロにすることで、数式・図版・写真・引用文そのものの輪郭とコントラストを際立たせる。

- **適した用途**: 論文発表、ゼミ輪講、数理・理論解説、写真／映像ポートフォリオ、タイポグラフィ主体の発表
- **光軸運用**: `--beam-accent` も純白（`#ffffff`）とし、強調は色相ではなく「輝度差・ウェイト差・余白・暗転（`--dim-opacity: 0.14`）」のみで制御する。

```css
[data-theme="monochrome-editorial"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.24);
  --spot-mid: rgba(240, 242, 245, 0.11);
  --spot-edge: rgba(240, 242, 245, 0.04);
  --beam-accent: #ffffff;
  --glow-cool: #e6e9ee;
  --glow-gold: #ffffff;
  --glow-gold-soft: #ffffff;
}
```

### Theme 6: Noir Editorial（`noir-editorial`）

無彩色の黒（`#08090a`）に，白い光を斜めから当てる．明朝体の大きな文字が主役で，強調だけを落ち着いた金色（`#d6b46a`）で示す．雑誌・展覧会の図録のような静けさと重みを出す．

- **適した用途**: 講演・ブランドストーリー・研究の物語・写真や展示の紹介・引用中心の発表
- **書体の声**: 明朝（Shippori Mincho）．見出し 700，本文 400．
- **既定の光の文法**: 斜光（`.light-dawn` / `.spot-sweep`）＋縁光
- **得意な構図**: 11 宣言 / 12 引用 / 13 章扉 / 17 ギャラリー / 2 目次
- **光軸運用**: `--beam-accent`（`#d6b46a`）は下線・出典・章番号のように「言葉に付く印」にだけ使い，面には使わない．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: Shippori Mincho Bold（700）／本文: Shippori Mincho Regular（400）．`ofl/shipporimincho/`

```css
[data-theme="noir-editorial"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.26);
  --spot-mid: rgba(240, 242, 245, 0.13);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #d6b46a;
  --glow-cool: #e6e9ee;
  --glow-gold: #d6b46a;
  --glow-gold-soft: #e4ce9e;
  --font-display: 'Deck Display', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
}
```

---

### Theme 7: Cyan Terminal（`cyan-terminal`）

無彩色の黒（`#08090a`）に白い光が走査線のように通るテーマ．等幅の日本語書体で，端末・ログ・仕様書の質感に寄せる．強調だけを抑えたシアン（`#86c9dc`）で示し，発光は使わず線と余白で見せる．

- **適した用途**: 開発者向け発表・障害報告・ハッカソン・データ基盤・手順書
- **書体の声**: 日本語等幅（M PLUS 1 Code）．見出し 700，本文 400．
- **既定の光の文法**: 走査光（`.spot-scan` / レール上の光の粒）＋点光
- **得意な構図**: 15 工程フロー / 18 コード / 16 グラフ / 20 指標の壁 / 4 統合
- **光軸運用**: `--beam-accent`（`#86c9dc`）は現在地・実行中の行・合格の印に限定する．警告の金色は別トークン（`--glow-gold`）にせず，このテーマでは同じシアンに統一する．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し・本文とも M PLUS 1 Code（可変．重みは `"100 700"` を渡して 1 つの `@font-face` で賄う）．`ofl/mplus1code/`

```css
[data-theme="cyan-terminal"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.26);
  --spot-mid: rgba(240, 242, 245, 0.13);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #86c9dc;
  --glow-cool: #e6e9ee;
  --glow-gold: #86c9dc;
  --glow-gold-soft: #b0dce8;
  --font-display: 'Deck Display', 'M PLUS 1 Code', ui-monospace, 'SFMono-Regular', monospace;
  --font-body: 'Deck Body', 'M PLUS 1 Code', ui-monospace, 'SFMono-Regular', monospace;
}
```

---

### Theme 8: Copper Forge（`copper-forge`）

無彩色の黒（`#08090a`）に白い光を縁に当て，強調だけを落ち着いた銅色（`#e0906a`）で示すテーマ．極太のゴシックと大きな数字で，力強さと実績を押し出す．

- **適した用途**: 製造・ハードウェア・スタートアップのピッチ・実績報告・採用説明
- **書体の声**: 極太ゴシック（Zen Kaku Gothic New）．見出し 900，本文 500．
- **既定の光の文法**: 縁光（`.lg-rim`）＋柱光（`.lg-column`）
- **得意な構図**: 20 指標の壁 / 3 3カラム / 7 KPI / 14 比較表 / 22 体制
- **光軸運用**: `--beam-accent`（`#e0906a`）は最重要の 1 数値か 1 語にだけ使う．面積を取らない．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: Zen Kaku Gothic New Black（900）／本文: Zen Kaku Gothic New Medium（500）．`ofl/zenkakugothicnew/`

```css
[data-theme="copper-forge"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.26);
  --spot-mid: rgba(240, 242, 245, 0.13);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #e0906a;
  --glow-cool: #e6e9ee;
  --glow-gold: #e0906a;
  --glow-gold-soft: #ebb79e;
  --font-display: 'Deck Display', 'Zen Kaku Gothic New', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'Zen Kaku Gothic New', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 9: Moss Observatory（`moss-observatory`）

無彩色の黒（`#08090a`）に白い光が軌道を描き，強調だけを淡い若葉色（`#bccf8e`）で示すテーマ．細い明朝の見出しと軽いゴシックの本文で，観測の静けさを出す．

- **適した用途**: 研究発表・自然科学・サステナビリティ報告・観測データ・教育
- **書体の声**: 明朝＋ゴシック（Noto Serif JP 見出し，Noto Sans JP 本文）．
- **既定の光の文法**: 軌道光（`.lg-orbit`）＋点光
- **得意な構図**: 19 関係図 / 5 比較 / 16 グラフ / 12 引用 / 6 積層
- **光軸運用**: `--beam-accent`（`#bccf8e`）は観測点・現在の値・凡例の強調に限る．エメラルド（Theme 3）より黄みが強く，青みを混ぜない．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: Noto Serif JP（可変．重み `"200 900"`）／本文: Noto Sans JP（可変．重み `"100 900"`）．`ofl/notoserifjp/` `ofl/notosansjp/`

```css
[data-theme="moss-observatory"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.26);
  --spot-mid: rgba(240, 242, 245, 0.13);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #bccf8e;
  --glow-cool: #e6e9ee;
  --glow-gold: #bccf8e;
  --glow-gold-soft: #d3e0b6;
  --font-display: 'Deck Display', 'Noto Serif JP', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Noto Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 10: Silver Fog（`silver-fog`）

無彩色の黒（`#08090a`）に，霧のような白い光を低い位置に広げるテーマ．細いゴシックと大きな余白で，金融・建築・公的機関のような落ち着いた場にも使える．強調色は使わず，白と灰だけで構成する．

- **適した用途**: 建築・デザインのレビュー・金融／公的機関の報告・取締役会・正式な場の発表
- **書体の声**: 細ゴシック（IBM Plex Sans JP）．見出し 200，本文 400．
- **既定の光の文法**: 地平光（`.light-horizon`）＋縁光
- **得意な構図**: 13 章扉 / 1 表紙 / 10 結び / 11 宣言 / 2 目次 / 14 比較表
- **光軸運用**: 強調色を持たない（`--beam-accent` は光の色と同じ銀白）．強調は太さ・大きさ・余白だけで行う．
- **埋め込む書体**（OFL．§4.1「本番デッキの標準」の手順．`Deck Display` / `Deck Body` の 2 つの family 名で出力する）: 見出し: IBM Plex Sans JP ExtraLight（200）／本文: IBM Plex Sans JP Regular（400）．`ofl/ibmplexsansjp/`

```css
[data-theme="silver-fog"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.26);
  --spot-mid: rgba(240, 242, 245, 0.13);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #e8e8ea;
  --glow-cool: #e6e9ee;
  --glow-gold: #e8e8ea;
  --glow-gold-soft: #f0f0f1;
  --font-display: 'Deck Display', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 11: Cobalt Blueprint（`cobalt-blueprint`）

無彩色の黒（`#08090a`）に白い光と鋭角の照準レティクルを重ね、強調だけを落ち着いた水色（`#93b9dc`）で示すテーマ。建築・インフラ・ハードウェア仕様・システム構成の設計書感を出す。背景に方眼は敷かない。

- **適した用途**: システム設計、建築・空間計画、インフラ構成図、ハードウェア仕様、技術提案書
- **書体の声**: 幾何学ゴシック＋等幅（IBM Plex Sans JP 600 / 400 + JetBrains Mono）
- **既定の造形・背景・ビーム**: `data-surface="architect"` / `data-backdrop="void"` / `data-spot-style="reticle"`
- **既定の光の文法**: 照準光（`reticle`）＋走査光（`.spot-scan`）
- **得意な構図**: 23 エディトリアル表紙 / 26 2×2象限 / 30 因果ツリー / 6 3D積層 / 15 工程フロー
- **光軸運用**: `--beam-accent`（`#93b9dc`）は四隅照準ブラケット・主要パス・選択ノードのみに使用し、面塗りには使わない。
- **埋め込む書体**: IBM Plex Sans JP SemiBold（600）・Regular（400）。`ofl/ibmplexsansjp/`

```css
[data-theme="cobalt-blueprint"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.24);
  --spot-mid: rgba(240, 242, 245, 0.11);
  --spot-edge: rgba(240, 242, 245, 0.05);
  --beam-accent: #93b9dc;
  --glow-cool: #e6e9ee;
  --glow-gold: #93b9dc;
  --glow-gold-soft: #b9d2e8;
  --font-display: 'Deck Display', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 12: Burgundy Salon（`burgundy-salon`）

無彩色の黒（`#08090a`）を劇場の幕に見立て、白い光を上から落とし、強調だけを抑えたシャンパンゴールド（`#e0bd8a`）で示すテーマ。枠やカードを使わず、明朝体の組版と垂直ガイドラインだけで気品と物語性を表現する。

- **適した用途**: 経営ビジョン、ブランド発表、文化・芸術・ラグジュアリー、記念講演、周年振り返り
- **書体の声**: 端正な明朝（Shippori Mincho 600 / 400）
- **既定の造形・背景・ビーム**: `data-surface="editorial"` / `data-backdrop="void"` / `data-spot-style="spotlight-cone"`
- **既定の光の文法**: 斜光（`.light-dawn`）＋円錐スポット（`spotlight-cone`）＋下線光
- **得意な構図**: 23 エディトリアル表紙 / 11 宣言 / 12 引用 / 28 縦タイムライン / 17 ギャラリー
- **光軸運用**: `--beam-accent`（`#e0bd8a`）は年号・引用の左罫・見出し下線など細い線の強調に留める。
- **埋め込む書体**: Shippori Mincho SemiBold（600）・Regular（400）。`ofl/shipporimincho/`

```css
[data-theme="burgundy-salon"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.24);
  --spot-mid: rgba(240, 242, 245, 0.11);
  --spot-edge: rgba(240, 242, 245, 0.045);
  --beam-accent: #e0bd8a;
  --glow-cool: #e6e9ee;
  --glow-gold: #e0bd8a;
  --glow-gold-soft: #ebd4b3;
  --font-display: 'Deck Display', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
}
```

---

### Theme 13: Slate Instrument（`slate-instrument`）

航空計器やプロ用測定器に着想を得た、無彩色の黒（`#08090a`）＋白い計器の光＋落ち着いたアンバー（`#e5b455`）のテーマ。視認性・数値の判読性・フレーム吸着の気持ちよさに特化する。

- **適した用途**: 運用報告、KPI・事業レビュー、SRE / 監視体制、プロダクト分析、金融・投資報告
- **書体の声**: 可読性最優先ゴシック＋等幅数値（BIZ UDPGothic / Noto Sans JP + JetBrains Mono）
- **既定の造形・背景・ビーム**: `data-surface="instrument"` / `data-backdrop="void"` / `data-spot-style="frame"`
- **既定の光の文法**: 枠追従光（`frame`）＋縁光（`.lg-rim`）
- **得意な構図**: 24 数値表紙 / 25 折れ線推移 / 20 指標の壁 / 29 構成比リング / 14 比較表
- **光軸運用**: `--beam-accent`（`#e5b455`）は最重要 KPI・転換点マーカー・選択行のインジケータに限定する。
- **埋め込む書体**: BIZ UDPGothic Bold（700）・Regular（400）または Noto Sans JP。`ofl/bizudpgothic/`

```css
[data-theme="slate-instrument"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.25);
  --spot-mid: rgba(240, 242, 245, 0.12);
  --spot-edge: rgba(240, 242, 245, 0.045);
  --beam-accent: #e5b455;
  --glow-cool: #e6e9ee;
  --glow-gold: #e5b455;
  --glow-gold-soft: #eece90;
  --font-display: 'Deck Display', 'BIZ UDPGothic', 'Noto Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'BIZ UDPGothic', 'Noto Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 14: Deep Teal Lab（`deep-teal-lab`）

無彩色の黒（`#08090a`）に白い光を落とし、強調だけを淡いティール（`#82c8c2`）で示すテーマ。細いゴシックと同心円の光（`.lg-ripple`）が合い、実験・医療・環境の説明に向く。

- **適した用途**: AI / ML 実験報告、バイオ・医療研究、気象・環境テック、データサイエンス、アルゴリズム解説
- **書体の声**: クリーン細ゴシック（IBM Plex Sans JP 500 / 400）
- **既定の造形・背景・ビーム**: `data-surface="optical"` / `data-backdrop="void"` / `data-spot-style="circle"`
- **既定の光の文法**: 波紋光（`.lg-ripple`）＋軌道光（`.lg-orbit`）
- **得意な構図**: 29 構成比リング / 25 折れ線推移 / 19 関係図 / 26 2×2象限 / 30 因果ツリー
- **光軸運用**: `--beam-accent`（`#82c8c2`）は実測曲線・有意差マーカー・観測コアに限定する。
- **埋め込む書体**: IBM Plex Sans JP Medium（500）・Regular（400）。`ofl/ibmplexsansjp/`

```css
[data-theme="deep-teal-lab"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.24);
  --spot-mid: rgba(240, 242, 245, 0.11);
  --spot-edge: rgba(240, 242, 245, 0.045);
  --beam-accent: #82c8c2;
  --glow-cool: #e6e9ee;
  --glow-gold: #82c8c2;
  --glow-gold-soft: #aedbd7;
  --font-display: 'Deck Display', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
  --font-body: 'Deck Body', 'IBM Plex Sans JP', 'Hiragino Kaku Gothic ProN', sans-serif;
}
```

---

### Theme 15: Sumi Gold Craft（`sumi-gold-craft`）

無彩色の黒（`#08090a`）に、和紙越しの行灯のような柔らかな白い光を当て、強調だけを抑えた金箔色（`#e2be6d`）で示す和モダン工芸テーマ。帯スキャン（`band`）と余白中心のエディトリアル造形で、静謐で説得力のある空気を作る。

- **適した用途**: デザイン哲学、クラフト・ものづくり、日本発ブランド紹介、文化事業、エグゼクティブ向け提案
- **書体の声**: 風格ある和文明朝（Zen Old Mincho 700 / 400）
- **既定の造形・背景・ビーム**: `data-surface="editorial"` / `data-backdrop="void"` / `data-spot-style="band"`
- **既定の光の文法**: 地平光（`.light-horizon`）＋下線光（`.lg-underline`）＋帯スキャン（`band`）
- **得意な構図**: 23 エディトリアル表紙 / 11 宣言 / 12 引用 / 28 縦タイムライン / 10 結び
- **光軸運用**: `--beam-accent`（`#e2be6d`）は 1 スライド 1 本の線または 1 語のみ。金箔を散らさず「一点の印」として置く。
- **埋め込む書体**: Zen Old Mincho Bold（700）・Regular（400）。`ofl/zenoldmincho/`

```css
[data-theme="sumi-gold-craft"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.24);
  --spot-mid: rgba(240, 242, 245, 0.11);
  --spot-edge: rgba(240, 242, 245, 0.045);
  --beam-accent: #e2be6d;
  --glow-cool: #e6e9ee;
  --glow-gold: #e2be6d;
  --glow-gold-soft: #ecd5a0;
  --font-display: 'Deck Display', 'Zen Old Mincho', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
  --font-body: 'Deck Body', 'Zen Old Mincho', 'Shippori Mincho', 'Hiragino Mincho ProN', serif;
}
```

---

### Theme 16: Graphite Mono Bold（`graphite-mono-bold`）

無彩色の黒（`#08090a`）に、極太ディスプレイゴシックと鋭い白い光をぶつけるテーマ。決定的な 1 点だけを明るい白（`#e6e6e6`）の面で示し、色は使わない。高熱量のピッチ向けで、重厚なモノリス造形で記憶に残す。

- **適した用途**: スタートアップピッチ、デモデイ、プロダクト刷新、デザインスプリント、ハッカソン決勝
- **書体の声**: 極太ディスプレイゴシック（Zen Kaku Gothic New 900 / 500）＋等幅ラベル
- **既定の造形・背景・ビーム**: `data-surface="monolith"` / `data-backdrop="void"` / `data-spot-style="frame"`
- **既定の光の文法**: 枠追従光（`frame`）＋プリズム光（`.lg-prism`）＋柱光
- **得意な構図**: 24 数値表紙 / 31 光学スプリット比較 / 27 ファネル / 32 マルチデバイス / 20 指標の壁
- **光軸運用**: `--beam-accent`（`#e6e6e6`）は極めて視認性が高いため、**面積比 3% 未満（1 数値・1 トップライン・1 CTA のみ）**を厳守する。
- **埋め込む書体**: Zen Kaku Gothic New Black（900）・Medium（500）。`ofl/zenkakugothicnew/`

```css
[data-theme="graphite-mono-bold"] {
  --bg-void: #040505;
  --slide-bg: #08090a;
  --ink: #f7f8f8;
  --mute: #9a9fa8;
  --dim-opacity: 0.14;
  --hair: rgba(255, 255, 255, 0.11);
  --surface: #101112;
  --spot-rgb: 240, 242, 245;
  --spot-core: rgba(240, 242, 245, 0.24);
  --spot-mid: rgba(240, 242, 245, 0.11);
  --spot-edge: rgba(240, 242, 245, 0.045);
  --beam-accent: #e6e6e6;
  --glow-cool: #e6e9ee;
  --glow-gold: #e6e6e6;
  --glow-gold-soft: #efefef;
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
| `void`（既定） | テクスチャなしの漆黒・深色キャンバス | 写真・引用・3D 積層など主役を完全に際立たせたいとき |
| `dot-matrix` | 28px 間隔の極細ドット格子＋周辺ビネット | 指標の壁・ダッシュボード・プロダクト紹介 |
| `arch-grid` | 120px 主線＋24px 副線の建築方眼＋周辺ビネット | 設計図・2×2 象限・システム構成・ロードマップ |
| `scanlines` | 5px ピッチの極薄水平マイクロ走査線 | 端末・コード・障害報告・ログ解説 |
| `editorial-columns` | 120px 余白と 3 分割の極細垂直ガイド線のみ | 雑誌風表紙・講演・タイムライン・正式報告 |
| `radial-rings` | 右上寄り中心の極薄同心円目盛り＋十字軸 | 観測・研究発表・軌道図・ドーナツ計器 |
| `diagonal-hatch` | 45 度 18px 間隔の控えめな斜めマイクロハッチング | ピッチ・Before/After 比較・ハードウェア・刷新提案 |

> **組み合わせの節度**: 1 デッキ内で使う `data-surface` は **1 系統**、`data-backdrop` は **基本 1 種**（章扉や写真スライドだけ `data-backdrop="void"` に抜くのは可）に統一する。背景テクスチャの視認性は「意識して見れば気づく程度」の極低輝度に抑えてあるため、手動で不透明度を上げすぎない。

---

### テーマ選定クイックガイド

| テーマ ID | 光源色 (`--spot-rgb`) | 光軸 (`--beam-accent`) | 書体の声 | 既定の光の文法 | 推奨造形 / 背景 | 推奨シーン |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fluorite-ice` | `240, 242, 245` | `#ffd23f` | ゴシック（Noto Sans JP） | 点光＋縁光 | `optical` / `void` | 汎用デフォルト、Linear 風ミニマル、成果報告 |
| `amber-stage` | `240, 242, 245` | `#e6b565` | ゴシック（Noto Sans JP） | 斜光 | `optical` / `void` | エグゼクティブ報告、建築、デザインレビュー |
| `emerald-optical` | `240, 242, 245` | `#7fcfa6` | ゴシック（Noto Sans JP） | 走査光 | `instrument` / `void` | エンジニアリング、セキュリティ、データ分析 |
| `crimson-keynote` | `240, 242, 245` | `#e87f8b` | ゴシック（Noto Sans JP） | 縁光＋柱光 | `monolith` / `void` | プロダクトローンチ、ピッチ、課題提起 |
| `monochrome-editorial` | `240, 242, 245` | `#ffffff` | ゴシック（Noto Sans JP） | 点光 | `editorial` / `void` | 論文発表、ゼミ輪講、写真ポートフォリオ |
| `noir-editorial` | `240, 242, 245` | `#d6b46a` | 明朝（Shippori Mincho） | 斜光＋縁光 | `editorial` / `void` | 講演、ブランドストーリー、引用中心の発表 |
| `cyan-terminal` | `240, 242, 245` | `#86c9dc` | 日本語等幅（M PLUS 1 Code） | 走査光＋点光 | `instrument` / `void` | 開発者向け、障害報告、手順書 |
| `copper-forge` | `240, 242, 245` | `#e0906a` | 極太ゴシック（Zen Kaku Gothic New） | 縁光＋柱光 | `monolith` / `void` | 製造・ハード、スタートアップのピッチ、実績 |
| `moss-observatory` | `240, 242, 245` | `#bccf8e` | 明朝＋ゴシック（Noto Serif/Sans JP） | 軌道光＋点光 | `optical` / `void` | 研究発表、自然科学、サステナビリティ |
| `silver-fog` | `240, 242, 245` | `#e8e8ea` | 細ゴシック（IBM Plex Sans JP） | 地平光＋縁光 | `architect` / `void` | 建築・金融・公的機関、取締役会 |
| `cobalt-blueprint` | `240, 242, 245` | `#93b9dc` | 幾何学ゴシック（IBM Plex Sans JP） | 照準光＋走査光 | `architect` / `void` | システム設計、建築、インフラ構成図 |
| `burgundy-salon` | `240, 242, 245` | `#e0bd8a` | 明朝（Shippori Mincho） | 円錐光＋斜光 | `editorial` / `void` | 経営ビジョン、ブランド発表、文化・講演 |
| `slate-instrument` | `240, 242, 245` | `#e5b455` | 計器ゴシック（BIZ UDPGothic） | 枠追従光＋縁光 | `instrument` / `void` | KPI レビュー、運用監視、事業分析 |
| `deep-teal-lab` | `240, 242, 245` | `#82c8c2` | 細ゴシック（IBM Plex Sans JP） | 波紋光＋軌道光 | `optical` / `void` | AI/ML 実験、バイオ・医療、環境テック |
| `sumi-gold-craft` | `240, 242, 245` | `#e2be6d` | 和文明朝（Zen Old Mincho） | 地平光＋帯スキャン | `editorial` / `void` | 工芸・日本発ブランド、デザイン哲学 |
| `graphite-mono-bold` | `240, 242, 245` | `#e6e6e6` | 極太ゴシック（Zen Kaku Gothic New） | 枠追従光＋プリズム光 | `monolith` / `void` | デモデイ、リブランディング、高熱量ピッチ |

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
| `amber-stage` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e6b565` (**10.59:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `emerald-optical` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#7fcfa6` (**10.80:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `crimson-keynote` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e87f8b` (**7.44:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `monochrome-editorial` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#ffffff` (**19.93:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `noir-editorial` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#d6b46a` (**10.06:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `cyan-terminal` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#86c9dc` (**10.82:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `copper-forge` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e0906a` (**7.94:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `moss-observatory` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#bccf8e` (**11.82:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `silver-fog` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e8e8ea` (**16.29:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `cobalt-blueprint` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#93b9dc` (**9.69:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `burgundy-salon` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e0bd8a` (**11.21:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `slate-instrument` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e5b455` (**10.43:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `deep-teal-lab` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#82c8c2` (**10.43:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `sumi-gold-craft` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e2be6d` (**11.22:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |
| `graphite-mono-bold` | `#08090a` | `#f7f8f8` (**18.73:1** / AAA) | `#9a9fa8` (**7.50:1** / AAA) | `#e6e6e6` (**15.97:1** / AAA) | `#292a2b` (**1.39:1** 意図的暗転) |

### 5.2 二層コントラストによる視線誘導メカニズム

1. **明転時（フォーカス中・`opacity: 1`）**:
   - 全テーマで `--ink` は **18.73:1**（設計下限 `14:1` を大幅に超過）、`--mute` は **7.50:1**（WCAG AAA 基準 `7:1` 以上）を満たす。背景・文字は共通なので，テーマ間で変わるのは強調色（`--beam-accent`）のコントラストだけ。
   - 照明の落ちた発表会場でも、逆に明るい会議室のプロジェクター環境でも、文字のエッジが潰れず遠距離から即座に判読できる。
   - スポットライト直下（`--spot-core` が背景に重なる領域）でも、`--spot-core` の不透明度を `0.24`〜`0.28` に制限しているため、`--ink` とのコントラスト比は依然として **10:1 以上（AAA）** を維持する。
2. **暗転時（非フォーカス・`--dim-opacity: 0.14`）**:
   - 未登場または説明済み要素を `opacity: 0.14` へ落とすと、背景合成後のコントラスト比は **約 1.39:1** になる。
   - 「そこに要素が存在する構造（文脈・全体像）」だけは観客の周辺視野に残しつつ、文字を読もうとする意識を自動的に遮断し、明転している要素（`18.5:1+`）との **約 13 倍以上のコントラスト落差** によって強制的に視線を一点へ誘導する。
3. **アクセシビリティ・印刷時のセーフティ**:
   - `--dim-opacity: 0.14` はあくまで**プレゼンテーション進行中の演出状態**であり、最終状態・配布 PDF・印刷時（`@media print`）には `.lit { opacity: 1 !important; }` で全要素を明転状態へ復帰させること。
   - `@media (prefers-reduced-motion: reduce)` 環境では明転トランジション時間を短縮し、視線誘導の明暗コントラスト自体は維持する。
