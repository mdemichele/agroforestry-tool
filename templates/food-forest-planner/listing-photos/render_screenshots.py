"""Render real screenshots of the planner with LibreOffice, for the listing photos.

Makes a copy of the workbook with print areas (and a few hidden columns) set
per tab, prints it to PDF with LibreOffice, rasterizes each page with pdftoppm
and trims the whitespace. Output goes to _work/shot_<name>.png, plus a paper
grain texture used by compose.py.

Needs: openpyxl, Pillow, LibreOffice (soffice) and poppler (pdftoppm).
"""
import glob, os, random, shutil, subprocess, sys
from openpyxl import load_workbook
from openpyxl.worksheet.page import PageMargins
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "_work")
SRC = os.path.join(HERE, "..", "Food_Forest_Planner.xlsx")

# tab -> (print area, columns to hide, fraction of height to keep after trimming)
TABS = [
    ("Dashboard",        "B3:M39", "",           0.91, "dashboard"),
    ("My Plan",          "A4:P16", "FGIKM",      1.0,  "plan"),
    ("Guild Builder",    "A5:P8",  "CDEFGHI",    1.0,  "guild"),
    ("Harvest Calendar", "B4:P22", "",           1.0,  "calendar"),
    ("Timeline",         "H4:S20", "",           0.82, "timeline"),
    ("Species Library",  "A4:S20", "DIJLMNOPQR", 1.0,  "library"),
]

def main():
    os.makedirs(WORK, exist_ok=True)
    wb = load_workbook(SRC)
    cfg = {t[0]: t for t in TABS}
    for ws in wb.worksheets:
        if ws.title not in cfg:
            ws.sheet_state = "hidden"; continue
        _, area, hide, _, _ = cfg[ws.title]
        for c in hide: ws.column_dimensions[c].hidden = True
        if ws.title == "Guild Builder": ws.column_dimensions["P"].width = 50
        ws.print_area = area
        ws.print_options.headings = True; ws.print_options.gridLines = True
        ws.page_margins = PageMargins(left=0.1, right=0.1, top=0.1, bottom=0.1, header=0, footer=0)
        ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 1
    wb.active = [ws.title for ws in wb.worksheets].index("Dashboard")
    xlsx = os.path.join(WORK, "shots.xlsx"); wb.save(xlsx)

    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice: sys.exit("LibreOffice (soffice) not found")
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", WORK, xlsx], check=True, capture_output=True)
    for f in glob.glob(os.path.join(WORK, "page-*.png")): os.remove(f)
    subprocess.run(["pdftoppm", "-r", "250", "-png", os.path.join(WORK, "shots.pdf"), os.path.join(WORK, "page")], check=True, capture_output=True)

    pages = sorted(glob.glob(os.path.join(WORK, "page-*.png")))
    order = [t for t in TABS]  # pages print in workbook tab order
    tab_order = [ws.title for ws in wb.worksheets if ws.title in cfg]
    for path, title in zip(pages, tab_order):
        _, _, _, keep, name = cfg[title]
        im = Image.open(path).convert("RGB")
        im = im.crop(ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox())
        w, h = im.size
        im.crop((0, 0, w, int(h * keep))).save(os.path.join(WORK, f"shot_{name}.png"))
        print("shot", name, im.size)

    random.seed(3)
    grain = Image.new("L", (400, 400)); grain.putdata([random.randint(110, 160) for _ in range(160000)])
    grain.save(os.path.join(WORK, "grain.png"))

if __name__ == "__main__":
    main()
