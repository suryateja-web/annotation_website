# Project Inventory

This file documents the preserved Label Studio projects inside `data/label_studio/label_studio.sqlite3`.

## Project Summary

| Project ID | Title | Tasks | Annotations | Predictions | Schema |
| --- | --- | ---: | ---: | ---: | --- |
| 2 | `BGMI HUD` | 1654 | 1654 | 47 | 674 rectangle labels |
| 4 | `bgmi_small_15` | 1664 | 1664 | 0 | 15 rectangle labels + 9 choices |
| 5 | `bgmi_model_training` | 874 | 874 | 0 | 15 rectangle labels + 9 choices |
| 6 | `bgmi_hud_small15_merged` | 4213 | 4213 | 0 | 674 rectangle labels + 9 choices |
| 7 | `bgmi_hud_small15_merged_by_filename` | 2568 | 2568 | 0 | 674 rectangle labels + 9 choices |
| 8 | `bgmi_hud_small15_merged_by_filename_iou70` | 2568 | 2568 | 0 | 674 rectangle labels + 9 choices |

## Imported Sources

The database records these import files:

- Project `2`: `upload/2/b8b17967-bgmi_train.json`, `upload/2/cf73d683-bgmi_val.json`, plus 23 uploaded JPGs
- Project `4`: `upload/4/016657d4-bgmi_small_15_tasks.json`
- Project `6`: `upload/6/077b1af7-merged.json`
- Project `7`: `upload/7/c2ca087e-merged_by_filename.json`
- Project `8`: `upload/8/567df37b-merged_iou.json`

Project `5` points into the embedded local-file dataset tree:

- sample path: `bgmi_model_training/bgmi_ls_2026-02-12/images/train/frame_24537__dup2.jpg`

## Local-File Roots Used By Tasks

Sample task paths show three patterns:

- `/data/local-files/?d=images/train/...`
- `/data/local-files/?d=bgmi_ls_2026-02-12/images/train/...`
- `/data/local-files/?d=bgmi_model_training/bgmi_ls_2026-02-12/images/train/...`

Those are all resolved from:

- `data/label_studio/media/upload/data_20_11_25`

That is why the bundle keeps the embedded `data_20_11_25` tree inside the Label Studio data directory.

## Preserved Accounts

The SQLite database currently contains four user records:

- `surya.22091994@gmail.com`
- `rg883184@gmail.com`
- `priti9patil@gmail.com`
- `vagax23321@fentaoba.com`

## Notes

- `BGMI HUD` is the original full-HUD detection project.
- `bgmi_small_15` and `bgmi_model_training` add a smaller 15-label schema with screen-type classification.
- Projects `6`, `7`, and `8` are merged/derived labeling stages, likely created during dedupe and merge experiments.
