# cut_evidence：Q&A の根拠ファイルの写し

[repo] `cg/handoff/technical_guide/data/cut_evidence/` にあるファイルは、すべて release からの**無変更の写し**です。
元の場所は次のとおりです（`[release] handoff_dataset/` 以下）。

| ファイル | 元の場所 | 使っている Q&A |
|---|---|---|
| PHOTO_RANGE_REGISTER.md | out/photo_geometry_T/ | p13, u2 |
| independent_architecture_direction_checks.json | out/photo_geometry_T/ | p13（p09 の行も入っている） |
| architecture_fit.json | out/photo_geometry_T/ | どの Q&A からも直接は参照していない（T 段階の建築当てはめの記録） |
| p13_island_residuals.json | out/photo_geometry_T/ | p13 |
| U_NEW_PHOTO_REGISTER.md | out/photo_geometry_U/NEW_PHOTO_REGISTER.md | u2, n03, n04 |
| U_n03_camera.json | out/photo_geometry_U/n03_camera.json | n03 |
| U_n04_camera.json | out/photo_geometry_U/n04_camera.json | n04 |
| WORK_STATUS_Y.md | out_Y/ | u2, p13 |
| u2_island_edge_segments.json | out_Y/ | u2 |
| u2_B_top_edge_segments.json | out_Y/ | u2 |
| native_edge_camera_u2_wide_bounds.json | out_Y/ | u2 |
| u2_full_reflection_fit.json | out_Z/ | u2 |
| p09_full_reflection_fit.json | out_Z/ | p09 |
