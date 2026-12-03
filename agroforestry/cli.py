"""The ``agro`` command."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from agroforestry import __version__
from agroforestry.mapping import (
    LayoutError,
    RowPattern,
    assign_symbols,
    build_layout,
    render_summary,
    render_text,
    to_csv,
    to_svg,
)

MAP_EXAMPLES = """\
examples:
  A 50 x 30 m plot, avocado every 8 m in every row, rows 6 m apart:
    agro map 50 30 --row Avocado@8 --row-spacing 6

  Alternate a row of avocado with a row of banana and coffee, staggered:
    agro map 50 30 --row Avocado@8 --row Banana+Coffee@3 --row-spacing 4 --stagger

  Leave 2 m at the edges and save files for the field and for printing:
    agro map 50 30 --row Avocado@8 --row-spacing 6 --edge 2 --csv stakes.csv --svg plan.svg

row patterns:
  NAME@SPACING         one kind of plant, SPACING apart along the row
  NAME+NAME@SPACING    alternate plants along the row, SPACING apart
  Give --row more than once and rows take turns using each pattern.
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agro",
        description="Simple tools for agroforestry design and small-scale farming.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")

    map_cmd = commands.add_parser(
        "map",
        help="lay out planting rows on a plot and draw a map",
        description=(
            "Lay out planting rows on a rectangular plot. Prints a map, "
            "how many of each plant you need, and planting density."
        ),
        epilog=MAP_EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    map_cmd.add_argument("length", type=float, help="plot length, the direction the rows run")
    map_cmd.add_argument("width", type=float, help="plot width, across the rows")
    map_cmd.add_argument(
        "--row", dest="rows", action="append", required=True, metavar="PATTERN",
        help="what to plant in a row, e.g. Avocado@8 or Banana+Coffee@3 (repeatable)",
    )
    map_cmd.add_argument(
        "--row-spacing", type=float, required=True, metavar="N",
        help="distance between rows",
    )
    map_cmd.add_argument(
        "--edge", type=float, default=0.0, metavar="N",
        help="distance to keep clear along the plot boundary (default: 0)",
    )
    map_cmd.add_argument(
        "--stagger", action="store_true",
        help="shift alternate rows of each pattern by half a spacing (triangular planting)",
    )
    map_cmd.add_argument(
        "--units", default="m", metavar="UNITS",
        help="unit label for all distances, e.g. m or ft (default: m)",
    )
    map_cmd.add_argument(
        "--width-chars", type=int, default=72, metavar="N",
        help="how wide to draw the text map (default: 72)",
    )
    map_cmd.add_argument("--csv", type=Path, metavar="FILE", help="save plant positions as CSV")
    map_cmd.add_argument("--svg", type=Path, metavar="FILE", help="save a to-scale drawing as SVG")
    map_cmd.add_argument("--no-map", action="store_true", help="only print the plant counts")
    map_cmd.set_defaults(handler=run_map)
    return parser


def run_map(args: argparse.Namespace) -> int:
    patterns = [RowPattern.parse(text) for text in args.rows]
    layout = build_layout(
        length=args.length,
        width=args.width,
        patterns=patterns,
        row_spacing=args.row_spacing,
        edge=args.edge,
        stagger=args.stagger,
    )
    symbols = assign_symbols(list(layout.spacing_by_species))
    if not args.no_map:
        print(render_text(layout, symbols, columns=args.width_chars))
        print()
    print(render_summary(layout, symbols, args.units))
    if not layout.plants:
        print("\nNothing fits: try a smaller spacing, row spacing or edge.")
    if args.csv:
        args.csv.write_text(to_csv(layout))
        print(f"\nSaved plant positions to {args.csv}")
    if args.svg:
        args.svg.write_text(to_svg(layout, symbols, args.units))
        print(f"Saved drawing to {args.svg}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "handler", None):
        parser.print_help()
        return 0
    try:
        return args.handler(args)
    except LayoutError as error:
        print(f"agro: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"agro: could not save file: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
