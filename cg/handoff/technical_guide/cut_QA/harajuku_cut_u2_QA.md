---
document: 原宿3LDK 写真合成CG カット別Q&A
cut: u2
cut_description: LDK のダイニング側。斜めの窓の列（D1〜D4）と既存アイランドを横長で見る。カメラ誤差が最も大きいカット
source_photo: "[release] handoff_dataset/images/photos/u2.jpg (5712x4284 横長, Display P3)"
final_version: Z7（カメラ・光・合成式は Z と同一。違いは家具のみ）
difficulty: カメラ残差 RMS 18.2 px（目標 7 px 未達）。窓とアイランドの両方を拘束点に使い、間取りの概算どうしが食い違う
repository: github.com/444yttt/naus
branch: codex/harajuku-3d-handoff-z
this_file: cg/handoff/technical_guide/cut_QA/harajuku_cut_u2_QA.md
written: 2026-12-15
---

# 原宿 u2：判断と実ファイルの引き継ぎ（Q&A）

答える4点：

1. 座標変換と最終カメラ
2. 固定点・捨てた点・検証点と許容誤差
3. 壁際・アイランド際の家具が離れて見えた場合の判断
4. 遮蔽・接地影・窓への映り込みのパス

各回答は **【実際】**（実際にやったこと）、**【推奨】**（次にやるならこうする）、**【不明】**（記録がない）に分けています。

## ファイルの場所の表記（このフォルダの全ファイルで共通）

| 表記 | 意味 |
|---|---|
| `[repo] パス` | GitHub 444yttt/naus のブランチ `codex/harajuku-3d-handoff-z` 上の、リポジトリ直下からのパス |
| `[release] handoff_dataset/パス` | GitHub Release `harajuku-cg-handoff-z-2026-11-04` の分割 zip `Claude_handoff_project.zip.001–003` を結合・展開した中のパス（2.9 GB。sha256 は `[repo] cg/handoff/codex-2026-11-04-Z/release_parts.json`、展開は同じフォルダの `restore_release.py`） |
| `[images] パス` | 同じリポジトリのブランチ `harajuku-cg-images` 上のパス |
| `[消失]` | どこにも残っていない |

`[release]` の `handoff_dataset/` と `[repo] cg/handoff/codex-2026-11-04-Z/handoff_dataset/` は、スクリプトと小さな JSON が同じ内容です。画像・EXR・.blend は `[release]` にしかありません。以下、`[repo]` のデータセットのパスは `cg/handoff/codex-2026-11-04-Z/handoff_dataset/` から全部書きます。

---

## ① 座標変換と最終カメラ

### 【実際】座標変換：クロップなし・歪み補正なし

| 段階 | 画像 | 座標の関係 | ファイル |
|---|---|---|---|
| 元写真 | 5712×4284 | 基準 | [release] `handoff_dataset/images/photos/u2.jpg` |
| ICC（P3 → sRGB、relative colorimetric） | 5712×4284 | 恒等 | [release] `handoff_dataset/images/photos_srgb/u2.png`。作り方：[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_colour_V.py` |
| 歪み補正 | なし。レンズ検査の残差 RMS 3.32 px | 恒等 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_lens_check.py`（線分は 1824 幅基準） |
| 手で打った点の作業座標（**3種類が混在**） | 1368 幅：制御点、影の受け面の追加多角形 → ×4.175439<br>1428 幅：床マスク → ×4.0<br>1824 幅：レンズ検査の線分、S 段階の床 → ×3.131579 | どれも縦横同じ倍率 | 各スクリプトに直接書いてある（②、④） |
| 前景レンダー | 5712×4284、100%、border y 0–0.62（下端から）、crop なし | 恒等。描画は行 1628–4283、α>0 は行 2227–4283 | [release] `handoff_dataset/out_Z/u2_full_foreground.png`、`handoff_dataset/out_Z/u2_full_passes0001.exr` |
| 50% のパス | 2856×2142 | ×2 で線形補間して戻す | ④ |

### 【実際】最終カメラ

実ファイルは [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/u2_camera.json` です。当てはめの記録は同じフォルダの `native_edge_camera_u2.json`（採用した `square_pixels` と、採用しなかった `effective_aspect` の両方）にあります。

```
W,H = 5712, 4284     f = 4086.0775713112043 px
主点 = (2998.8, 2090.674106050087)       ← 中心 (2856, 2142) から (+142.8, −51.3) px
C = (7.978637768495293, 1.5759256116857967, 1.4399731748890245) m
R (world→OpenCV) = [[ 0.4804878532886505,  0.8769452571868896,  0.009917101822793484],
                    [ 0.051638294011354446, -0.01700114831328392, -0.998521089553833],
                    [-0.8754797577857971,  0.4802893102169037, -0.05345277115702629]]
k1 = k2 = 0     window_height_m = 2.486115036375903     revision = "Y"
Blender: lens 25.75258974 mm, sensor 36 (HORIZONTAL), shift_x = −0.025, shift_y = −0.008985626
```

- 当てはめのスクリプトは [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/calibrate_u2_native_conservative_Y.py` です。
  - 9 パラメータ（回転3、位置3、log f、主点 x/y を W に対する割合で）。
  - 範囲：回転 ±0.15 rad、位置 ±1 m、f ×0.7–1.3、主点 ±0.025 W。
  - 普通の最小二乗で、頑健化も事前分布もありません。
- **注意【実際】**：主点 x は **範囲の上限 +0.025 W に張り付いています**（shift_x = −0.025）。範囲を広げた診断（[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/calibrate_u2_native_Y.py`、出力は [release] `handoff_dataset/out_Y/native_edge_camera_u2_wide_bounds.json`、写し [repo] `cg/handoff/technical_guide/data/cut_evidence/`）では RMS 17.11 px でした。それでも採用はしていません。記録の文言は「Wide-bound 17.114/.5m camera shift rejected」で、RMS が 1 px 下がる代わりにカメラ位置が約 0.5 m 動くため、と読めます（[repo] `cg/handoff/technical_guide/data/cut_evidence/WORK_STATUS_Y.md`）。

### 【推奨】

- 主点が範囲の端に張り付いたカメラは、範囲を広げた解と並べて、建築の検証点（今は**ない**。床の線の向きだけ）で比べてから決めます。
- 作業座標は元の解像度の1種類にそろえます。u2 は 3 種類の倍率が混ざっていて、取り違えの危険が一番大きいカットです。

---

## ② 固定点・捨てた点・検証点と許容誤差

### 【実際】採用した制御点（11点、すべて当てはめに使用）

- 3D の座標は間取りのラスタ（35.2 px/m）、h = 2.486 m、アイランド天板 z = 0.91 m（概算）です。
- 画像座標は元の解像度です。7–10 は元写真の直線の交点で測り直した値です。

| # | 点 | 3D [m] | 画像 native（当初 → 採用） | 残差 [px] |
|---|---|---|---|---|
| 0 | D1 足元 | (0.5398, 1.3068, 0) | (580.4, 2768.3) | 8.30 |
| 1 | D1 窓上端 | (0.5398, 1.3068, 2.486) | (551.2, 1164.9) | 8.69 |
| 2 | D2 足元 | (1.4773, 3.8920, 0) | (2350.8, 2734.9) | 16.13 |
| 3 | D2 窓上端 | (1.4773, 3.8920, 2.486) | (2346.6, 1215.1) | 16.31 |
| 4 | D3 足元 | (2.4148, 6.4773, 0) | (3912.4, 2705.7) | 21.69 |
| 5 | D3 窓上端 | (2.4148, 6.4773, 2.486) | (3945.8, 1277.7) | 16.30 |
| 6 | D4 窓上端 | (3.3523, 9.0625, 2.486) | (5332.0, 1319.4) | 15.47 |
| 7 | アイランド天板の角 A | (3.8352, 6.9034, 0.91) | (4739.1, 2233.9) → (4742.8, 2222.9) | 21.76 |
| 8 | アイランド天板の角 B | (4.8295, 6.5625, 0.91) | (5244.4, 2304.8) → (5257.0, 2294.0) | 20.06 |
| 9 | アイランド足元 A | (3.8352, 6.9034, 0) | (4730.8, 2860.2) → (4717.1, 2845.2) | 26.33 |
| 10 | アイランド足元 B | (4.8295, 6.5625, 0) | (5236.0, 3048.1) → (5218.6, 3041.1) | 20.48 |

- RMS は **18.18 px**、最大 26.33 px（5712 幅に対して 0.3〜0.5%）です。
- 段階ごとの RMS：W 21.0 → X 17.9 → Z 18.2。
- 出典：[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/camera_fit_Z.json`（`comparison`）。`camera_fit_report_Z.py` を 2026-12-15 に再実行し、JSON が完全に一致しました。
- 7–10 の測り直しの方法（`calibrate_u2_native_conservative_Y.py`）：
  1. 元写真の線分（[release] `handoff_dataset/out_Y/u2_island_edge_segments.json`、`u2_B_top_edge_segments.json`。写し：[repo] `cg/handoff/technical_guide/data/cut_evidence/`）に `cv2.fitLine` で直線を当てます。
  2. 天板の線と側面の線、床の前の線と縦の線、の交点を角とします。
  3. カメラの投影は点の選び方に使っていません。

### 【実際】捨てた点・撤回した仮説・採用しなかった案

| 内容 | 判断 | 理由（記録の文言） | 出典 |
|---|---|---|---|
| T 段階で、最初に見える柱を D2 とした（窓の数え直し） | **U で撤回**し、D1 に戻した | 「旧T は窓だけの合わせ込みを過信し、u2/p01 の支柱を一つ先へずらした。キッチンの手前の角も使うと、この仮説は大きな誤差を生む」 | [repo] `cg/handoff/technical_guide/data/cut_evidence/U_NEW_PHOTO_REGISTER.md` |
| 点を削除すること | **していない**（「no rejected observations」） | 測り直しは「点を消すのではなく、特徴の位置の訂正」 | `native_edge_camera_u2.json` の status、[repo] `cg/handoff/technical_guide/data/cut_evidence/WORK_STATUS_Y.md` |
| 画素の縦横比を自由にする（effective_aspect） | 不採用 | 範囲を絞った解で RMS 13.09、広げた解で 9.86 まで下がるが「New Y uses pinhole 9 only」。**不採用の理由は記録にない【不明】**（スマホの画素は正方形なので、縦横比 2.4% は物理的に不自然、という判断と推測される） | 同上、`native_edge_camera_u2.json` |
| レンズ歪み（Brown）だけで合わせる | 不採用 | 13.16 px までしか下がらず、パラメータが範囲の端に張り付いた。「過剰な歪みを強制しない」 | `WORK_STATUS_Y.md` |
| 窓の柱の間隔・高さを変える（建築の変更） | 不採用 | u2 の RMS は下がるが、**独立に固定した p01/p09 のカメラ側が悪化**する | 同上 |
| アイランドの高さ・角の位置を 1 つの値で合わせる | 不採用 | 診断のみ。「Y では部屋の形を変えない」 | 同上 |

### 【実際】検証点と許容誤差

| 項目 | 値 | 許容 |
|---|---|---|
| 当てはめに使わない**床の長い線の向き**（フローリングの目地・木目。実測の印ではない） | X 方向 4 本：端点 RMS 2.42 px（W カメラ 3.02 → 最終 2.42）<br>Y 方向 10 本：2.20 px（W 2.42 → 2.20）。**線は W カメラの向きで選んで固定したもの**で、完全な独立ではない | **許容値の記録なし【不明】** |
| 当てはめに使わない建築の点（窓・壁の角など） | **u2 にはない**（建築の独立した検証は p09 と p13 だけ） | – |
| 7 px 目標（受け入れ条件13） | 18.18 px で **FAIL**。記録して受け入れ | 7 px |
| 床マスクからの家具のはみ出し（Linha の脚） | 8.20 px と 9.79 px | **10 px**（最初の提案は 6 px。測ったあとに 10 px に決めたことを開示し、ユーザーが承認） |
| 報告したカメラと Blender の投影の一致 | 0.05 px 以内 | 0.05 px（内部の整合性だけ） |

出典：はみ出し [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/contact_tolerance_Z2.json`、床の線 [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Y/floor_direction_validation.json`（作り方 [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/floor_direction_validation_Y.py`）

### 【推奨】

- u2 のように窓とアイランドの両方を使う場合は、まず**間取りの中で窓とアイランドの相対位置**を実測します（1 本の実測で、18 px の大半の原因が分かるはずです）。
- 建築の検証点を 3 点以上、当てはめの前に決めておきます。例：斜めの窓の床側の線、キッチン壁の稜線、天井の梁。

---

## ③ 壁際・アイランド際の家具が離れて見えた場合の判断

### 【実際】u2 で記録が残っている判断

| 起きたこと | 直したもの | 理由 | 出典 |
|---|---|---|---|
| ダイニングテーブルとアイランドの間が、写真上で大きく開いて見えた | **カメラ（窓の対応点）**。T の柱のずらしを U で撤回 | 「写真上で大きく開いていた隙間はカメラ推定の不整合」 | [repo] `cg/handoff/technical_guide/data/cut_evidence/U_NEW_PHOTO_REGISTER.md` |
| 図面の上でもテーブルとアイランドの間に 417 mm（約 419 mm）あった。ユーザーは接触を指示 | **家具の配置**（全視点共通）。回転 0.375°＋移動 (0.094, 0.411) m → 隙間 2 mm | 建築とカメラは変えない。3D の最近接距離で判定 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/acceptance_results_Z2.json` 項目1 |
| カメラ残差 18 px が残る | **建築を変えない**。カメラも「範囲を広げた解」に替えない | 建築を変えると p01/p09 が悪化する。間取りは概算と明記 | `WORK_STATUS_Y.md` |
| Linha の脚が床マスクの外に 8–10 px | **マスクを直さない**。許容 10 px | カメラ RMS 18 px より細かい境界は、それより厳しい精度を求めることになる | `contact_tolerance_Z2.json` |

全体の方針：「画像ごとの見栄えで家具を動かさない」（[repo] `cg/handoff/technical_guide/data/cut_evidence/PHOTO_RANGE_REGISTER.md`）。

### 【推奨】判断の順番

1. 壁と床の交線、アイランドの足元の線を写真に重ね、そのカットの RMS（u2 は 18 px）と比べます。
2. RMS を大きく超えるずれ、または**全視点で同じ方向**にずれる → 間取りの寸法を疑います（実測を取る）。そのカットだけのずれ → カメラを疑います。
3. 線は合っているのに家具だけ離れて見える → 3D の最近接距離を測って、配置を直します（全視点に効きます）。
4. 3D で 0 なのに隙間が見える → 受け面マスク（壁やアイランドまで届いているか）と、接地 AO の割り当て（今は床とアイランドの代理物だけ）を確認します。

---

## ④ 遮蔽・接地影・窓への映り込みのパス（u2 はパスが release に残っている）

### 【実際】パスとマスク

| 目的 | 内容と実数 | ファイル |
|---|---|---|
| **遮蔽**（アイランドの後ろの家具など） | カメラから見える Shadow Catcher の代理物（LDK_floor、Kitchen_wall、Kitchen_wall_counter、Existing_island_plan_proxy ほか）が、後ろの家具を α=0 にする。**別の遮蔽マスクはない**。100%、24 spp | [release] `handoff_dataset/out_Z/u2_full_foreground.png`（16bit、straight α）、`handoff_dataset/out_Z/u2_full_alpha.png`、`handoff_dataset/out_Z/u2_full_passes0001.exr`（IndexOB・IndexMA・Position あり、合成では未使用） |
| 落ち影 | 前景 ÷ 空室の Shadow Catcher。空室は 50%、8 spp。clip 0–4。base<0.05 の画素は u2 では 0。係数の最小 0.00115 | `handoff_dataset/out_Z/u2_full_passes0001.exr`、`handoff_dataset/out_Z/u2_background_passes0001.exr` |
| **接地影** | AO 0.10 m / 32 サンプル、24 spp。空室 AO は 8 spp。係数 0.70。係数の最小 0.30 | `handoff_dataset/out_Z/u2_full_contact_AO_passes0001.exr`、`handoff_dataset/out_Z/u2_full_contact_AO_empty_passes0001.exr` |
| 床への映り込み | 5 パス、50%。**u2 は「保守」分岐**：相関 0.099 < 0.12 のため、既存の反射 = 写真 × clip(white×3, .18, .72)、遮蔽は幾何的な被覆率だけ（方向ごとの遮蔽なし） | `handoff_dataset/out_Z/u2_full_floor_reflection_{furniture,opacity,environment,environment_occluded,white_reference}_passes0001.exr`、`handoff_dataset/out_Z/u2_full_reflection_fit.json`（写し：[repo] `cg/handoff/technical_guide/data/cut_evidence/u2_full_reflection_fit.json`） |
| 床マスク | 1428 幅：[[0,698],[1180,671],[1177,718],[1306,761],[1428,744],[1428,1071],[0,1071]] ×4.0、Gaussian 5×5 σ0.8。**アイランドが床に映った部分も床に含める**（W 段階） | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_common_W.py` |
| 影の受け面 | 床マスク＋1368 幅の [[1135,535],[1256,552],[1368,531],[1368,712],[1254,730],[1133,685]] ×4.175439（アイランドの前面。X 段階） | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_common_X.py` |
| **窓への映り込み** | **作っていない**。窓ガラスはモデル化しておらず、窓は写真の画素のまま | – |
| 粒状ノイズ | σ 0.65/255（下限に張り付き） | `handoff_dataset/out_Z/u2_full_camera_grain.json` |

### 【実際】層ごとの分解（2026-12-15 作成、再実行して一致）

- [images] `layers_u2_Z/`（5712×4284、22 枚＋`layers.json`）。統計の写し：[repo] `cg/handoff/technical_guide/data/layers_u2.json`。
- 作り方：[repo] `cg/handoff/technical_guide/scripts/decompose_layers.py`。handoff_dataset で `python3 decompose_layers.py out_Z u2 <出力先>` を実行します（約 1 分）。
- 結果：
  - 作り直した最終画像と [release] `handoff_dataset/out_Z/u2_full_composite.png` の差は、24,470,208 px 中 **140 px が ±1/255**。
  - 効果マスクの外で写真と比べた差は、最大 1/255、平均 3.75e-5。

### 実行順と合成順

- 実行順は [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/run_shot_Z7.sh` です（前景 → 空室 → 反射5パス → AO → AgX → 合成）。Z7 のパスは【消失】で、Z のパスだけが release にあります。
- 合成順（線形）：
  1. 写真から既存の反射を分ける
  2. 拡散成分 × min(落ち影, 接地影)
  3. ＋既存の反射 × (1 − 被覆 × 床マスク)
  4. ＋床への映り込み
  5. 前景を over
  6. sRGB に変換
  7. ノイズ

### 【推奨】

- u2 は斜めの窓が画面の大部分を占めます。窓への映り込みの要否は、元写真の窓に室内（既存のアイランドや照明）が映っているかを原寸で確認して決めます【未確認】。
- 必要なら、ガラスの代理物（IOR 1.52、光沢だけ）で「家具の映り込み」と「被覆」の2パスを作り、窓の領域マスクの中で床と同じ式で合成します。
- 「保守」分岐に落ちているので、床の既存の反射は推定ではなく固定の割合です。窓の映り込みが強い床で家具の映り込みが弱く見えるときは、ここを疑います。
