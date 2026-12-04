from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment

F = "Arial"
DARK = "2F5233"; MID = "6B8F47"; LIGHT = "E8EFDF"; INPUT = "FFF6D5"; GREY = "EFEFEF"
def font(**k): k.setdefault("name", F); return Font(**k)
thin = Side(style="thin", color="C9D3BE")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
H_FILL = PatternFill("solid", fgColor=DARK); IN_FILL = PatternFill("solid", fgColor=INPUT)
HELP_FILL = PatternFill("solid", fgColor=GREY); L_FILL = PatternFill("solid", fgColor=LIGHT)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)

def title(ws, text, sub):
    ws["A1"] = text; ws["A1"].font = font(size=18, bold=True, color=DARK)
    ws["A2"] = sub; ws["A2"].font = font(size=10, italic=True, color="555555")
    ws.sheet_view.showGridLines = False

def header(ws, row, labels, start=1, fill=H_FILL, color="FFFFFF"):
    for i, l in enumerate(labels):
        c = ws.cell(row=row, column=start + i, value=l)
        c.font = font(bold=True, color=color, size=10); c.fill = fill
        c.alignment = CENTER; c.border = box

MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
CHOOSE_M = lambda ref: "CHOOSE(%s,%s)" % (ref, ",".join('"%s"' % m for m in MONTHS))

# ---------------- Species data ----------------
# name, latin, layer, yield, minZ, maxZ, height, spread, sun, water, yrs, hs, he, nfix, accum, poll, pest, notes
S = [
("Chestnut (hybrid)","Castanea spp.","Canopy","Nut",4,8,50,40,"Full","Medium",4,9,10,"","","","","Plant 2+ for cross-pollination."),
("Pecan","Carya illinoinensis","Canopy","Nut",5,9,80,50,"Full","Medium",7,10,11,"","","","","Plant 2+ varieties; long-lived, slow to bear."),
("English Walnut","Juglans regia","Canopy","Nut",5,9,50,40,"Full","Medium",5,9,10,"","","","","Produces juglone; keep sensitive plants away."),
("American Persimmon","Diospyros virginiana","Canopy","Fruit",4,9,35,20,"Full–Part","Low",5,9,11,"","","","","Needs male + female trees unless self-fertile variety."),
("Black Locust","Robinia pseudoacacia","Canopy","Support (N-fix)",3,8,50,30,"Full","Low","","","","Y","","Y","","Invasive in some regions; check local lists. Thorny."),
("Avocado","Persea americana","Canopy","Fruit",9,11,30,25,"Full","Medium",4,1,12,"","","","","Season varies by variety; A + B types improve set."),
("Mango","Mangifera indica","Canopy","Fruit",10,12,40,30,"Full","Low",4,5,9,"","","","","Prune to keep size manageable."),
("Breadfruit","Artocarpus altilis","Canopy","Fruit",10,12,50,35,"Full","High",4,7,2,"","","","","Main season varies by variety and location."),
("Apple (semi-dwarf)","Malus domestica","Sub-canopy","Fruit",4,8,15,15,"Full","Medium",3,8,10,"","","","","Needs a compatible pollinator variety nearby."),
("Pear","Pyrus communis","Sub-canopy","Fruit",4,8,18,12,"Full","Medium",4,8,10,"","","","","Most need a second variety for pollination."),
("European Plum","Prunus domestica","Sub-canopy","Fruit",5,8,15,15,"Full","Medium",3,7,9,"","","","","Many varieties self-fertile."),
("Peach","Prunus persica","Sub-canopy","Fruit",5,9,15,15,"Full","Medium",3,6,8,"","","","","Check chill-hour needs for your area."),
("Sour Cherry","Prunus cerasus","Sub-canopy","Fruit",4,7,15,15,"Full","Medium",3,6,7,"","","","","Self-fertile."),
("Asian Persimmon","Diospyros kaki","Sub-canopy","Fruit",7,10,25,20,"Full","Medium",4,10,11,"","","","","Many varieties self-fruitful."),
("Fig","Ficus carica","Sub-canopy","Fruit",7,11,15,15,"Full","Low",2,7,9,"","","","","Can die back in zone 7; protect in winter."),
("Pawpaw","Asimina triloba","Sub-canopy","Fruit",5,8,20,15,"Full–Part","Medium",5,8,9,"","","","","Needs 2 unrelated trees; shade young trees."),
("Mulberry","Morus spp.","Sub-canopy","Fruit",5,9,30,30,"Full","Low",3,6,7,"","","","","White mulberry invasive in some areas; fruit stains."),
("Lemon","Citrus limon","Sub-canopy","Fruit",9,11,15,12,"Full","Medium",3,1,12,"","","","","Fruits much of the year."),
("Sweet Orange","Citrus sinensis","Sub-canopy","Fruit",9,11,20,15,"Full","Medium",3,12,3,"","","","",""),
("Papaya","Carica papaya","Sub-canopy","Fruit",10,12,15,8,"Full","Medium",1,1,12,"","","","","Short-lived (3–5 yrs); great early yield."),
("Banana","Musa spp.","Sub-canopy","Fruit",9,11,15,10,"Full","High",2,1,12,"","Y","","","Huge biomass for chop-and-drop."),
("Moringa","Moringa oleifera","Sub-canopy","Leaf",10,12,25,15,"Full","Low",1,1,12,"","","Y","","Coppice to keep leaves in reach."),
("Gliricidia","Gliricidia sepium","Sub-canopy","Support (N-fix)",10,12,30,20,"Full","Low","","","","Y","","Y","","Chop-and-drop support tree; invasive in some areas."),
("Cacao","Theobroma cacao","Sub-canopy","Fruit",11,12,20,15,"Part","High",4,1,12,"","","","","Needs shade and shelter when young."),
("Highbush Blueberry","Vaccinium corymbosum","Shrub","Fruit",4,7,6,5,"Full","Medium",3,7,8,"","","","","Needs acidic soil (pH 4.5–5.5)."),
("Elderberry","Sambucus canadensis","Shrub","Fruit",3,9,10,8,"Full–Part","High",2,8,9,"","","Y","","Raw berries/stems toxic; cook fruit."),
("Red Currant","Ribes rubrum","Shrub","Fruit",3,7,4,4,"Full–Part","Medium",2,6,7,"","","","","Tolerates shade well."),
("Gooseberry","Ribes uva-crispa","Shrub","Fruit",3,7,4,4,"Full–Part","Medium",2,6,7,"","","","",""),
("American Hazelnut","Corylus americana","Shrub","Nut",4,9,12,10,"Full–Part","Medium",4,8,9,"","","","","Plant 2+ for pollination."),
("Serviceberry","Amelanchier spp.","Shrub","Fruit",4,8,15,10,"Full–Part","Medium",3,6,6,"","","Y","",""),
("Goumi","Elaeagnus multiflora","Shrub","Fruit",5,9,8,8,"Full–Part","Low",3,6,7,"Y","","Y","","N-fixing fruit shrub."),
("Siberian Pea Shrub","Caragana arborescens","Shrub","Support (N-fix)",2,7,15,10,"Full","Low","","","","Y","","Y","","Very hardy; invasive in some areas."),
("Sea Buckthorn","Hippophae rhamnoides","Shrub","Fruit",3,7,10,10,"Full","Low",4,8,9,"Y","","","","Needs male + female; suckers aggressively."),
("Raspberry","Rubus idaeus","Shrub","Fruit",3,8,5,3,"Full","Medium",1,7,9,"","","","","Spreads by canes; keep contained."),
("Coffee (Arabica)","Coffea arabica","Shrub","Fruit",10,12,10,6,"Part","Medium",3,8,1,"","","","","Prefers partial shade under canopy."),
("Pigeon Pea","Cajanus cajan","Shrub","Seed",9,12,8,5,"Full","Low",1,12,3,"Y","","Y","","Short-lived N-fixer; seeds edible cooked."),
("Chaya","Cnidoscolus aconitifolius","Shrub","Leaf",9,12,8,6,"Full–Part","Low",1,1,12,"","","","","Leaves must be cooked before eating."),
("Comfrey (Bocking 14)","Symphytum × uplandicum","Herbaceous","Biomass",3,9,3,3,"Full–Part","Medium",1,5,9,"","Y","Y","","Sterile cultivar; chop 3–4x per season for mulch."),
("Yarrow","Achillea millefolium","Herbaceous","Support",3,9,2,2,"Full","Low","","","","","Y","Y","Y","Attracts beneficial insects."),
("Dandelion","Taraxacum officinale","Herbaceous","Leaf",3,9,1,1,"Full–Part","Low",1,3,5,"","Y","Y","",""),
("Rhubarb","Rheum rhabarbarum","Herbaceous","Stalk",3,8,3,4,"Full–Part","Medium",2,4,6,"","","","","Leaves are toxic; eat stalks only."),
("Asparagus","Asparagus officinalis","Herbaceous","Shoot",3,8,5,2,"Full","Medium",3,4,6,"","","","","Don't harvest for the first 2 seasons."),
("Chives","Allium schoenoprasum","Herbaceous","Leaf",3,9,1,1,"Full–Part","Medium",1,4,10,"","","Y","Y","Classic pest-confusing guild plant."),
("Lemon Balm","Melissa officinalis","Herbaceous","Leaf",4,9,2,2,"Full–Part","Medium",1,5,9,"","","Y","Y","Self-seeds readily."),
("Sorrel","Rumex acetosa","Herbaceous","Leaf",4,8,2,1.5,"Full–Part","Medium",1,4,10,"","Y","","",""),
("Daylily","Hemerocallis fulva","Herbaceous","Flower",3,9,2,2,"Full–Part","Low",1,6,7,"","","","","Edible buds and flowers; can spread."),
("Lemongrass","Cymbopogon citratus","Herbaceous","Leaf",9,12,4,3,"Full","Medium",1,1,12,"","","","Y","Good for erosion-control edges."),
("Taro","Colocasia esculenta","Herbaceous","Root",9,12,4,3,"Full–Part","High",1,1,12,"","","","","Must be cooked; harvest 7–12 months after planting."),
("Turmeric","Curcuma longa","Herbaceous","Root",9,12,3,2,"Part","Medium",1,12,2,"","","","","Harvest when leaves die back."),
("Ginger","Zingiber officinale","Herbaceous","Root",9,12,3,2,"Part","Medium",1,12,2,"","","","","Harvest when leaves die back."),
("Strawberry","Fragaria × ananassa","Groundcover","Fruit",4,9,0.5,1,"Full","Medium",1,5,6,"","","Y","",""),
("White Clover","Trifolium repens","Groundcover","Support (N-fix)",3,10,0.5,1,"Full–Part","Medium","","","","Y","","Y","","Seed as living mulch; count as patches."),
("Creeping Thyme","Thymus serpyllum","Groundcover","Leaf",4,9,0.3,1,"Full","Low",1,5,9,"","","Y","Y",""),
("Sweet Potato","Ipomoea batatas","Groundcover","Root",9,12,1,4,"Full","Medium",1,1,12,"","","","","Leaves edible too."),
("Perennial Peanut","Arachis glabrata","Groundcover","Support (N-fix)",8,11,0.5,2,"Full–Part","Low","","","","Y","","Y","","Ornamental living mulch."),
("Grape","Vitis spp.","Vine","Fruit",4,10,8,8,"Full","Low",3,8,10,"","","","","Needs a trellis or strong support."),
("Hardy Kiwi","Actinidia arguta","Vine","Fruit",4,8,20,10,"Full–Part","Medium",4,9,10,"","","","","Needs male + female; vigorous."),
("Passionfruit","Passiflora edulis","Vine","Fruit",10,12,15,10,"Full","Medium",1,1,12,"","","Y","","Peaks vary by location."),
("Hops","Humulus lupulus","Vine","Flower",4,8,18,4,"Full","Medium",2,8,9,"","","","","Dies back each winter."),
("Groundnut","Apios americana","Vine","Root",3,9,8,3,"Full–Part","High",2,10,11,"Y","","","","Native N-fixing vine with edible tubers."),
("Jerusalem Artichoke","Helianthus tuberosus","Root","Root",3,9,8,3,"Full","Low",1,10,3,"","","Y","","Spreads aggressively; give it its own bed."),
("Yacon","Smallanthus sonchifolius","Root","Root",8,11,5,3,"Full–Part","Medium",1,10,11,"","","","",""),
]
S.sort(key=lambda r: (["Canopy","Sub-canopy","Shrub","Herbaceous","Groundcover","Vine","Root"].index(r[2]), r[0]))
LAYERS = ["Canopy","Sub-canopy","Shrub","Herbaceous","Groundcover","Vine","Root"]
LIB_END = 200; PLAN_START = 5; PLAN_END = 104

wb = Workbook()

# ---------------- Start Here ----------------
ws = wb.active; ws.title = "Start Here"
title(ws, "Food Forest Planner", "Plan your layers, guilds, harvests, and budget in one workbook.")
ws.column_dimensions["A"].width = 4; ws.column_dimensions["B"].width = 26; ws.column_dimensions["C"].width = 90
rows = [
("HOW TO USE", None),
("1. Settings", "Enter your USDA hardiness zone, first planting year, and plot size. Everything else updates from these."),
("2. Species Library", "Browse 60+ perennial food-forest plants. The 'Fits My Zone' column shows what grows where you are. Add your own plants in the blank rows at the bottom."),
("3. My Plan", "Pick plants from the dropdown, then enter quantity, guild, planting year, and price. Layer, size, zone check, first harvest year, and cost fill in automatically."),
("4. Guild Builder", "Name your guilds. Each guild gets a health score (0–5) and a list of what it's missing: nitrogen fixers, nutrient accumulators, pollinator plants, pest helpers, and layers."),
("5. Harvest Calendar", "Month-by-month view of when each planting is in harvest, so you can fill the gaps."),
("6. Timeline", "Year-by-year count of plants in production and planting spend."),
("7. Dashboard", "Summary: totals, canopy coverage, zone warnings, layer mix, and harvest by month."),
("", None),
("CELL COLOR KEY", None),
("Yellow cells", "Your inputs. Type or pick from a dropdown."),
("White / green cells", "Formulas. Don't type here; they calculate for you."),
("Grey columns", "Helper columns used by other tabs. Leave them as they are."),
("", None),
("GETTING STARTED", None),
("Sample data", "My Plan comes with an example plan (zone 7) so you can see how it works. Clear the yellow cells in My Plan and Guild Builder to start your own."),
("Units", "Sizes are in feet. Harvest months are for the Northern Hemisphere (Southern Hemisphere: shift by about 6 months)."),
("Google Sheets", "Works in Google Sheets: File > Import > Upload, or open from Google Drive."),
("", None),
("ABOUT THE PLANT DATA", None),
("Sources", "Zones, mature sizes, years to first harvest, and harvest months are typical values compiled from general horticultural references. They vary by variety, rootstock, and local climate."),
("Check locally", "Confirm with a local nursery or your cooperative extension service, and check your state's invasive species list before planting."),
]
r = 4
for a, b in rows:
    if b is None and a:
        ws.cell(row=r, column=2, value=a).font = font(bold=True, color="FFFFFF", size=11)
        for c in (2, 3): ws.cell(row=r, column=c).fill = PatternFill("solid", fgColor=MID)
    elif a:
        ws.cell(row=r, column=2, value=a).font = font(bold=True, color=DARK)
        c = ws.cell(row=r, column=3, value=b); c.font = font(); c.alignment = LEFT
        if a == "Yellow cells": ws.cell(row=r, column=2).fill = IN_FILL
        if a == "Grey columns": ws.cell(row=r, column=2).fill = HELP_FILL
        if a == "White / green cells": ws.cell(row=r, column=2).fill = L_FILL
    ws.row_dimensions[r].height = 30 if b and len(b) > 95 else 18
    r += 1

# ---------------- Settings ----------------
st = wb.create_sheet("Settings")
title(st, "Settings", "Fill in the yellow cells. The rest of the workbook uses these values.")
st.column_dimensions["A"].width = 4; st.column_dimensions["B"].width = 34; st.column_dimensions["C"].width = 14; st.column_dimensions["D"].width = 70
header(st, 4, ["Setting", "Value", "Notes"], start=2)
settings = [
("USDA Hardiness Zone", 7, True, "0", "Whole number 1–13. Find yours at planthardiness.ars.usda.gov. Hawaii lowlands: 11–12."),
("First Planting Year", 2027, True, "0", "The year your first plants go in the ground."),
("Plot Length (ft)", 100, True, "#,##0", ""),
("Plot Width (ft)", 60, True, "#,##0", ""),
("Plot Area (sq ft)", "=C7*C8", False, "#,##0", "Calculated."),
("Target Max Canopy Coverage", 0.7, True, "0%", "Share of the plot covered by mature tree canopy (Canopy + Sub-canopy). Many temperate designs stay at or below 60–70% so light reaches lower layers. Rule of thumb, not a hard limit."),
]
for i, (lab, val, inp, fmt, note) in enumerate(settings):
    rr = 5 + i
    st.cell(row=rr, column=2, value=lab).font = font(bold=True)
    c = st.cell(row=rr, column=3, value=val); c.number_format = fmt; c.alignment = CENTER
    c.font = font(color="0000FF" if inp else "000000"); c.fill = IN_FILL if inp else L_FILL
    n = st.cell(row=rr, column=4, value=note); n.font = font(size=9, color="555555"); n.alignment = LEFT
    for col in (2, 3, 4): st.cell(row=rr, column=col).border = box
    st.row_dimensions[rr].height = 32 if len(note) > 80 else 20
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="13", showErrorMessage=True, error="Enter a whole number from 1 to 13.")
st.add_data_validation(dv); dv.add("C5")
ZONE = "Settings!$C$5"; START = "Settings!$C$6"; AREA = "Settings!$C$9"; MAXC = "Settings!$C$10"

# ---------------- Species Library ----------------
lib = wb.create_sheet("Species Library")
title(lib, "Species Library", "Typical values; check them locally. Add your own plants in the blank yellow rows at the bottom. 'Y' marks a guild function. Harvest months: 1 = Jan … 12 = Dec (a range like 10–3 wraps across the new year).")
lh = ["Common Name","Latin Name","Layer","Yield Type","Min Zone","Max Zone","Height (ft)","Spread (ft)","Sun","Water","Years to First Harvest","Harvest Start (Month #)","Harvest End (Month #)","N-Fixer","Nutrient Accumulator","Pollinator Plant","Pest Helper","Notes","Fits My Zone?"]
header(lib, 4, lh)
widths = [22,24,13,15,8,8,9,9,11,9,11,11,11,8,12,10,8,46,12]
for i, w in enumerate(widths): lib.column_dimensions[chr(65 + i)].width = w
lib.row_dimensions[4].height = 42
for i, rowv in enumerate(S):
    rr = 5 + i
    for j, v in enumerate(rowv):
        c = lib.cell(row=rr, column=j + 1, value=(None if v == "" else v))
        c.font = font(size=10); c.border = box
        c.alignment = LEFT if j in (0, 1, 17) else CENTER
for rr in range(5, LIB_END + 1):
    if rr >= 5 + len(S):
        for j in range(18):
            c = lib.cell(row=rr, column=j + 1); c.fill = IN_FILL; c.border = box; c.font = font(size=10, color="0000FF")
    c = lib.cell(row=rr, column=19, value=f'=IF(OR(A{rr}="",E{rr}="",F{rr}=""),"",IF(AND({ZONE}>=E{rr},{ZONE}<=F{rr}),"✓ Yes","No"))')
    c.alignment = CENTER; c.font = font(size=10, bold=True); c.border = box
lib.freeze_panes = "B5"
lib.auto_filter.ref = f"A4:S{LIB_END}"
dvl = DataValidation(type="list", formula1='"' + ",".join(LAYERS) + '"', allow_blank=True)
dvy = DataValidation(type="list", formula1='"Y"', allow_blank=True)
lib.add_data_validation(dvl); lib.add_data_validation(dvy)
dvl.add(f"C{5+len(S)}:C{LIB_END}"); dvy.add(f"N{5+len(S)}:Q{LIB_END}")
lib.conditional_formatting.add(f"S5:S{LIB_END}", FormulaRule(formula=['S5="✓ Yes"'], fill=PatternFill("solid", fgColor="D5E8C4"), font=Font(color="2F5233", bold=True)))
lib.conditional_formatting.add(f"S5:S{LIB_END}", FormulaRule(formula=['S5="No"'], font=Font(color="999999")))
lib["S4"].comment = Comment("Compares each plant's Min/Max Zone with the zone on the Settings tab. Use the filter arrow to show only plants that fit.", "Planner")

# ---------------- My Plan ----------------
pl = wb.create_sheet("My Plan")
title(pl, "My Plan", "One row per planting. Fill in the yellow columns; the rest calculate. Clear the sample rows to start your own plan.")
ph = ["#","Species","Qty","Guild","Planting Year","Unit Cost ($)","Location / Notes","Layer","Height (ft)","Spread (ft)","Footprint (sq ft)","Zone Check","Yield Type","First Harvest Year","Harvest Window","Total Cost ($)","N-Fix","Accum.","Pollin.","Pest","H.Start","H.End","Lib Row"]
header(pl, 4, ph[:7], start=1, fill=PatternFill("solid", fgColor="B8860B"))
header(pl, 4, ph[7:16], start=8)
header(pl, 4, ph[16:], start=17, fill=PatternFill("solid", fgColor="9E9E9E"))
pl.row_dimensions[4].height = 32
pw = [5,24,7,18,10,10,24,12,9,9,11,15,14,11,14,11,7,7,7,7,7,7,7]
for i, w in enumerate(pw): pl.column_dimensions[chr(65 + i)].width = w
sample = [
("Apple (semi-dwarf)",1,"Apple Guild",2027,35,"South slope"),
("Goumi",2,"Apple Guild",2027,20,""),
("Comfrey (Bocking 14)",4,"Apple Guild",2027,8,"Drip line"),
("Chives",6,"Apple Guild",2027,4,""),
("Yarrow",3,"Apple Guild",2027,5,""),
("Daylily",4,"Apple Guild",2028,6,""),
("Strawberry",10,"Apple Guild",2028,2,"Groundcover ring"),
("Chestnut (hybrid)",2,"Nut Edge",2027,30,"North boundary"),
("American Hazelnut",4,"Nut Edge",2027,15,""),
("Siberian Pea Shrub",2,"Nut Edge",2027,12,""),
("Elderberry",2,"Nut Edge",2028,15,"Low wet spot"),
("Rhubarb",3,"Nut Edge",2028,10,""),
("Pawpaw",2,"Berry Patch",2027,35,"Shade young trees"),
("Highbush Blueberry",4,"Berry Patch",2027,20,"Amend soil pH"),
("Serviceberry",2,"Berry Patch",2027,25,""),
("Raspberry",8,"Berry Patch",2028,6,""),
("Creeping Thyme",6,"Berry Patch",2028,5,""),
("Grape",2,"Berry Patch",2029,18,"Trellis on fence"),
]
LR = lambda col: f"'Species Library'!${col}$5:${col}${LIB_END}"
for rr in range(PLAN_START, PLAN_END + 1):
    i = rr - PLAN_START
    pl.cell(row=rr, column=1, value=i + 1).alignment = CENTER
    if i < len(sample):
        for j, v in enumerate(sample[i]):
            pl.cell(row=rr, column=2 + j, value=(None if v == "" else v))
    for col in range(2, 8):
        c = pl.cell(row=rr, column=col); c.fill = IN_FILL; c.font = font(size=10, color="0000FF")
        c.alignment = LEFT if col in (2, 4, 7) else CENTER
    W = f"$W{rr}"
    idx = lambda col: f"INDEX({LR(col)},{W})"
    f = {
        8: f'=IF({W}="","",{idx("C")})',
        9: f'=IF({W}="","",IF({idx("G")}="","",{idx("G")}))',
        10: f'=IF({W}="","",IF({idx("H")}="","",{idx("H")}))',
        11: f'=IF(OR($C{rr}="",$J{rr}=""),"",$C{rr}*PI()*($J{rr}/2)^2)',
        12: f'=IF($B{rr}="","",IF({W}="","Not in library",IF(OR({idx("E")}="",{idx("F")}=""),"—",IF(AND({ZONE}>={idx("E")},{ZONE}<={idx("F")}),"✓ OK","⚠ Zones "&{idx("E")}&"–"&{idx("F")}))))',
        13: f'=IF({W}="","",IF({idx("D")}="","",{idx("D")}))',
        14: f'=IF(OR({W}="",$E{rr}=""),"",IF({idx("K")}="","",$E{rr}+{idx("K")}))',
        15: f'=IF($B{rr}="","",IF($U{rr}="","—",IF(AND($U{rr}=1,$V{rr}=12),"Year-round",{CHOOSE_M("$U"+str(rr))}&IF($U{rr}=$V{rr},"","–"&{CHOOSE_M("$V"+str(rr))}))))',
        16: f'=IF(OR($C{rr}="",$F{rr}=""),"",$C{rr}*$F{rr})',
        17: f'=IF({W}="",0,IF({idx("N")}="Y",1,0))',
        18: f'=IF({W}="",0,IF({idx("O")}="Y",1,0))',
        19: f'=IF({W}="",0,IF({idx("P")}="Y",1,0))',
        20: f'=IF({W}="",0,IF({idx("Q")}="Y",1,0))',
        21: f'=IF({W}="","",IF({idx("L")}="","",{idx("L")}))',
        22: f'=IF({W}="","",IF({idx("M")}="","",{idx("M")}))',
        23: f'=IF($B{rr}="","",IFERROR(MATCH($B{rr},{LR("A")},0),""))',
    }
    for col, fx in f.items():
        c = pl.cell(row=rr, column=col, value=fx); c.font = font(size=10, color="777777" if col >= 17 else "000000")
        c.alignment = CENTER
        if col >= 17: c.fill = HELP_FILL
    pl.cell(row=rr, column=11).number_format = "#,##0"
    pl.cell(row=rr, column=16).number_format = "$#,##0"
    pl.cell(row=rr, column=6).number_format = "$#,##0.00"
    pl.cell(row=rr, column=5).number_format = "0"; pl.cell(row=rr, column=14).number_format = "0"
    for col in range(1, 24): pl.cell(row=rr, column=col).border = box
for col in "UVW": pl.column_dimensions[col].hidden = True
pl.freeze_panes = "C5"
dvs = DataValidation(type="list", formula1=f"='Species Library'!$A$5:$A${LIB_END}", allow_blank=True, showErrorMessage=False)
dvg = DataValidation(type="list", formula1="='Guild Builder'!$A$6:$A$25", allow_blank=True, showErrorMessage=False)
dvq = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0", allow_blank=True)
pl.add_data_validation(dvs); pl.add_data_validation(dvg); pl.add_data_validation(dvq)
dvs.add(f"B{PLAN_START}:B{PLAN_END}"); dvg.add(f"D{PLAN_START}:D{PLAN_END}"); dvq.add(f"C{PLAN_START}:C{PLAN_END}")
pl.conditional_formatting.add(f"L{PLAN_START}:L{PLAN_END}", FormulaRule(formula=[f'LEFT(L{PLAN_START},1)="⚠"'], fill=PatternFill("solid", fgColor="FBD9B0"), font=Font(color="9C4A00", bold=True)))
pl.conditional_formatting.add(f"L{PLAN_START}:L{PLAN_END}", FormulaRule(formula=[f'L{PLAN_START}="Not in library"'], fill=PatternFill("solid", fgColor="F4CCCC")))
pl.conditional_formatting.add(f"L{PLAN_START}:L{PLAN_END}", FormulaRule(formula=[f'L{PLAN_START}="✓ OK"'], font=Font(color="2F7D32", bold=True)))
pl["L4"].comment = Comment("Checks the plant's zone range against the zone on the Settings tab.", "Planner")
pl["K4"].comment = Comment("Area under the mature canopy: Qty × π × (Spread ÷ 2)². Layers overlap, so footprints can add up to more than the plot.", "Planner")
pl["N4"].comment = Comment("Planting Year + typical years to first harvest from the Species Library. Varies with nursery stock size.", "Planner")

PR = lambda col: f"'My Plan'!${col}${PLAN_START}:${col}${PLAN_END}"

# ---------------- Guild Builder ----------------
gb = wb.create_sheet("Guild Builder")
title(gb, "Guild Builder", "Name your guilds in column A (they appear in My Plan's Guild dropdown). Counts are numbers of plants.")
gb["A3"] = "A healthy guild covers 4+ layers and includes a nitrogen fixer, a nutrient accumulator, a pollinator plant, and a pest helper. Score = 1 point for each of those 5."
gb["A3"].font = font(size=9, italic=True, color="555555")
gh = ["Guild Name","Total Plants"] + LAYERS + ["Layers Filled","N-Fixers","Accumulators","Pollinator Plants","Pest Helpers","Health Score (0–5)","What's Missing"]
header(gb, 5, gh[:1], fill=PatternFill("solid", fgColor="B8860B")); header(gb, 5, gh[1:], start=2)
gb.row_dimensions[5].height = 36
gw = [20,9,9,10,8,11,12,7,7,9,9,14,11,9,11,44]
for i, w in enumerate(gw): gb.column_dimensions[chr(65 + i)].width = w
gnames = ["Apple Guild","Nut Edge","Berry Patch"]
for rr in range(6, 26):
    i = rr - 6
    a = gb.cell(row=rr, column=1, value=gnames[i] if i < len(gnames) else None)
    a.fill = IN_FILL; a.font = font(color="0000FF", bold=True)
    g = f"$A{rr}"
    gb.cell(row=rr, column=2, value=f'=IF({g}="","",SUMIFS({PR("C")},{PR("D")},{g}))')
    for k, layer in enumerate(LAYERS):
        gb.cell(row=rr, column=3 + k, value=f'=IF({g}="","",SUMIFS({PR("C")},{PR("D")},{g},{PR("H")},"{layer}"))')
    gb.cell(row=rr, column=10, value=f'=IF({g}="","",COUNTIF(C{rr}:I{rr},">0"))')
    for k, col in enumerate("QRST"):
        gb.cell(row=rr, column=11 + k, value=f'=IF({g}="","",SUMIFS({PR("C")},{PR("D")},{g},{PR(col)},1))')
    gb.cell(row=rr, column=15, value=f'=IF({g}="","",(J{rr}>=4)+(K{rr}>0)+(L{rr}>0)+(M{rr}>0)+(N{rr}>0))')
    gb.cell(row=rr, column=16, value=f'=IF({g}="","",IF(O{rr}=5,"✓ Well-rounded guild",MID(IF(J{rr}<4," · More layers ("&J{rr}&" of 7)","")&IF(K{rr}=0," · N-fixer","")&IF(L{rr}=0," · Accumulator","")&IF(M{rr}=0," · Pollinator plant","")&IF(N{rr}=0," · Pest helper",""),4,200)))')
    for col in range(1, 17):
        c = gb.cell(row=rr, column=col); c.border = box
        if col > 1: c.font = font(size=10); c.alignment = CENTER if col < 16 else LEFT
gb.conditional_formatting.add("O6:O25", CellIsRule(operator="equal", formula=["5"], fill=PatternFill("solid", fgColor="C6E0B4"), font=Font(bold=True, color="2F5233")))
gb.conditional_formatting.add("O6:O25", CellIsRule(operator="between", formula=["3", "4"], fill=PatternFill("solid", fgColor="FFF2CC")))
gb.conditional_formatting.add("O6:O25", CellIsRule(operator="between", formula=["0", "2"], fill=PatternFill("solid", fgColor="F8CBAD")))
gb.conditional_formatting.add("C6:I25", CellIsRule(operator="greaterThan", formula=["0"], fill=PatternFill("solid", fgColor="E2EFDA")))
gb.freeze_panes = "B6"
gb["A27"] = "Plants with no guild:"; gb["A27"].font = font(bold=True)
gb["B27"] = f'=SUM({PR("C")})-SUM(B6:B25)'; gb["B27"].font = font(); gb["B27"].alignment = CENTER

# ---------------- Harvest Calendar ----------------
hc = wb.create_sheet("Harvest Calendar")
title(hc, "Harvest Calendar", "● = typical harvest month once the plant is producing. Pulled from My Plan; nothing to type here.")
hc.column_dimensions["A"].width = 5; hc.column_dimensions["B"].width = 24; hc.column_dimensions["C"].width = 16; hc.column_dimensions["D"].width = 11
for k in range(12):
    hc.cell(row=3, column=5 + k, value=k + 1).font = font(size=7, color="BBBBBB")
    hc.cell(row=3, column=5 + k).alignment = CENTER
    hc.column_dimensions[chr(69 + k)].width = 6
header(hc, 4, ["#","Species","Guild","Starts"] + MONTHS)
for rr in range(PLAN_START, PLAN_END + 1):
    hc.cell(row=rr, column=1, value=f"='My Plan'!A{rr}")
    hc.cell(row=rr, column=2, value=f"=IF('My Plan'!B{rr}=\"\",\"\",'My Plan'!B{rr})")
    hc.cell(row=rr, column=3, value=f"=IF('My Plan'!D{rr}=\"\",\"\",'My Plan'!D{rr})")
    hc.cell(row=rr, column=4, value=f"='My Plan'!N{rr}")
    s, e = f"'My Plan'!$U{rr}", f"'My Plan'!$V{rr}"
    for k in range(12):
        col = chr(69 + k); m = f"{col}$3"
        hc.cell(row=rr, column=5 + k, value=f'=IF(OR($B{rr}="",{s}=""),"",IF(IF({s}<={e},AND({m}>={s},{m}<={e}),OR({m}>={s},{m}<={e})),"●",""))')
    for col in range(1, 17):
        c = hc.cell(row=rr, column=col); c.border = box; c.font = font(size=10, color="2F5233" if col > 4 else "000000")
        c.alignment = LEFT if col in (2, 3) else CENTER
    hc.cell(row=rr, column=4).number_format = "0"
tot = PLAN_END + 2
hc.cell(row=tot, column=2, value="Plantings in harvest").font = font(bold=True)
for k in range(12):
    col = chr(69 + k)
    c = hc.cell(row=tot, column=5 + k, value=f'=COUNTIF({col}{PLAN_START}:{col}{PLAN_END},"●")'); c.font = font(bold=True); c.alignment = CENTER; c.fill = L_FILL; c.border = box
hc.conditional_formatting.add(f"E{PLAN_START}:P{PLAN_END}", FormulaRule(formula=[f'E{PLAN_START}="●"'], fill=PatternFill("solid", fgColor="A9D08E")))
hc.freeze_panes = "E5"

# ---------------- Timeline ----------------
tl = wb.create_sheet("Timeline")
title(tl, "Timeline", "Year-by-year view of how the food forest comes into production. Uses First Harvest Year from My Plan.")
th = ["Year #","Calendar Year","Plants Planted","Planting Cost ($)","New Plants Producing","Total Plants Producing","% of Plants Producing"]
header(tl, 4, th)
for i, w in enumerate([9,12,12,15,15,15,15]): tl.column_dimensions[chr(65 + i)].width = w
tl.row_dimensions[4].height = 32
for n in range(1, 16):
    rr = 4 + n
    tl.cell(row=rr, column=1, value=f"Year {n}")
    tl.cell(row=rr, column=2, value=f"={START}+{n-1}").number_format = "0"
    tl.cell(row=rr, column=3, value=f'=SUMIFS({PR("C")},{PR("E")},B{rr})')
    tl.cell(row=rr, column=4, value=f'=SUMIFS({PR("P")},{PR("E")},B{rr})').number_format = "$#,##0;($#,##0);-"
    tl.cell(row=rr, column=5, value=f'=SUMIFS({PR("C")},{PR("N")},B{rr})')
    tl.cell(row=rr, column=6, value=f'=SUMIFS({PR("C")},{PR("N")},"<="&B{rr})')
    tl.cell(row=rr, column=7, value=f'=IF(SUM({PR("C")})=0,0,F{rr}/SUM({PR("C")}))').number_format = "0%"
    for col in range(1, 8):
        c = tl.cell(row=rr, column=col); c.border = box; c.alignment = CENTER; c.font = font(size=10)
tl.cell(row=21, column=1, value="Note: support plants with no harvest (e.g. clover, black locust) never count as 'producing'.").font = font(size=9, italic=True, color="555555")
ch = BarChart(); ch.type = "col"; ch.title = "Plants in Production by Year"; ch.style = 10
ch.add_data(Reference(tl, min_col=6, min_row=4, max_row=19), titles_from_data=True)
ch.set_categories(Reference(tl, min_col=2, min_row=5, max_row=19))
ch.y_axis.title = "Plants"; ch.x_axis.title = "Year"; ch.legend = None
ch.height = 8; ch.width = 18
ch.series[0].graphicalProperties.solidFill = MID
tl.add_chart(ch, "I4")

# ---------------- Dashboard ----------------
db = wb.create_sheet("Dashboard", 2)
title(db, "Dashboard", "Summary of your food forest plan. Updates as you edit My Plan and Settings.")
db.column_dimensions["A"].width = 3
for col in "BCDEFGHIJKLM": db.column_dimensions[col].width = 13
kpis = [
("Total Plants", f'=SUM({PR("C")})', "#,##0"),
("Species", f'=SUMPRODUCT(({PR("B")}<>"")/COUNTIF({PR("B")},{PR("B")}&""))', "0"),
("Total Cost", f'=SUM({PR("P")})', "$#,##0"),
("Canopy Coverage", f'=IF({AREA}=0,0,(SUMIFS({PR("K")},{PR("H")},"Canopy")+SUMIFS({PR("K")},{PR("H")},"Sub-canopy"))/{AREA})', "0%"),
("Zone Warnings", f'=COUNTIF({PR("L")},"⚠*")+COUNTIF({PR("L")},"Not in library")', "0"),
("First Harvest", f'=IF(COUNT({PR("N")})=0,"—",MIN({PR("N")}))', "0"),
]
for i, (lab, fx, fmt) in enumerate(kpis):
    col = 2 + i * 2
    db.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col + 1)
    db.merge_cells(start_row=5, start_column=col, end_row=6, end_column=col + 1)
    l = db.cell(row=4, column=col, value=lab); l.font = font(size=9, bold=True, color="FFFFFF"); l.fill = H_FILL; l.alignment = CENTER
    v = db.cell(row=5, column=col, value=fx); v.font = font(size=20, bold=True, color=DARK); v.fill = L_FILL; v.alignment = CENTER; v.number_format = fmt
db["B7"] = "Target max canopy:"; db["B7"].font = font(size=9, color="555555")
db["D7"] = f"={MAXC}"; db["D7"].number_format = "0%"; db["D7"].font = font(size=9, color="555555")
db["H7"] = f'=IF(H5>{MAXC},"Above target: crowded canopy","")'; db["H7"].font = font(size=9, color="9C4A00")
db["J7"] = '=IF(J5>0,"See Zone Check in My Plan","")'; db["J7"].font = font(size=9, color="9C4A00")
db.conditional_formatting.add("H5", FormulaRule(formula=[f"H5>{MAXC}"], font=Font(color="C00000", bold=True, size=20)))
db.conditional_formatting.add("J5", CellIsRule(operator="greaterThan", formula=["0"], font=Font(color="C00000", bold=True, size=20)))

# Layer table
header(db, 9, ["Layer","Plants","Plantings","Cost ($)"], start=2)
for k, layer in enumerate(LAYERS):
    rr = 10 + k
    db.cell(row=rr, column=2, value=layer)
    db.cell(row=rr, column=3, value=f'=SUMIFS({PR("C")},{PR("H")},B{rr})')
    db.cell(row=rr, column=4, value=f'=COUNTIF({PR("H")},B{rr})')
    db.cell(row=rr, column=5, value=f'=SUMIFS({PR("P")},{PR("H")},B{rr})').number_format = "$#,##0;($#,##0);-"
    for col in range(2, 6):
        c = db.cell(row=rr, column=col); c.border = box; c.font = font(size=10); c.alignment = CENTER if col > 2 else LEFT
rr = 17
db.cell(row=rr, column=2, value="Total").font = font(bold=True)
for col, L in ((3, "C"), (4, "D"), (5, "E")):
    c = db.cell(row=rr, column=col, value=f"=SUM({L}10:{L}16)"); c.font = font(bold=True); c.alignment = CENTER; c.border = box
db["E17"].number_format = "$#,##0"
db["B18"] = "Plants not in the library (no layer) are left out of this table."; db["B18"].font = font(size=8, italic=True, color="777777")

# Harvest by month table
header(db, 20, ["Month","Plantings in Harvest"], start=2)
for k, m in enumerate(MONTHS):
    rr = 21 + k
    db.cell(row=rr, column=2, value=m)
    db.cell(row=rr, column=3, value=f"='Harvest Calendar'!{chr(69+k)}{tot}")
    for col in (2, 3):
        c = db.cell(row=rr, column=col); c.border = box; c.font = font(size=10); c.alignment = CENTER

c1 = BarChart(); c1.type = "bar"; c1.title = "Plants by Layer"; c1.style = 10
c1.add_data(Reference(db, min_col=3, min_row=9, max_row=16), titles_from_data=True)
c1.set_categories(Reference(db, min_col=2, min_row=10, max_row=16))
c1.legend = None; c1.height = 7; c1.width = 14
c1.series[0].graphicalProperties.solidFill = MID
c1.y_axis.scaling.orientation = "minMax"; c1.x_axis.scaling.orientation = "maxMin"
db.add_chart(c1, "G9")
c2 = BarChart(); c2.type = "col"; c2.title = "Harvest Diversity by Month"; c2.style = 10
c2.add_data(Reference(db, min_col=3, min_row=20, max_row=32), titles_from_data=True)
c2.set_categories(Reference(db, min_col=2, min_row=21, max_row=32))
c2.legend = None; c2.height = 7; c2.width = 14; c2.y_axis.title = "Plantings"
c2.series[0].graphicalProperties.solidFill = "B8860B"
db.add_chart(c2, "G24")

for chart in (ch, c1, c2):
    chart.roundedCorners = False
    chart.x_axis.delete = False; chart.y_axis.delete = False
    chart.title.overlay = False
    for ax in (chart.x_axis, chart.y_axis):
        if ax.title is not None: ax.title.overlay = False

# order & print setup
order = ["Start Here","Settings","Dashboard","My Plan","Guild Builder","Harvest Calendar","Timeline","Species Library"]
wb._sheets = [wb[n] for n in order]
tabc = {"Start Here":DARK,"Settings":"B8860B","Dashboard":DARK,"My Plan":"B8860B","Guild Builder":MID,"Harvest Calendar":MID,"Timeline":MID,"Species Library":"8D6E63"}
for w in wb.worksheets:
    w.sheet_properties.tabColor = tabc[w.title]
    w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0
    w.sheet_properties.pageSetUpPr.fitToPage = True
    for row in w.iter_rows():
        for c in row:
            if c.font is None or c.font.name != F:
                from copy import copy as _c; ff=_c(c.font); ff.name=F; c.font = ff
wb.active = 0
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Food_Forest_Planner.xlsx")
wb.save(out); print("saved", out, len(S), "species")
