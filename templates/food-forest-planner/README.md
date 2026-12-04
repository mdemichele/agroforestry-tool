# Food Forest Planner (spreadsheet template)

A spreadsheet version of the planning side of this project, for people who'd
rather not use a terminal. It's sold as a digital download (see `listing.md`).

`Food_Forest_Planner.xlsx` works in Excel and Google Sheets. It has 8 tabs:

| Tab | What it does |
| --- | --- |
| Start Here | How to use it, cell colour key, notes on the plant data |
| Settings | Hardiness zone, first planting year, plot size, canopy target |
| Dashboard | Totals, canopy coverage, zone warnings, layer and harvest charts |
| My Plan | Pick plants from a dropdown; layer, size, zone check, first harvest and cost fill in |
| Guild Builder | Scores each guild 0–5 and lists what it's missing |
| Harvest Calendar | Which plantings are in harvest each month |
| Timeline | Plants producing and planting spend, year by year for 15 years |
| Species Library | 62 plants with zones, sizes, harvest timing and guild roles |

The plant data is typical values from general horticultural references. Check
it with a local nursery or extension office before relying on it.

## Rebuilding the workbook

```bash
pip install openpyxl
python build_workbook.py
```

The species list, sample plan and every formula live in `build_workbook.py`.
openpyxl writes formulas without their results; Excel, Google Sheets and
LibreOffice calculate them when the file is opened. To ship a copy with the
values already stored (so previews show numbers), open it in Excel or
LibreOffice and save it once.

## Rebuilding the listing photos

The photos in `listing-photos/photos/` are real renders of the workbook, laid
out on a graph-paper background with typed labels and handwritten notes.

Needs: Python with openpyxl and Pillow, LibreOffice (`soffice`), poppler
(`pdftoppm`), Node.js, and Playwright with Chromium
(`npm i -g playwright && npx playwright install chromium`).

```bash
cd listing-photos
npm install        # fonts: Kalam, Caveat, Courier Prime
npm run photos     # screenshots -> layouts -> 2000x2000 PNG -> JPEG
```

| Script | Step |
| --- | --- |
| `render_screenshots.py` | Prints each tab to PDF with LibreOffice and crops it into `_work/shot_*.png` |
| `compose.py` | Lays out the 8 pages as HTML: notes, arrows, circles, tape |
| `capture.js` | Screenshots each page at 2000×2000 |
| `export_jpg.py` | Saves the final JPEGs to `photos/` |

`agro_map_output.txt` is real output from `agro map`, used on the "Why I made
this" photo. The notes in `compose.py` point at positions given as fractions of
each screenshot; if you change the workbook layout, check that the arrows
still land on the right cells.
