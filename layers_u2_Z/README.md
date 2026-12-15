# u2 中間レイヤー（Z 段階のパスから作成、5712×4284）

作成：`cg/handoff/technical_guide/scripts/decompose_layers.py out_Z u2 <dest>`（ブランチ codex/harajuku-3d-handoff-z）。
合成の式は photo_composite_Z7.py と同じで、Z と Z7 は光・カメラ・合成式が同じ（違うのは家具だけ）。
08_final_rebuilt.png と保存済みの out_Z/u2_full_composite.png の差：24,470,208 px 中 140 px、最大 1/255。
u2 の床反射は「保守」分岐（相関 0.099 < 0.12）なので、06e（反射の遮蔽）は幾何的な被覆率だけです。
各ファイルの意味：cg/handoff/technical_guide/harajuku.md §12。係数マップ（*_factor、06*）は 16bit PNG。
カット別の説明：cg/handoff/technical_guide/cut_QA/harajuku_cut_u2_QA.md。
