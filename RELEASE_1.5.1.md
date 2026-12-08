# 1.5.1 release state

UPLOADED 2026-12-08 00:26-00:28 UTC to stable on the user's instruction, with the matching Beta and all four patches.
Every item is public and was verified by a post-upload query. Receipts are in `workshop/upload_receipts/` (copied
here from the hotfix worktree).

| Item | Version | Archive SHA256 |
|---|---|---|
| Stable 3831434383 | 1.5.1 | 2e0c0de75697707ffb3242d748fa919c34651df4ec8d61ff3a353e746f111415 |
| Beta 3839275304 | 1.5.1-beta.1 | f875b05d312ff7873573137324648faf38d1c4a4eb0e12699d713b59602606bb |
| Morgenroete 3839705018 | 1.5.1 | 8768cc80a306bb1d93f02afb2c0421c3a119802386d8c21cfbd79d18e8354140 |
| TechRes 3841713072 | 1.4.1 | 28a2b467707acf44e137caa01744327668800ed19ee795c3f9efdcd794c03101 |
| BPM 3844392018 | 1.3.1 | 4da29b5236b58fdd54c976c7c2c5bdf841cf4d9765b38946424e5ad21b9514c2 |
| CMF 3839275348 | 1.1.1 | b326a7d868e0c59d689da8c83c4f3c5c0622cad9df3f747528419068e5609b5d |

Built on branch `claude/hotfix-1.5.1` (worktree `hotfix-151`, from the 1.5.0 upload 5e227bb; commits 7d50178, c3a7610,
391c8ca). The archives, changelogs and staging live there. One fix only: Finance opens with Community Mod Framework
when the CMF patch is not loaded. The mod registers a button in CMF's sidebar (`tools/cmf_button.py`) and hosts the
Finance window in a scripted widget. The CMF patch hides that button in its merged sidebar. The same fix is dfc5fd9 on
this branch.

Against 1.5.0 the stable files differ only in metadata, `gui/information_panel_bar.gui`, the 11 language files and five
new files (CMF ideology, on_actions, scripted gui, scripted widget list, `gui/spec_finance_host.gui`). The Morgenroete,
TechRes and BPM patches changed only metadata and language files. The CMF patch changed only metadata and
`com_gui_sidebar.gui`. Beta.1's gameplay files match stable `mod/` byte for byte.

## Checks run
- `tools/check.py` on `mod/`: OK. `tools/i18n.py check`: 0 missing, 0 broken in all ten languages (the CMF flag name is
  deliberately untranslated, `tools/i18n/<lang>/v151_cmf.json` on the hotfix branch).
- In game, CMF + Morgenroete + SM 1.5.1 + Morgenroete patch, no CMF patch: Finance button in CMF's sidebar, switches
  Finance/Science/Politics both ways, journal Open Finance works (its map mode is lost in this setup).
- In game, the full documented order with CMF patch 1.1.1: one big Finance button, no duplicate, Finance/Science swaps.
- All six dry runs clean before upload.
- Not run: TechRes and BPM patches in game, top bar and alert shortcuts one by one, `quick_test.py`.

## Follow-up for the dev branch
The next release from this branch needs `tools/i18n/<lang>/v151_cmf.json` (or an equivalent entry) so the i18n check
accepts the untranslated `spec_finance_sgui` key, and its version must be above 1.5.1.
