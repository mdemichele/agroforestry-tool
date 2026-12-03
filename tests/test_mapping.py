import csv
import io

import pytest

from agroforestry.cli import main
from agroforestry.mapping import (
    LayoutError,
    RowPattern,
    assign_symbols,
    build_layout,
    render_text,
    to_csv,
    to_svg,
)


def test_parse_single_and_alternating_patterns():
    assert RowPattern.parse("Avocado@8") == RowPattern(("Avocado",), 8.0)
    assert RowPattern.parse(" Banana + Coffee @2.5") == RowPattern(("Banana", "Coffee"), 2.5)


@pytest.mark.parametrize("text", ["Avocado", "@3", "Avocado@x", "Avocado@0", "Banana+@3"])
def test_parse_rejects_bad_patterns(text):
    with pytest.raises(LayoutError):
        RowPattern.parse(text)


def test_rows_and_plants_include_both_ends():
    layout = build_layout(16, 12, [RowPattern.parse("Avocado@8")], row_spacing=6)
    assert layout.rows == 3  # y = 0, 6, 12
    assert [(p.x, p.y) for p in layout.plants if p.row == 1] == [(0, 0), (8, 0), (16, 0)]
    assert layout.counts() == {"Avocado": 9}


def test_edge_keeps_plants_off_the_boundary():
    layout = build_layout(20, 10, [RowPattern.parse("Tree@4")], row_spacing=3, edge=2)
    assert all(2 <= p.x <= 18 and 2 <= p.y <= 8 for p in layout.plants)
    assert layout.rows == 3  # y = 2, 5, 8


def test_rows_cycle_patterns_and_alternate_species():
    patterns = [RowPattern.parse("Avocado@8"), RowPattern.parse("Banana+Coffee@3")]
    layout = build_layout(9, 8, patterns, row_spacing=4)
    row2 = [p.species for p in layout.plants if p.row == 2]
    assert row2 == ["Banana", "Coffee", "Banana", "Coffee"]
    assert {p.species for p in layout.plants if p.row in (1, 3)} == {"Avocado"}


def test_stagger_offsets_every_other_row():
    layout = build_layout(10, 4, [RowPattern.parse("Tree@4")], row_spacing=2, stagger=True)
    assert [p.x for p in layout.plants if p.row == 1] == [0, 4, 8]
    assert [p.x for p in layout.plants if p.row == 2] == [2, 6, 10]


def test_stagger_alternates_within_each_pattern():
    patterns = [RowPattern.parse("Tree@4"), RowPattern.parse("Shrub@2")]
    layout = build_layout(8, 6, patterns, row_spacing=2, stagger=True)
    first_x = {p.row: p.x for p in reversed(layout.plants)}
    assert first_x == {1: 0, 2: 0, 3: 2, 4: 1}


def test_floating_point_spacing_does_not_drop_the_last_plant():
    layout = build_layout(0.9, 1, [RowPattern.parse("Herb@0.3")], row_spacing=1)
    assert [p.x for p in layout.plants if p.row == 1] == [0, 0.3, 0.6, 0.9]


def test_edge_too_large_is_an_error():
    with pytest.raises(LayoutError):
        build_layout(10, 4, [RowPattern.parse("Tree@4")], row_spacing=2, edge=3)


def test_symbols_are_unique():
    assert assign_symbols(["Banana", "Breadfruit", "Bamboo"]) == {
        "Banana": "B", "Breadfruit": "R", "Bamboo": "A",
    }


def test_text_map_shape_and_symbols():
    layout = build_layout(40, 20, [RowPattern.parse("Avocado@10")], row_spacing=10)
    text = render_text(layout, {"Avocado": "A"}, columns=42)
    lines = text.splitlines()
    assert all(len(line) == 42 for line in lines)
    assert text.count("A") == 15


def test_csv_lists_every_plant():
    layout = build_layout(16, 12, [RowPattern.parse("Avocado@8")], row_spacing=6)
    rows = list(csv.DictReader(io.StringIO(to_csv(layout))))
    assert len(rows) == 9
    assert rows[-1] == {"number": "9", "species": "Avocado", "row": "3", "x": "16", "y": "12"}


def test_svg_escapes_names():
    layout = build_layout(10, 10, [RowPattern.parse("Mango <Haden>@5")], row_spacing=5)
    svg = to_svg(layout, assign_symbols(["Mango <Haden>"]), "m")
    assert "<Haden>" not in svg and "&lt;Haden&gt;" in svg
    assert svg.count("<title>") == 9


def test_cli_prints_counts_and_writes_files(tmp_path, capsys):
    csv_path, svg_path = tmp_path / "stakes.csv", tmp_path / "plan.svg"
    code = main([
        "map", "50", "30", "--row", "Avocado@8", "--row", "Banana+Coffee@3",
        "--row-spacing", "6", "--edge", "1", "--csv", str(csv_path), "--svg", str(svg_path),
    ])
    out = capsys.readouterr().out
    assert code == 0
    assert "Total" in out and "per hectare" in out
    assert csv_path.read_text().startswith("number,species,row,x,y")
    assert svg_path.read_text().startswith("<svg")


def test_cli_reports_bad_input_without_traceback(capsys):
    code = main(["map", "50", "30", "--row", "Avocado", "--row-spacing", "6"])
    err = capsys.readouterr().err
    assert code == 2
    assert err.startswith("agro: Row pattern 'Avocado'")
