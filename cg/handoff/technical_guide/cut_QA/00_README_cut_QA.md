---
document: 原宿3LDK 写真合成CG カット別Q&A の索引
repository: github.com/444yttt/naus
branch: codex/harajuku-3d-handoff-z
this_file: cg/handoff/technical_guide/cut_QA/00_README_cut_QA.md
written: 2026-12-15
---

# カット別Q&A（原宿）の索引

各ファイルは、カットごとに次の4つの問いに答えます。

1. 元写真からクロップ・歪み補正後までの座標変換と、最終カメラ値を書いた実ファイル
2. 採用した固定点（画像座標 ↔ 3D 座標）、捨てた点とその理由、調整に使わなかった検証点と許容誤差
3. 壁際・アイランド際の家具が写真で離れて見えたとき、カメラ・建築寸法・合成マスクのどれを直したか
4. 奥の家具の遮蔽、接地影、窓への映り込みを個別に確かめるためのパス・マスクと合成順（保存場所・実数・実行順つき）

各回答は【実際】【推奨】【不明】に分けています。ファイルの場所の表記（`[repo]`、`[release]`、`[images]`、`[消失]`）の意味は、各ファイルの冒頭に毎回書いてあります。どのファイルも単独で読めます。

| ファイル | カット | 難しさ | パスの残り具合 |
|---|---|---|---|
| [harajuku_cut_p09_QA.md](harajuku_cut_p09_QA.md) | p09 リビング（基準のカット） | カメラ RMS が小さく、検証点がある | 全部ある。Z7 で作り直し、一致を確認 |
| [harajuku_cut_u2_QA.md](harajuku_cut_u2_QA.md) | u2 ダイニング、斜めの窓とアイランド | RMS 18.2 px（7 px 目標は未達）。主点が範囲の端に張り付き | Z の EXR が release にある。層に分けて一致を確認 |
| [harajuku_cut_p13_QA.md](harajuku_cut_p13_QA.md) | p13 キッチン奥、五角形の天板 | 手打ちの角の点を訂正して RMS 16.5 → 8.3 px。ダウンライト 8 灯 | Z のパスは【消失】。X 版の PNG（古いカメラ）と .blend だけ |
| [harajuku_cut_n03_QA.md](harajuku_cut_n03_QA.md) | n03 TV 壁とバルコニー（追加写真） | 掲載写真。主点を自由にした。床の縞の拘束が一部循環 | すべて【消失】。最終画像と透かし版だけ |
| [harajuku_cut_n04_QA.md](harajuku_cut_n04_QA.md) | n04 窓沿いからダイニングとキッチン（追加写真） | U のカメラが縮退。角の 2 点を除外。主点が縦に +67.5 px | すべて【消失】。最終画像だけ |

## 一緒に読むもの

- dot への指示書（読む順番・守ること・最初の報告）：[repo] `cg/handoff/technical_guide/cut_QA/01_INSTRUCTIONS_for_dot.md`

- 全体の技術指南：[repo] `cg/handoff/technical_guide/harajuku.md`
- 根拠の JSON・MD の写し：[repo] `cg/handoff/technical_guide/data/cut_evidence/`。元の場所は各 Q&A に書いてあります。
- スクリプト：[repo] `cg/handoff/technical_guide/scripts/`
