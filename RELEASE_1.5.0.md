# 1.5.0 release state

UPLOADED 2026-12-06 13:18-13:19 UTC to stable on the user's instruction, with the matching Beta and all four patches.
Every item is public and was verified by a post-upload query. Receipts are in `workshop/upload_receipts/`.

| Item | Version | Archive SHA256 |
|---|---|---|
| Stable 3831434383 | 1.5.0 | b17ee13e0c5c4942f26a744893568b922838dc649c72d0bb2c5885dbffd35097 |
| Beta 3839275304 | 1.5.0-beta.4 | ddbf49b18b66e5affd98b569b2328fa334e549b5526d40b8ede98ee889a249a5 |
| Morgenroete 3839705018 | 1.5.0 | 959bf1569d32aad40a6fcfe1dab22070a309b8e270e5a870a4c23ab5fa8fe3e0 |
| TechRes 3841713072 | 1.4.0 | 3ecdb9d04515c06305fcc7ae3bff77fc997fe30e00b9cc56333c8ae2963408b5 |
| BPM 3844392018 | 1.3.0 | 485d636c988b52ddb2d16c0b747dacd37186a9bc8e96b1a000a210a8dc3833b7 |
| CMF 3839275348 | 1.1.0 | 5cbd3f47f54f8541f572d1b647f96804434586fda69ff4199061d9fe330cfc39 |

Beta.4's gameplay files match stable `mod/` byte for byte. The CMF patch changed against 1.0.4: its sidebar holds the
new Exchange windows, and the found alert opens Overview.

## Stable page
- The changelog (`workshop/changelog_1.5.0.bbcode`) and the description were trimmed under Steam's 8000-byte limit.
- Gallery: `trading.jpg` and `exchanges.jpg` were removed, and the seven v15 cards were added at the end, made with
  `workshop/make_gallery.py` and kept in the gitignored `workshop/gallery/`. That leaves 19 images.
- Workshop size is now 146 MB (was 51 MB). Of the 139 MB staged, gfx/interface (Exchange emblems and buildings) is
  96 MB, and `gui/spec_market_tab.gui` is 10.7 MB.

## Checks run
- `tools/check.py` on `mod/`: OK.
- `tools/i18n.py check`: all ten languages report 0 missing and 0 broken, covering 880 new strings.
- Every patch built without errors. All six dry runs were clean before upload.
- Not run: `quick_test.py` or any in-game check of the final build. About 45 changes since beta.3 went straight to
  stable without a beta round, by the user's choice.
