---
document: 原宿3LDK 写真合成CG カット別Q&A
cut: p13
cut_description: キッチン側から奥（D4〜D6 の窓）を縦位置で見る。五角形のアイランド天板が手前に大きく入る
source_photo: "[release] handoff_dataset/images/photos/p13.jpg (3024x4032 縦長)"
final_version: Z7（カメラ・光・合成式は Z と同一）。最終画像 [images] renders/05_p13.jpg
difficulty: アイランドの形を四角形から五角形に直した。手打ちの角の点が3つ間違っていた。点灯したダウンライトが8灯。Z 以降のパスは失われている
repository: github.com/444yttt/naus
branch: codex/harajuku-3d-handoff-z
this_file: cg/handoff/technical_guide/cut_QA/harajuku_cut_p13_QA.md
written: 2026-12-15
---

# 原宿 p13：判断と実ファイルの引き継ぎ（Q&A）

答える4点：

1. 座標変換と最終カメラ
2. 固定点・捨てた点・検証点と許容誤差
3. 家具が離れて見えた場合の判断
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
| 元写真 | 3024×4032 | 基準 | [release] `handoff_dataset/images/photos/p13.jpg` |
| ICC（sRGB へ） | 3024×4032 | 恒等 | [release] `handoff_dataset/images/photos_srgb/p13.png`。作り方：[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_colour_V.py` |
| 歪み補正 | **なし**。レンズモデルを入れると RMS 7 px 未満にはなるが、写真の黒い枠の直線（当てはめに使っていない長い梁の縁）の残差が 0.263 → 1.861 px に**悪化**するため不採用 | 恒等 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Y/native_lens_edge_validation.json` |
| 手で打った点の作業座標 | **1368 幅**（×2.210526）：制御点（T 段階）、ダウンライトの位置、床・受け面の多角形 | 縦横同じ倍率 | 各スクリプトに直接書いてある |
| 前景レンダー | 3024×4032、100%、border y 0–0.62、crop なし | 恒等 | 【消失】（Z のパスは release にない。④） |

### 【実際】最終カメラ

実ファイルは [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/p13_camera.json` です。当てはめの記録は同じフォルダの `native_edge_camera_p13.json` にあります。

```
W,H = 3024, 4032     f = 1629.8307795715884 px
主点 = (1555.3230302584764, 1993.014794639036)     ← 中心 (1512, 2016) から (+43.3, −23.0) px
C = (5.4013162442866, 5.2502749289905974, 1.317767743395758) m
R (world→OpenCV) = [[ 0.9516772031784058,  0.3070661127567291, -0.0045729163102805614],
                    [-0.015436607412993908, 0.03295944631099701, -0.9993376731872559],
                    [-0.30671194195747375, 0.9511174559593201,  0.03610680252313614]]
k1 = k2 = 0     window_height_m = 2.486115036375903     revision = "Y"
Blender: lens 19.40275 mm, sensor 36 (HORIZONTAL), shift_x = −0.014326, shift_y = −0.007601
```

- 当てはめのスクリプトは [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/calibrate_native_edges_Y.py` です。
  - 9 パラメータ。範囲：回転 ±0.15 rad、位置 ±1 m、f ×0.7–1.3、主点 ±0.05 W。
  - **主点はどの範囲の端にも張り付いていません**（u2 と違う点）。
- 同じ JSON の `island_top` キーは T 段階の古い4点です（B の画素が 2531.05 で、最終の 2520.0 と違う）。**今どこで使われているかは【不明】**。最終カメラの当てはめには `measurement_audit` 側の 11 点を使っています。
- 古いカメラとの違い：out_X の p13 カメラ（[release] `handoff_dataset/out_X/p13_camera.json`）は f 1621.03、C (5.3895, 5.2464, 1.3259)、主点 (1547.2, 1985.3) です。
  - 受け入れ項目15の「W との差 0.378」は、位置・レンズ・シフトの単位が混ざった数値です。メートルや px として読んではいけない、と記録にあります（[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/WORK_STATUS_Z.md` 77 行目）。

### 【推奨】

- p13 は、アイランドの角を直線の交点で測り直して RMS が半分になったカットです。次も「手で点を打つ」のではなく、**元写真の直線の交点**で角を決めます。

---

## ② 固定点・捨てた点・検証点と許容誤差

### 【実際】採用した制御点（11点、すべて当てはめに使用）

- 3D の座標は間取りのラスタ、h = 2.486 m、天板 z = 0.91 m です。
- アイランドの角 A〜E は [repo] `cg/handoff/technical_guide/harajuku.md` と同じ記号です（A (3.8352, 6.9034)、B (4.8295, 6.5625)、C (5.4545, 8.2670)、D (5.4545, 10.0284)、E (5.0284, 10.1989)）。
- 画像座標は元の解像度です。

| # | 点 | 3D [m] | 画像 native（当初 → 採用） | 残差 [px] |
|---|---|---|---|---|
| 0 | D4 窓上端 | (3.3523, 9.0625, 2.486) | (1255.6, 1607.1) | 3.41 |
| 1 | D5 窓上端 | (4.2898, 11.6477, 2.486) | (1783.9, 1757.4) | 1.84 |
| 2 | D6 窓上端 | (4.8295, 13.0398, 2.486) | (1943.1, 1792.7) | 9.62 |
| 3 | 天板 A | (3.8352, 6.9034, 0.91) | (773.7, 2376.3) | 6.20 |
| 4 | 天板 B | (4.8295, 6.5625, 0.91) | (1392.6, 2520.0) | 4.95 |
| 5 | 天板 C | (5.4545, 8.2670, 0.91) | (2122.1, 2298.9) → **(2125.5, 2290.4)** | 10.56 |
| 6 | 天板 D | (5.4545, 10.0284, 0.91) | (2097.8, 2190.6) → **(2110.7, 2201.5)** | 8.15 |
| 7 | 天板 E | (5.0284, 10.1989, 0.91) | (1905.5, 2197.3) → **(1944.8, 2193.1)** | 7.65 |
| 8 | 足元 A | (3.8352, 6.9034, 0) | (771.5, 3136.7) | 13.77 |
| 9 | 足元 B | (4.8295, 6.5625, 0) | (1388.2, 3616.4) | 7.20 |
| 10 | 足元 C | (5.4545, 8.2670, 0) | (2119.9, 2807.4) | 10.33 |

- RMS **8.28 px**、最大 13.77 px。7 px の目標は FAIL（記録して受け入れ）。
- 段階ごとの RMS：
  - 当初の観測に対して：W 16.78 → Z 16.49
  - 測り直した観測に対して：X のカメラ 10.80 → Z 8.28
  - 「当初 14.96 と 8.28 を同じ観測として比べない」と明記されています。
- 出典：[repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Z/camera_fit_Z.json`。`camera_fit_report_Z.py` を 2026-12-15 に再実行し、一致しました。
- 測り直しの方法：
  - 元写真の LSD 線分に直線を当て、天板の 4 辺（left / back / side / front。係数は `native_edge_camera_p13.json` の `edge_lines`）の交点を角とします。
  - カメラの投影は点の選び方に使っていません。

### 【実際】捨てた点・訂正・採用しなかった案

| 内容 | 判断 | 理由（記録の文言） | 出典 |
|---|---|---|---|
| アイランド天板を四角形とした S 段階の形 | **T で五角形に訂正**（角 E を追加） | 写真の天板は奥で斜めに切れている | [repo] `cg/handoff/technical_guide/data/cut_evidence/PHOTO_RANGE_REGISTER.md`（「五角形天板」「T で再計算」）、T の残差 [0.29, 6.98, 6.35, 1.95, 17.89] px@1368：同じフォルダの `p13_island_residuals.json` |
| 点 7（E）の手打ち位置 | **訂正**（削除ではない） | 「長い奥の直線上の、本当の角より手前に打たれていた」。5・6 も天板の上面・下面・角の取り違え | [repo] `cg/handoff/technical_guide/data/cut_evidence/WORK_STATUS_Y.md` |
| 点を削除すること | **していない** | 「no deleted observations」 | `native_edge_camera_p13.json` の `measurement_method` |
| Brown 歪みで合わせる | 不採用 | 13.46 px までしか下がらず、パラメータが範囲の端に張り付く | `WORK_STATUS_Y.md` |
| 7 px 未満にできるレンズ案 | 不採用 | 当てはめに使っていない直線が曲がる（0.263 → 1.861 px） | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Y/native_lens_edge_validation.json` |
| 建築の変更 | 不採用（全カット共通） | 他のカットが悪化する | `WORK_STATUS_Y.md` |

### 【実際】検証点（当てはめに不使用）と許容誤差

| 検証 | 値 | 許容 | 出典 |
|---|---|---|---|
| 奥の窓の上端の線の向き（手で測った両端） | 1.12 px@1368（約 2.48 px native） | **記録なし【不明】** | [repo] `cg/handoff/technical_guide/data/cut_evidence/independent_architecture_direction_checks.json` |
| キッチン壁のカウンターの縁（LSD の線） | 0.90 px@1368（約 1.98 px native） | 同上 | 同上 |
| 床の長い線の向き | X 方向 15 本：2.50 px（W 2.56）<br>Y 方向 2 本：0.49 px（W 0.83）。線は W カメラで選んで固定 | 同上 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/out_Y/floor_direction_validation.json` |
| 黒い枠の直線性（レンズ判定） | 写真 0.263 px | 「どの独立した縁も悪化させない」ことが採用条件 | `out_Y/native_lens_edge_validation.json` |
| 未加工領域の誤差（合成） | 最大 2/255 | 2/255 以下 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/report_Z3.md` 項目18 |

- 検証はどれも「manual holdout direction check, not metric survey」（実測ではない）です。

### 【推奨】

- 窓上端の線とカウンターの縁は、向きだけでなく**位置**（線までの距離）でも検証します。今の記録は向きだけです。
- 許容値は当てはめの前に決めます（例：native で 3 px）。

---

## ③ 家具が離れて見えた場合の判断

### 【実際】

| 起きたこと | 直したもの | 理由 | 出典 |
|---|---|---|---|
| アイランドの奥が写真と合わない | **建築モデルの形**（四角形 → 五角形）。これは「寸法」ではなく、間取り図の読み違いの訂正 | 写真の天板の輪郭がはっきりしている | `PHOTO_RANGE_REGISTER.md`、`p13_island_residuals.json` |
| 角の残差が大きい | **観測（手打ちの点）**を直線の交点で訂正 | カメラも建築も変えずに RMS が半分（16.5 → 8.3） | `WORK_STATUS_Y.md` |
| テーブルとアイランドの隙間 | 家具の配置を全視点共通で直した（417 → 2 mm）。p13 では接合部が見えない | – | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/acceptance_results_Z2.json` 項目1 |

全体の方針：「画像ごとの見栄えで家具を動かさない」。

### 【推奨】

p13 は「カメラが悪いと思ったら、観測（点の打ち方）が悪かった」例です。判断の順番：

1. 観測を疑う（直線の交点で測り直す）
2. 建築の形の読み違いを疑う
3. カメラを疑う
4. 家具を疑う

---

## ④ 遮蔽・接地影・窓への映り込みのパス（p13 は Z のパスが失われている）

### 【実際】パスの所在

| 版 | 内容 | 場所 |
|---|---|---|
| Z / Z7 の前景・空室・反射・AO の EXR | **【消失】**。release の out_Z には `p13_camera.json`、`p13_photo_scene.blend`、ログだけ | [release] `handoff_dataset/out_Z/p13_*` |
| X 版のパス（PNG だけ、**古いカメラ**） | 前景 3024×4032 16bit RGBA、α、AO（家具あり・なし）、床の反射 5 種、被覆、effect mask、合成 | [release] `handoff_dataset/out_X/p13_full_*.png`、`p13_effect_mask.png` |
| X 版の床反射の当てはめ | **「較正」分岐**（相関 0.149 ≥ 0.12、ゲイン 1.560）。Z の値は【消失】 | [release] `handoff_dataset/out_X/p13_full_reflection_fit.json` |
| 最終画像 | 3024×4032 | [images] `renders/05_p13.jpg` |
| Z の .blend | 作り直しの出発点 | [release] `handoff_dataset/out_Z/p13_photo_scene.blend`（Z7 の家具・小物は、この上に prepare_Z2 → Z4 → Z5 → Z7 を順にかけて足す） |

### 【実際】マスクと光（すべて 1368 幅基準、×2.210526）

| 目的 | 値 | ファイル |
|---|---|---|
| 床マスク（S 段階のまま） | [[0,1360],[330,1260],[340,1440],[630,1660],[970,1290],[1120,1180],[1368,1420],[1368,1824],[0,1824]]。Gaussian 5×5 σ0.8 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_common_S.py` |
| 影の受け面：天板（V 段階で追加） | [[350,1075],[630,1140],[960,1040],[949,991],[862,994]] | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_common_V.py` |
| 影の受け面：天板＋前面（X 段階で追加） | [[350,1075],[862,994],[949,991],[960,1040],[959,1270],[628,1636],[349,1419]] | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_common_X.py` |
| **遮蔽** | 別マスクなし。アイランドの代理物（Shadow Catcher、カメラから見える）が後ろの家具を α=0 にする | [repo] `cg/handoff/technical_guide/data/scene_p13.json` |
| **接地影** | AO 0.10 m / 32、24 spp、50%。係数 0.70（受け面の中）。床と**アイランドの代理物**に AO の材質 | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_contact_Z7.py` |
| ダウンライト | 8 灯：[[670,378],[803,494],[892,570],[1151,434],[1083,587],[1052,669],[1030,759],[1021,778]]@1368 を天井 z=2.68 に逆投影。SPOT 60°、6 W、色 (1, .69, .38) | [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/photo_render_V.py` 138 行目 |
| **窓への映り込み** | **作っていない**（窓は写真の画素のまま） | – |

### 実行順と合成順

- 実行順は [repo] `cg/handoff/codex-2026-11-04-Z/handoff_dataset/run_shot_Z7.sh` です。
- 合成順は u2・p09 と同じです（[repo] `cg/handoff/technical_guide/harajuku.md` §8.2）。

### 【推奨】

1. 個別に確認したいときは、[release] `handoff_dataset/out_Z/p13_photo_scene.blend` から Z7 のパスを**作り直します**。
   - 手順は [repo] `cg/handoff/technical_guide/scripts/rebuild_p09_Z7.sh` の `p09` を `p13` に替えたものです（素材の取得 1〜4 → `prepare_Z2/Z4/Z5/Z7.py -- p13` → `run_shot_Z7.sh p13`）。
   - **p13 でこの作り直しを実行したことはありません。**
   - 前景は 3024×4032×0.62 の範囲で、CPU 4 コアで数時間かかる見込みです【未計測】。
2. 作り直したら、[repo] `cg/handoff/technical_guide/scripts/decompose_layers.py` で層に分け、[images] `renders/05_p13.jpg` と比べて一致を確かめます。**この一致はまだ確かめていません。**
3. X の PNG は古いカメラ（Z と最大で数 px ずれる見込み【未計測】）なので、位置の確認には使いません。明るさの傾向を見る参考だけにします。
