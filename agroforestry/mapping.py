"""Lay out planting rows on a rectangular plot and draw the result.

The plot is ``length`` long (the direction the rows run) and ``width`` wide
(the direction you walk to get from one row to the next). Rows start
``edge`` in from the plot boundary and are ``row_spacing`` apart. Each row
follows a row pattern such as ``Banana+Coffee@3``: alternate banana and
coffee, one plant every 3 units. When several patterns are given, rows cycle
through them in order.

Everything here is unit-free: use metres or feet consistently.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from xml.sax.saxutils import escape

EPSILON = 1e-9


class LayoutError(ValueError):
    """A problem with the inputs, worded so it can be shown to the user."""


@dataclass(frozen=True)
class RowPattern:
    species: tuple[str, ...]
    spacing: float

    @classmethod
    def parse(cls, text: str) -> "RowPattern":
        """Read a pattern like ``Avocado@8`` or ``Banana+Coffee@3``."""
        names, sep, spacing_text = text.rpartition("@")
        if not sep or not names.strip():
            raise LayoutError(
                f"Row pattern '{text}' needs a plant name and a spacing, "
                "like 'Avocado@8' or 'Banana+Coffee@3'."
            )
        try:
            spacing = float(spacing_text)
        except ValueError:
            raise LayoutError(
                f"In row pattern '{text}', '{spacing_text}' is not a number."
            ) from None
        if spacing <= 0:
            raise LayoutError(f"In row pattern '{text}', spacing must be more than 0.")
        species = tuple(name.strip() for name in names.split("+"))
        if any(not name for name in species):
            raise LayoutError(f"Row pattern '{text}' has an empty plant name.")
        return cls(species, spacing)


@dataclass(frozen=True)
class Plant:
    number: int
    species: str
    row: int
    x: float  # distance along the row, from the plot's left edge
    y: float  # distance across the rows, from the plot's top edge


@dataclass
class Layout:
    length: float
    width: float
    plants: list[Plant]
    rows: int
    spacing_by_species: dict[str, float]

    @property
    def area(self) -> float:
        return self.length * self.width

    def counts(self) -> dict[str, int]:
        counts = {name: 0 for name in self.spacing_by_species}
        for plant in self.plants:
            counts[plant.species] += 1
        return counts


def _positions(start: float, stop: float, step: float) -> list[float]:
    positions = []
    i = 0
    while start + i * step <= stop + EPSILON:
        positions.append(round(start + i * step, 6))
        i += 1
    return positions


def build_layout(
    length: float,
    width: float,
    patterns: list[RowPattern],
    row_spacing: float,
    edge: float = 0.0,
    stagger: bool = False,
) -> Layout:
    """Place every plant on the plot and return the layout."""
    if length <= 0 or width <= 0:
        raise LayoutError("Plot length and width must both be more than 0.")
    if row_spacing <= 0:
        raise LayoutError("Row spacing must be more than 0.")
    if edge < 0:
        raise LayoutError("Edge distance cannot be negative.")
    if not patterns:
        raise LayoutError("Give at least one row pattern, like --row Avocado@8.")
    if 2 * edge > width or 2 * edge > length:
        raise LayoutError(
            f"An edge of {edge:g} on each side leaves no room on a "
            f"{length:g} x {width:g} plot."
        )

    spacing_by_species: dict[str, float] = {}
    for pattern in patterns:
        for name in pattern.species:
            spacing_by_species.setdefault(name, pattern.spacing)

    plants: list[Plant] = []
    row_ys = _positions(edge, width - edge, row_spacing)
    for row_index, y in enumerate(row_ys):
        pattern = patterns[row_index % len(patterns)]
        # Stagger against the previous row of the *same* pattern, so with
        # alternating patterns each crop still ends up in a triangular grid.
        repeat = row_index // len(patterns)
        offset = pattern.spacing / 2 if stagger and repeat % 2 else 0.0
        xs = _positions(edge + offset, length - edge, pattern.spacing)
        for i, x in enumerate(xs):
            plants.append(
                Plant(
                    number=len(plants) + 1,
                    species=pattern.species[i % len(pattern.species)],
                    row=row_index + 1,
                    x=x,
                    y=y,
                )
            )
    return Layout(length, width, plants, len(row_ys), spacing_by_species)


def assign_symbols(names: list[str]) -> dict[str, str]:
    """Give each species a single map character, preferring its initial."""
    symbols: dict[str, str] = {}
    used: set[str] = set()
    fallback = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789*#@%&")
    for name in names:
        letters = [c.upper() for c in name if c.isalnum()]
        choice = next((c for c in letters if c not in used), None)
        if choice is None:
            choice = next((c for c in fallback if c not in used), "?")
        symbols[name] = choice
        used.add(choice)
    return symbols


def render_text(layout: Layout, symbols: dict[str, str], columns: int = 72) -> str:
    """Draw the plot as a text map that fits in ``columns`` characters."""
    inner_cols = max(columns - 2, 10)
    # Terminal characters are about twice as tall as they are wide.
    inner_rows = max(round(inner_cols * layout.width / layout.length / 2), 3)
    grid = [[" "] * inner_cols for _ in range(inner_rows)]
    for plant in layout.plants:
        col = round(plant.x / layout.length * (inner_cols - 1))
        line = round(plant.y / layout.width * (inner_rows - 1))
        cell = grid[line][col]
        symbol = symbols[plant.species]
        # Two plants sharing a character cell are both still in the CSV;
        # mark the clash so the map does not hide that it is crowded.
        grid[line][col] = symbol if cell in (" ", symbol) else "+"
    border = "+" + "-" * inner_cols + "+"
    body = ["|" + "".join(row) + "|" for row in grid]
    return "\n".join([border, *body, border])


def render_summary(layout: Layout, symbols: dict[str, str], units: str) -> str:
    counts = layout.counts()
    name_width = max(len("Plant"), *(len(n) for n in counts))
    lines = [
        f"Plot: {layout.length:g} x {layout.width:g} {units} "
        f"({layout.area:g} sq {units}), {layout.rows} rows",
        "",
        f"  Map  {'Plant':<{name_width}}  Spacing  Count",
    ]
    for name, count in counts.items():
        spacing = f"{layout.spacing_by_species[name]:g} {units}"
        lines.append(f"  {symbols[name]:^3}  {name:<{name_width}}  {spacing:>7}  {count:>5}")
    lines.append(f"  {'':3}  {'Total':<{name_width}}  {'':>7}  {len(layout.plants):>5}")
    density = _density(layout, units)
    if density:
        lines.extend(["", density])
    return "\n".join(lines)


def _density(layout: Layout, units: str) -> str | None:
    per_unit = {"m": (10_000, "hectare"), "ft": (43_560, "acre")}
    if units not in per_unit or not layout.plants:
        return None
    area_per, label = per_unit[units]
    density = len(layout.plants) / layout.area * area_per
    return f"Density: about {density:,.0f} plants per {label}"


def to_csv(layout: Layout) -> str:
    """Plant positions, one per line, for staking out the plot in the field."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["number", "species", "row", "x", "y"])
    for p in layout.plants:
        writer.writerow([p.number, p.species, p.row, f"{p.x:g}", f"{p.y:g}"])
    return out.getvalue()


# Colour-blind-friendly palette (Okabe-Ito), repeated if there are many species.
PALETTE = ["#009E73", "#E69F00", "#56B4E9", "#D55E00", "#CC79A7", "#0072B2", "#F0E442", "#000000"]


def to_svg(layout: Layout, symbols: dict[str, str], units: str, max_px: int = 900) -> str:
    """Draw the plot to scale. Each plant's circle spans its in-row spacing."""
    scale = max_px / max(layout.length, layout.width)
    # Canopies can reach past the plot boundary; leave room so none is cut off.
    pad = max(layout.spacing_by_species.values()) / 2 * scale + 20
    legend_h = 24 * len(layout.spacing_by_species) + 10
    w = layout.length * scale + 2 * pad
    h = layout.width * scale + 2 * pad + legend_h
    colours = {
        name: PALETTE[i % len(PALETTE)]
        for i, name in enumerate(layout.spacing_by_species)
    }
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
        f'viewBox="0 0 {w:.1f} {h:.1f}" font-family="sans-serif" font-size="13">',
        f'<rect x="{pad:.1f}" y="{pad:.1f}" width="{layout.length * scale:.1f}" '
        f'height="{layout.width * scale:.1f}" fill="#f6f1e4" stroke="#5b4a2f" stroke-width="2"/>',
    ]
    for p in layout.plants:
        r = layout.spacing_by_species[p.species] / 2 * scale
        cx, cy = pad + p.x * scale, pad + p.y * scale
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{colours[p.species]}" '
            f'fill-opacity="0.35" stroke="{colours[p.species]}">'
            f"<title>#{p.number} {escape(p.species)} (row {p.row}, "
            f"{p.x:g}, {p.y:g} {escape(units)})</title></circle>"
        )
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2" fill="{colours[p.species]}"/>')
    y = 2 * pad + layout.width * scale + 14
    counts = layout.counts()
    for name in layout.spacing_by_species:
        parts.append(f'<circle cx="{pad + 8:.1f}" cy="{y - 4:.1f}" r="7" fill="{colours[name]}"/>')
        parts.append(
            f'<text x="{pad + 22:.1f}" y="{y:.1f}">{escape(symbols[name])}  {escape(name)}: '
            f"{counts[name]} plants, {layout.spacing_by_species[name]:g} {escape(units)} apart</text>"
        )
        y += 24
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
