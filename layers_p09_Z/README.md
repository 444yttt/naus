# p09 中間レイヤー（Z 段階のパスから作成、3024×4032）

作成：`cg/handoff/technical_guide/scripts/decompose_layers.py out_Z p09 <dest>`（ブランチ codex/harajuku-3d-handoff-z）。
合成の式は photo_composite_Z7.py と同じで、Z と Z7 は光・カメラ・合成式が同じ（違うのは家具だけ）。
08_final_rebuilt.png と保存済みの out_Z/p09_full_composite.png の差：12,192,768 px 中 50 px、最大 1/255。
各ファイルの意味：cg/handoff/technical_guide/harajuku.md §12。係数マップ（*_factor、06*）は 16bit PNG。
