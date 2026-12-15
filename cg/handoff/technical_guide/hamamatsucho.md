# 浜松町：写真合成CGの技術指南（layout P、写真 v1/v2/v3）

## 0. 先に結論：何が残っていて、何が失われたか

この案件のパイプラインは、リポジトリ直下の [`cg/`](../../) にあります。

- 作成したのは別のセッション（2026-10-30 開始、ブランチ claude/site-polish 系）です。
- 以前のメモでは「千鳥ヶ淵の別案件」と書いていましたが、**誤りでした**。正しくは浜松町（東京タワー側の窓 W1 がある部屋）で、2026-12-15 に訂正しました。

| 残っているもの | 失われたもの【欠落】 |
|---|---|
| スクリプト全部（`composite.py`, `merge.py`, `fitlight.py`, `sunfit.py`, `refine.py`, `project.py`, `geo.py`, `exr2npy.py`, `furniture.py`, `topcheck.py`, `draw_plan.py`, `fetch_models.sh`）、`layout.json`、`v3_matte.png`（1932×2576）、コミット履歴 | 元写真 `v1/v2/v3.jpg`、初期カメラ `v*_calib.json`、床の線分 `v*_lines.npy`、`cams.json`、`refine_report.json`、写真ごとの `light.json`、EXR/npy の全パス。どれも当時のセッションのスクラッチ領域（`/tmp/claude-0/.../scratchpad/t2/`）にあり、コンテナと一緒に消えた |
| 最終画像（縮小版）：claude/site-polish の `site/media/portfolio/hamamatsucho-*.jpg`（1932×1449、1086×1448）と、キッチン写真の家具なし版（1086×1448） | **初期カメラを作ったスクリプト**（消失点と床の目地の検出、`joints` A/B）。コミットされていない |

そのため、浜松町は**どの工程も再実行していません**。この文書の値はすべて【コード確認】（スクリプトに直接書かれている値か、既定値）です。写真ごとに求めた値（太陽と空の RGB 倍率、カメラ）は【欠落】です。
当時のセッション（session_01LCqRGCmkTvX3q8iQxDLF2M）の記録は、まだ参照できる状態です。そこから `light.json` の中身やコマンドを抜き出すことはできます（README の「次の作業」）。

---

## 1. 全体の流れ（コードから復元した実行順）

```mermaid
flowchart TD
  A["写真 v1/v2/v3.jpg (1932×2576 基準)"] --> K["初期カメラ（スクリプトなし）<br/>v*_calib.json: K, Rcw, f, joints A/B<br/>v*_lines.npy, cams.json"]
  K --> RF["refine.py data_dir<br/>0.6 m の床タイル格子に合わせてカメラを微調整"]
  RF --> PJ["project.py layout.json P data_dir out<br/>格子と家具の箱を投影して確認"]
  RF --> SF["sunfit.py<br/>v1/v2 の床の日向の縞から太陽の方位・高度"]
  SF -->|"手で composite.py の SUN に書き込む"| C1
  C1["composite.py v P sun / amb<br/>空室の較正用レンダー"] --> X1["exr2npy.py"] --> FL["fitlight.py photo sun.npy amb.npy light.json chk.png<br/>太陽・空の RGB 倍率"]
  FL --> C2["composite.py v P final ... light.json<br/>家具＋Shadow Catcher の部屋"]
  FL --> C3["composite.py v P ao<br/>接地 AO"]
  FL --> C4["composite.py v P refl<br/>床で鏡映したシーン"]
  C2 & C3 & C4 --> X2["exr2npy.py"] --> MG["merge.py photo combined.npy catcher.npy out.jpg [refl.npy view [top.npy [topcatcher.npy]]]<br/>AO=... AO_K=0.6"]
  MG --> O["最終 JPEG q93"]
```

コマンドの書式（各スクリプトの docstring のとおり。**引数の値は失われています**）：

```bash
blender -b -P cg/composite.py -- <view> P <sun|amb|final|ao|refl> <scale> <samples> <out_prefix> [light.json]
blender -b -P cg/exr2npy.py -- in.exr out.npy
python3 cg/fitlight.py photo.jpg sun.npy amb.npy light.json check.png      # FIT_REF='{"lit":[y0,y1,x0,x1],"shade":[...]}' で参照範囲を変更できる
AO=ao.npy AO_K=0.6 python3 cg/merge.py photo.jpg combined.npy catcher.npy out.jpg [refl.npy view [top.npy [topcatcher.npy]]]
# 環境変数：SKY_GAIN（空の強さの倍率）、FILL（v3 の補助光 W）、BORDER（再レンダー範囲）、ONLY / SKIP（家具の絞り込み）
```

---

## 2. 歪み・カメラ・位置

- **座標系**（`layout.json` の `_note`）：
  - 原点は2つの窓の壁の間にある柱の内側の角。+x は街側の窓（W2）、+y は東京タワー側の窓（W1）。
  - W2 のガラスは x=0.89、W1 のガラスは y=0.87、右の壁は x=−4.69、奥の壁は y=−4.83。
- **画像の基準**：1932×2576。カメラ JSON は OpenCV の K と Rcw（world→camera、y 下、z 前方）、C=(cam_x, cam_y, h)。
- **歪み補正**：なし。どこにもワープの処理がありません。
- **初期カメラ**：消失点と床の目地から求めたもの。`joints` は床の目地の線をカメラ高さ基準の床座標で表したもの。【欠落：スクリプト・データとも】
- **[`refine.py`](../../refine.py)**：
  1. 画面の下半分で、垂直に近くない線分（`v*_lines.npy`）を初期姿勢で床に逆投影し、0.6 m 格子のどの線に当たるかを決めます。
     - 格子の位相は v1 の `joints` から円統計で求め、全視点で共通にしています。
     - 残す線分の条件：格子線からのずれ < 7 cm、まっすぐ（5%以内）、長さ > 15 cm。
  2. 7 つのパラメータ（位置 x/y ±0.3 m、高さ ±0.15 m、yaw/pitch/roll ±0.03 rad、f ±8%）を `least_squares`（soft_l1、f_scale 3 px）で求めます。残差は線分の両端から投影した格子線までの画素距離です。
  3. 元のファイルは `v*_calib.orig.json` に保存し、`v*_calib.json` と `cams.json` を上書きします。結果は `refine_report.json`（rms の前後）です。
- **Blender への変換**（`composite.py`）：
  ```
  lens = K[0][0] * 36 / 1932;   shift_x = -(cx - 966)/1932;   shift_y = (cy - 1288)/1932
  matrix_world = Translation(C) @ (Rcw^T @ diag(1,-1,-1))
  ```
- **[`project.py`](../../project.py)**：格子と家具の箱（高さは `HEIGHT` 表）を写真に重ね、目地との一致（rms）を `report.json` と `v*_check.jpg` に出します。確認用で、成果物には影響しません。

---

## 3. 部屋のモデル

すべて箱で作ります（`composite.py`）。

| 部位 | 寸法 | カメラ | Shadow Catcher |
|---|---|---|---|
| 床 | x −4.69〜0.89、y −4.83〜0.87、厚さ 0.1 | 可視 | ✔（final） |
| 天井 | z 2.65–2.85。**ガラスのところで止める**（外は空のまま） | 不可視 | – |
| 右の壁 | x −4.89〜−4.69 | 可視（final） | ✔ |
| 奥の壁（v3 では作らない。キッチンが見えるため） | y −5.03〜−4.83 | 不可視 | – |
| 柱 | x 0〜0.89、y 0〜0.87 | 不可視 | – |
| W1 / W2 の腰と窓上 | 腰 z 0–0.07、窓上 z 2.40–2.65 | 不可視 | – |
| マリオン（W1・W2 とも） | 1.17 m ごと（−1.18, −2.355, −3.53）、幅 0.05、奥行き 0.12、z 0.07–2.40 | 不可視 | – |
| v3 のアイランド（較正のときと、ONLY のときだけ） | x −3.33〜−0.9、y −5.21〜−4.24、z 0–0.88 | 可視 | ✔ |

材質：

- 床 (0.66, 0.62, 0.53)。roughness は較正 0.35、本番 0.12。本番は Coat 0.6 / 0.04。
- 壁 (0.72, 0.69, 0.63)、天井 (0.8, 0.79, 0.76)、窓枠 (0.03, 0.03, 0.03) r 0.4。

---

## 4. 光源

| 光 | 設定 | 由来 |
|---|---|---|
| 太陽 | SUN、角直径 0.53°。光の進む方向 (0.4695, −0.8829)、高度 25.5° | [`sunfit.py`](../../sunfit.py)：v1/v2 の床を 2 cm 格子で俯瞰に展開し、日向・日陰の 2 値モデル（窓 W1 の開口 z 0.07–2.40、マリオン幅 6 cm）と写真の輝度の**相関**が最大になる方位と高度を探す。粗く 1° 刻みで探してから 0.25° 刻み。そのあと窓上端の高さも振って確認。**結果は `composite.py` に手で書き込む** |
| 空 | World の背景色（RGB 比）× 強さ。**窓の開口に置いた2つのポータル**（W1：4.69×2.33 m、W2：2.33×4.83 m）からだけ入る | – |
| 太陽と空の倍率 | `light.json` の `sun`、`sky`（RGB 各3値）。太陽は色 = sun/max、強さ = max。空は色 = sky/max、強さ = max × SKY_GAIN | [`fitlight.py`](../../fitlight.py)：太陽だけ・空だけの空室レンダー（床のアルベドを含む）と写真の床を、**日向と日陰の2つの参照範囲**の中央値で、チャンネルごとの 2×2 連立方程式として解く。既定の範囲（画像に対する割合 [y0,y1,x0,x1]）：日向 [0.668, 0.715, 0.21, 0.31]、日陰 [0.70, 0.81, 0.02, 0.155]。当てはめの床は画面の高さ 62–80% の帯（手前は磨いたタイルに暗い室内が映るので除外）。確認値：lit_IoU、median_abs_lum_err。**写真ごとの値は【欠落】** |
| 空の倍率 SKY_GAIN | 既定 1.0。46caead で **1.8**（家具がキッチン天板より暗かったため）。v3 は f131be4 で**倍率なし**（逆光で、手前の面が明るすぎて浮いて見えたため） | コミットの記述 |
| 補助光（v3 のみ） | AREA 3×1.6 m、カメラの 1 m 後ろ、z 1.6、強さ = FILL（既定 **0**） | f131be4 で 0 |
| HDRI | 使っていない | – |

**二重照明の防止**：部屋の面はすべて Shadow Catcher です。写真に掛けるのは「家具があることで減った光の割合」だけです（§5）。窓の外は写真の画素のまま残ります。

---

## 5. 影

- **落ち影**：
  - Cycles の Shadow Catcher パス（家具あり / 家具なしの比を Blender が内部で出す）を `catcher` として EXR に書き出します。
  - 合成では `clip(catcher, 0, 1)`（「家具は光を減らすだけ」）にして、**写真全体（既存の反射も含む）**に線形で掛けます。
  - マスクはありません。受け面はモデルで Shadow Catcher にした面です。
- **接地影**：`ao` モード。床だけを残し、空を白 1、太陽を 0 にした開けた空の下でレンダーします。床のキャッチャーがそのまま AO になります。合成では次の式です（a0f186d）。
  ```
  catcher = catcher × (1 − AO_K × (1 − ao))      AO_K = 0.6
  ```
- **半影**：太陽 0.53° → 0.0093 × 距離。空はポータルの大きさで決まります。
- **ぼかし・不透明度**：手で決めたものはありません。

---

## 6. 反射とガラス

- **床の反射**（c224710）：
  1. `refl` モード。シーン全体（部屋・光・家具）を床面で鏡映し（z → −z）、家具だけを可視にしてレンダーします（RGBA）。
  2. 合成：
     ```
     floor = 光線が z=0 の室内（柱を除く）に当たる画素   (v3 はアイランドとキッチン壁の箱で遮られる光線を除外)
     F  = min(1.5 × (0.06 + 0.94 × (1 − cos)^5), 0.6)   (Schlick。タイルの研磨とコートを含めて 1.5 倍、上限 0.6)
     k  = F × floor
     rr, ra = GaussianBlur(refl RGB / α, σ = max(0.6, 2·scale))
     bgd = 写真 × catcher × (1 − k·ra) + k·rr          (鏡映した家具が、タイルがもともと映していたものと置き換わる)
     ```
- **既存の反射との二重化**：家具の映り込みがあるところだけ、`k·ra` の分だけ写真を減らします。
  - 写真の反射を推定して分ける処理（原宿 §8.2 のような処理）は**ありません**。
  - 影も、既存の反射を含んだ写真全体に掛かります。窓の映り込みが影の中で暗くなるのは、物理的には少し過剰です（既知の制限）。
- **ガラス・金属**（[`furniture.py`](../../furniture.py)）：
  - `glass()`：Transmission 1、roughness 0、IOR 1.52、色 sRGB(214, 232, 224)。layout N の Brasilia だけで、**最終の layout P にはありません**。
  - `metal()`：Metallic 1、roughness 0.35。
  - 透過して見える背景は、`film_transparent_glass=True` で写真が透けます。
  - キッチンのアイランドに置いた物（Échasse Bowl のスモークガラス、Interconnect）は 5050e24 で撤去しました。
- **窓ガラス**：モデル化していません（写真のまま）。

---

## 7. 色・合成・出力

| 段階 | 処理 |
|---|---|
| 写真 | JPEG を **sRGB とみなして**線形にする（`lin()`）。**ICC の変換はコードにない**。元写真が Display P3 だった場合、色の扱いが原宿と違う【要確認・元写真が欠落】 |
| CG | view transform **Standard**（トーンマップなし）、EXR 32bit ZIP。合成は線形 |
| 前景 | Blender の Combined（**乗算済み** RGBA）。`o = rgb + (1 − a) × bgd` |
| 写真から切り抜いた前景（v3） | `v3_matte.png` を σ0.8 でぼかし、写真で上書き：`o = o(1 − mt) + P·mt`（水栓・アイランド・キッチン壁） |
| 一番上のレイヤー（任意） | 天板の上の物とその影（`top.npy`、`topcatcher.npy`）。最終版では使っていない |
| 出力 | 線形 → sRGB → 8bit JPEG **q93**。粒状ノイズと縁の処理は**ない** |

レイヤーの順番（下から）：写真 × catcher（× AO）→ 床の反射の置き換え → 家具（over）→ 写真の matte → top。

---

## 8. 検証用の中間成果物

元写真・パス・`light.json` がすべて失われているので、**作れません**。
サイトの画像（家具なしと家具ありの 1086×1448 の組）で比べられるのは見た目だけです。

元データが見つかった場合のコマンド：

```bash
# (1) v3 の場合（S は geo.py / composite.py が参照するデータ置き場。今は旧セッションの固定パスなので書き換えが必要）
blender -b -P cg/composite.py -- v3 P final 1 128 $S/comp/v3 $S/t2/v3_light.json
blender -b -P cg/composite.py -- v3 P ao    1 64  $S/comp/v3_ao  $S/t2/v3_light.json
blender -b -P cg/composite.py -- v3 P refl  1 64  $S/comp/v3_refl $S/t2/v3_light.json
# final / ao は Compositor の File Output が <prefix>_combined_0001.exr と <prefix>_catcher_0001.exr を書く。
# refl は render.filepath に直接書く（<prefix>.exr）。AO として merge.py に渡したのが ao 実行のどちらのファイルか
# （catcher と推定）は記録がない【要確認】
for e in v3_combined_0001 v3_catcher_0001 v3_ao_catcher_0001 v3_refl; do blender -b -P cg/exr2npy.py -- $S/comp/$e.exr $S/comp/$e.npy; done
AO=$S/comp/v3_ao_catcher_0001.npy AO_K=0.6 python3 cg/merge.py $S/t2/v3.jpg $S/comp/v3_combined_0001.npy $S/comp/v3_catcher_0001.npy v3.jpg $S/comp/v3_refl.npy v3
# 層ごとに分けるには、merge.py の bgd・cat・ao・k·rr を個別に保存する（原宿の decompose_layers.py と同じ考え方）
```

サンプル数と scale は、コミットにもコードにも記録がありません【欠落】。上の 128 と 64 は仮の値です。

---

## 9. 原宿との違い（引き継ぐときの注意）

| 項目 | 浜松町 | 原宿 |
|---|---|---|
| 写真の色 | sRGB とみなす（ICC なし） | ICC で P3 → sRGB |
| トーンマップ | Standard | AgX MHC −1.5 |
| 光の決め方 | 太陽は床の縞への相関フィット。空と太陽の倍率は参照範囲 2 か所の連立方程式 | 写真から推定した固定値と、試行による照り返し灯 |
| 影 | Shadow Catcher を直接使い clip 0–1、写真全体に掛ける | 前景 / 空室の比で clip 0–4、拡散成分だけに掛ける。受け面マスクあり |
| 反射 | 鏡映シーン × Schlick、置き換え | 5 パス、既存の反射を推定して分ける、方向ごとの遮蔽 |
| 縁・ノイズ | なし | 周辺ほど強いぼかし、粒状ノイズ |
| 出力 | JPEG q93 | PNG（無損失）と JPEG q98 |
