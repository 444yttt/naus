---
document: 原宿3LDK 写真合成CG カット別Q&A
cut: p09
cut_description: TV側からバルコニー側の角（鋭角コーナー D0）を見る LDK
source_photo: "[release] handoff_dataset/images/photos/p09.jpg (3024x4032, Display P3)"
final_version: Z7（カメラ・光・合成式は Z と同一。違いは家具のみ）
repository: github.com/444yttt/naus
branch: codex/harajuku-3d-handoff-z
this_file: cg/handoff/technical_guide/cut_QA/harajuku_cut_p09_QA.md
written: 2026-12-15
---

# 原宿 p09：判断と実ファイルの引き継ぎ（Q&A）

この文書は、成功したカット **p09** について、次の4点を答えたものです。

1. 座標変換と最終カメラ
2. 固定点・捨てた点・検証点と許容誤差
3. 壁際の家具が写真では離れて見えた場合の判断
4. 遮蔽・接地影・窓への映り込みを個別に確認するためのパス

各回答は **【実際】**（実際にやったこと）、**【推奨】**（次にやるならこうする）、**【不明】**（記録がない）に分けています。

## ファイルの場所の表記（このフォルダの全ファイルで共通）

| 表記 | 意味 |
|---|---|
| `[repo] パス` | GitHub 444yttt/naus のブランチ `codex/harajuku-3d-handoff-z` 上の、リポジトリ直下からのパス |
| `[release] handoff_dataset/パス` | GitHub Release `harajuku-cg-handoff-z-2026-11-04` の分割 zip `Claude_handoff_project.zip.001–003` を結合・展開した中のパス（2.9 GB。sha256 は `[repo] cg/handoff/codex-2026-11-04-Z/release_parts.json`、展開は同じフォルダの `restore_release.py`） |
| `[images] パス` | 同じリポジトリのブランチ `harajuku-cg-images` 上のパス |
| `[消失]` | どこにも残っていない |

`[release]` の `handoff_dataset/` と `[repo] cg/handoff/codex-2026-11-04-Z/handoff_dataset/` は、スクリプトと小さな JSON が同じ内容です。画像・EXR・.blend は `[release]` にしかありません。

---

## ① 元写真からクロップ・歪み補正後までの座標変換と、最終カメラ

### 【実際】座標変換：クロップなし・歪み補正なし・解像度変更なし

| 段階 | 画像 | 座標の関係 | ファイル |
|---|---|---|---|
| 元写真 | 3024×4032、Display P3 の JPEG | 基準 | [release] `handoff_dataset/images/photos/p09.jpg` |
| ICC 変換 | 3024×4032、sRGB PNG | **恒等**（色だけ変換。画素位置は同じ） | [release] `handoff_dataset/images/photos_srgb/p09.png`（`[repo] cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_colour_V.py`） |
| 歪み補正 | なし（k1=k2=0）。レンズ検査の残差は RMS 2.12 px | 恒等 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_lens_check.py` の出力（再実行して一致） |
| 手で打つ点の作業座標 | 1368×1824 に縮小した画像 | **native = 作業座標 × 3024/1368（= 2.210526）を縦横とも**（縦横比が同じなので一様） | 制御点・マスク・レンズ検査の線分はすべてこの座標で書かれている |
| 前景レンダー | 3024×4032（100%）。Blender の border は x 0–1、y 0–0.60（下端から）、crop なし | 恒等。描画されるのは画像の行 1613–4031。実際に α>0 になったのは行 2188–4031 | [release] `handoff_dataset/out_Z/p09_full_foreground.png`、`p09_full_passes0001.exr` |
| 空室・反射・AO のパス | 1512×2016（50%） | ×2 で拡大（`cv2.resize` INTER_LINEAR）して 3024×4032 に戻す | [release] `handoff_dataset/out_Z/p09_background_passes0001.exr` ほか（④） |

画素座標と光線の変換式（ピンホール、歪みなし）：

```
q = R · (X − C);   u = f · q_x / q_z + 1512;   v = f · q_y / q_z + 2016
```

### 【実際】最終カメラ（Z から Z7 まで同じ値）

- 実ファイル：[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/p09_camera.json`（リポジトリにあります）。
- `out_Z2`、`out_Z4`、`out_Z5`、`out_Z7` の `p09_camera.json` も同じ値でした（f と C を比べて確認）。

```
W,H = 3024, 4032      f = 1799.6744787958708 px      主点 = (1512, 2016)（画像中心。主点の推定はしていない）
C   = (9.155850259886671, 4.397814498692244, 1.4485053958415186) m
R (world→OpenCV) = [[-0.6162011229088158,  0.7875588981855256,  0.006867169337904044],
                    [-0.01891422205482718, -0.006081006770012429, -0.999802617300397],
                    [-0.7873616883808707, -0.6162093826334228,  0.01864318708163383]]
k1 = k2 = 0           window_height_m = 2.486115036375903      revision = "T"
```

- Blender のカメラ：lens 21.42469597 mm、sensor 36 mm（HORIZONTAL）、shift (0, 0)、clip 0.03–200 m。
- 実ファイル：[release] `handoff_dataset/out_Z/p09_photo_scene.blend`。読み出した値は [repo] `cg/handoff/technical_guide/data/scene_p09.json`。
- 報告値と Blender の投影が一致するかは [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/camera_projection_consistency_Z2.py` で確認しています。許容 0.05 px で、assert により PASS が条件です。ただしこれは**内部の整合性の確認**で、建築に対する精度の確認ではありません。

### 【推奨】

- 次にやるなら、主点も推定に含めます（n03/n04 と同じ方法）。
- 歪みは、検査結果が RMS 2 px 程度なら今回と同じく補正なしで構いません。
- 縮小した作業座標で点を打つのはやめて、元の解像度で打ちます（今回は 1 px の打ち間違いが元画像で 2.2 px のずれになります）。

---

## ② 固定点（画像座標 ↔ 3D）、捨てた点、検証点と許容誤差

### 【実際】採用した制御点（6点、すべて当てはめに使用）

- 3D 座標は間取りのラスタから読んだ値です。world = ((px−24)/35.2, (473−py)/35.2)。窓の番号は鋭角の角 D0 から数え、**最初の短い1枚も数えます**。
- 実ファイル：[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_architecture_T.py`（obs の p09 行）、[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/p09_camera.json` の `architecture_controls`、[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/camera_fit_Z.json`。

| 点 | 3D [m] | 画像（1368 基準） | 画像（native） | 残差（1368 基準 / native） |
|---|---|---|---|---|
| D0 足元（床とガラスの角） | (0, 0, 0) | (865, 1050) | (1912.1, 2321.1) | 3.46 / 7.65 |
| D1 足元 | (0.5398, 1.3068, 0) | (950, 1066) | (2100.0, 2356.4) | 3.38 / 7.47 |
| D2 足元 | (1.4773, 3.8920, 0) | (1240, 1115) | (2741.1, 2464.7) | 2.32 / 5.14 |
| D0 窓上端 | (0, 0, h) | (865, 840) | (1912.1, 1856.8) | 3.92 / 8.67 |
| D1 窓上端 | (0.5398, 1.3068, h) | (950, 833) | (2100.0, 1841.4) | 3.59 / 7.94 |
| D2 窓上端 | (1.4773, 3.8920, h) | (1240, 800) | (2741.1, 1768.4) | 2.40 / 5.30 |

- native の RMS は **7.15 px**、最大 8.67 px です（`camera_fit_Z.py` を再実行して一致）。
- h = 2.486 m は、p03・p09・u2・p01・p13 の5枚を**一度に当てはめたときの共通の未知数**です。
- 当てはめの条件（`photo_architecture_T.py` の residual と bounds）：
  - 画素残差は ÷3 で正規化し、soft_l1（f_scale 3）。
  - 回転は消失点から求めた初期値へ弱く拘束（σ 0.035 rad）。
  - カメラ高さは S 段階の値へ（σ 0.20 m、範囲 0.6–2.1 m）。
  - log f は初期値へ（σ 0.15、範囲 0.6–1.6 倍）。
  - h は 2.4 ± 0.2（範囲 2.1–2.8）。

### 【実際】捨てた点・置き換えた点とその理由

| 内容 | 理由 | 根拠 |
|---|---|---|
| S 段階の床の基準点 p09 (847, 1046)（1368 基準）→ T で (865, 1050) を D0 足元として使用 | T で窓を「鋭角の角から、最初の短い1枚も含めて」数え直した。**p09 について個別の理由は記録がない【不明】**。台帳にある同じ数え直しの例は、u2 の最初の柱を D1 → D2、p01 の中央を D3 に直したもの | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_calibrate.py` 90行目、[repo] [release] `handoff_dataset/out/photo_geometry_T/PHOTO_RANGE_REGISTER.md`（写し：[repo] `cg/handoff/technical_guide/data/cut_evidence/PHOTO_RANGE_REGISTER.md`） |
| 床の模様の自動照合（`photo_floor_matching_T.py`、`floor_matches.json`） | 「一致が乏しく、床の反射を拾う組もあった」ため、位置を決める根拠には使わない | 同上の台帳 |

### 【実際】当てはめに使わなかった検証点と許容誤差

| 検証 | 値 | 許容誤差 |
|---|---|---|
| バルコニー窓の上端の線（手で指定、端点 [[0,680],[774,826]]、1368 基準）の方向のずれ | 1.35 px（native 約 3.0 px） | **事前に決めた閾値はない【不明】** |
| まっすぐなはずの建築の線5本（レンズ検査） | RMS 2.12 px | 閾値の記録なし。補正しないという判断の材料に使っただけ |
| 建築の RMS の目標（受け入れ条件 13） | 7.15 px | 目標 **7 px 以下**。`target_7px_pass: false`。ユーザーが「値と理由を記録」する形で受け入れた（Z2） |

- 注意：台帳に「窓の上下端は合わせ込みに使った点。独立した検証点ではない」とあります。p09 の**独立した検証は上の線1本だけ**です。

### 【推奨】

- 合わせ込みに使わない検証点を、奥行きの違う位置に3点以上確保します。例：アイランドの角、梁の下端、TV 壁と床の角。
- 許容誤差は、**当てはめる前に**「native の RMS 以下」などと決めておきます。
- 間取りがラスタからの読み取りなので、実測（レーザー距離計）が1本でもあれば、全体の縮尺の誤差を消せます。

---

## ③ 壁際で「モデルでは接しているのに写真では離れて見える」とき、何を直すと判断したか

### 【実際】

- **p09 で、壁際の家具についてこの判断をした記録はありません【不明】。**
- 原宿全体で、近い判断の記録が残っているものを挙げます。

| 起きたこと | 直したもの | 判断の根拠 | ファイル |
|---|---|---|---|
| テーブルの短辺とアイランドの間に 417 mm の隙間（ユーザーは接触を指示） | **家具の配置**（モデルの位置）。回転 0.375°＋移動 (0.094, 0.411) m で、隙間は 2 mm になった | 建築とカメラは変えない（"unchanged architecture"）。隙間は 3D の最近接距離で測った | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/acceptance_results_Z2.json` 項目1、`report_Z2.md` |
| 写真の上でテーブルとアイランドの間が大きく開いて見えた（U 段階の記録） | **カメラの対応点**（T 段階で u2/p01 の窓の柱を1本先にずらしていたのを U で撤回） | 「写真上で大きく開いていた隙間はカメラ推定の不整合」。キッチン手前の角も使うと、T の仮説では誤差が大きくなった | [release] `handoff_dataset/out/photo_geometry_U/NEW_PHOTO_REGISTER.md`（写し：[repo] `cg/handoff/technical_guide/data/cut_evidence/U_NEW_PHOTO_REGISTER.md`） |
| 廊下側の代理物 Hall_return が TV 壁の端を誤って隠していた | **遮蔽の代理物**（カメラから外した） | 「実際の建具は写真が持っている。確認できていない代理物で遮蔽しない」 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_render_V.py` 80–83行目 |
| p13 のキッチン天板を四角形にしていた（実際は五角形） | **建築の寸法・形状**（T で五角形に戻した） | 間取りと写真の折れ点が合わない | [release] `handoff_dataset/out/photo_geometry_T/PHOTO_RANGE_REGISTER.md`（写し：[repo] `cg/handoff/technical_guide/data/cut_evidence/PHOTO_RANGE_REGISTER.md`） |
| u2 の柱の番号違い | **カメラの対応点**（数え直して再当てはめ） | 窓の枚数を数えると合わない | 同上 |
| u2 で家具の端が床マスクの外に 8.2 / 9.8 px はみ出した | **何も直さず**、許容 10 px を設定（測ったあとに設定したことを明記） | u2 のカメラ RMS 18.2 px より小さい誤差は、マスクを直す理由にならない | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/contact_tolerance_Z2.json` |

全体を通した方針（台帳に記載）：**「画像ごとの見栄えで家具を動かさない」**。家具の配置は全視点で共通です。

### 【推奨】判断の順番（測ってから直す）

1. **建築の線を投影して確かめる**：その壁と床の交線（モデル）を写真に投影し、写真に写っている壁の足元の線と比べます。
   - ずれが、そのカットのカメラ RMS（p09 なら 7 px）を超える → **カメラか建築寸法**。どちらかは、ほかの視点で同じ壁がずれているかで分けます（全視点でずれる → 寸法、そのカットだけ → カメラ）。
2. 建築の線は合っているのに家具だけ離れて見える → 3D で家具と壁の最近接距離を測ります。
   - 0 でなければ **配置**を直します（全視点に効きます）。
3. 3D では 0 なのに、写真上で隙間が見える → **合成マスクと影**を疑います。
   - 壁の Shadow Catcher の範囲（受け面マスク 06c が壁まで届いているか）。
   - 接地 AO が壁で受けられているか（AO は床とアイランドにしか割り当てていない）。
   - 縁のぼかし（σ0.65）。
4. どれを直したかと、測った値を記録します。見た目だけを理由に、1枚の写真のために直すことはしません。

---

## ④ 奥の家具の遮蔽・接地影・窓への映り込みを個別に確認するためのパス・マスクと合成順

### 【実際】パスとマスク（p09、保存場所・実数つき）

| 目的 | パス / マスク | 設定 | 保存場所 |
|---|---|---|---|
| **遮蔽**（既存の建築の後ろの家具） | 前景の α。カメラから見える Shadow Catcher（LDK_floor、TV_back_wall、Kitchen_wall、Kitchen_top_wall、Kitchen_wall_counter、Existing_island_plan_proxy）が、後ろの家具を α=0 で隠す。家具どうしの遮蔽はレンダーで自動的に処理される。**別の遮蔽マスクは作っていない** | 100%、24 spp、adaptive 0.02、OIDN | [release] `handoff_dataset/out_Z/p09_full_foreground.png`（16bit、straight α）、`p09_full_alpha.png`、EXR の IndexOB / IndexMA / Position（**合成では使っていない**）。分解：[images] `layers_p09_Z/06a_mask_furniture_alpha.png` |
| 落ち影 | 前景の Shadow Catcher ÷ 空室の Shadow Catcher | 空室は 50%、8 spp（最小 4）。base<0.05 は 1、clip 0–4、受け面マスクの中だけ | [release] `handoff_dataset/out_Z/p09_full_passes0001.exr`、`handoff_dataset/out_Z/p09_background_passes0001.exr` → [images] `layers_p09_Z/04*` |
| **接地影** | AO（距離 0.10 m、32 サンプル）÷ 空室 AO | 50%。家具ありは 24 spp、空室は 8 spp。empty>0.05 のところだけ割る。係数 0.70 × 受け面 | [release] `handoff_dataset/out_Z/p09_full_contact_AO_passes0001.exr`、`handoff_dataset/out_Z/p09_full_contact_AO_empty_passes0001.exr` → [images] `layers_p09_Z/03*`、受け面 `06c` |
| 床への映り込み | 5パス（furniture、opacity、environment、environment_occluded、white_reference） | 50%。48 / 40 / 48 / 48 / 8 spp | [release] `handoff_dataset/out_Z/p09_full_floor_reflection_*_passes0001.exr`、`handoff_dataset/out_Z/p09_full_reflection_unprem(.exr/_agx.png)`、`handoff_dataset/out_Z/p09_full_reflection_fit.json` → [images] `layers_p09_Z/05*`、`06b`、`06d`、`06e` |
| **窓（ガラス）への映り込み** | **作っていない**。窓ガラスはモデル化しておらず、窓の部分は写真の画素のまま（効果マスクの外）。窓に家具が映るパスはない | – | – |

### 【実際】実行順と合成順

実行順（[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/run_shot_Z7.sh`。Z も同じ構成）：

```
1 render_Z7.py p09                → 前景（100%）
2 render_Z7.py p09 --background   → 空室（50%）
3 photo_floor_reflection_Z7.py    → 反射5パス
4 photo_contact_Z7.py             → AO と空室 AO
5 transform_reflection_Z7.py      → 非乗算化 → AgX
6 photo_composite_Z7.py p09 full  → 合成
```

合成順（線形）：

1. 写真 → 既存の反射を推定して分ける。p09 は較正分岐、gain 2.205、corr 0.1296。
2. 拡散成分 × min(落ち影, 接地影)
3. ＋ 既存の反射 × (1 − 遮蔽 × 床マスク)
4. ＋ 床への映り込み × 床マスク
5. 前景を α で over
6. sRGB に変換
7. 粒状ノイズ（σ 1.25/255 × α）

個別に確認するには、[repo] `cg/handoff/technical_guide/scripts/decompose_layers.py`（実行例：`python3 decompose_layers.py out_Z p09 <出力先>`、handoff_dataset で実行） で 22 枚に分けます。分けたものをもう一度合成すると、納品画像との差は 50 px が ±1/255 でした（再実行して一致）。

### 【推奨】足りないものを足すなら

- **遮蔽の確認**：EXR にはすでに IndexOB と IndexMA があります（Cryptomatte のパス自体は出していません）。これを使って、「既存の建築の代理物が家具を隠している画素」= 前景の α が 0 で、空室なしの家具単体の α が 1 の画素、をマスクとして出します。家具単体のレンダー（代理物をカメラから外したもの）を 1 本追加すれば作れます。
- **窓への映り込み**：
  1. まず元写真の窓に室内が映っているかを確認します。昼間の p09 では、窓に室内はほとんど映っていません【未測定】。
  2. 必要なら、ガラス面の代理物（IOR 1.52、光沢だけ）で「家具が窓に映った輝度」と「家具の被覆」の2パスを作ります。
  3. 窓の領域マスクの中で、床と同じ式（既存の反射を推定し、遮蔽して足す）で合成します。
- **接地影**：壁際の家具の場合、AO は壁にも割り当てます（今は床とアイランドだけ）。
