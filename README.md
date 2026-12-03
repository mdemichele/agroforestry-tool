# agroforestry-tool
Agroforestry Tool For Designing Perennial Systems

# Goal of the Project
The first goal would be to make a suite of command line tools that would be helpful for either agroforestry design or small-scale farming. The point of it being a command line tool would be to make it as simple as possible to get the needed information. Farmers are busy. This helps them get exactly the answers they need and nothing else. We can make this a no-nonesense data machine. Saves time. Part of the goal might be to make the usage of the command line the least daunting possible for someone who might not have ever used the command line before.
# Installing

You need Python 3.9 or newer. From this folder, run:

```bash
pip install .
```

That gives you the `agro` command. Run `agro --help` to see what it can do, or `agro map --help` for examples.

# The mapping tool: `agro map`

`agro map` lays out planting rows on a rectangular plot. It shows you:

- a map of where each plant goes,
- how many of each plant you need, and
- the planting density (plants per hectare, or per acre if you use feet).

Give it the plot's **length** (the direction the rows run) and **width** (across the rows), what goes in each row, and how far apart the rows are:

```bash
agro map 50 30 --row Avocado@8 --row Banana+Coffee@3 --row-spacing 4 --edge 1 --stagger
```

```
Plot: 50 x 30 m (1500 sq m), 8 rows

  Map  Plant    Spacing  Count
   A   Avocado      8 m     26
   B   Banana       3 m     34
   C   Coffee       3 m     32
       Total                92

Density: about 613 plants per hectare
```

(The text map of the plot is printed above the counts.)

## Row patterns

| Pattern | Meaning |
| --- | --- |
| `Avocado@8` | avocado every 8 along the row |
| `Banana+Coffee@3` | banana, coffee, banana, coffee… 3 apart |

Give `--row` more than once and the rows take turns: with the example above, row 1 is avocado, row 2 is banana and coffee, row 3 is avocado again, and so on.

## Options

| Option | What it does |
| --- | --- |
| `--row-spacing N` | distance between rows (required) |
| `--edge N` | space to keep clear along the plot boundary, e.g. for a path or fence |
| `--stagger` | shift every other row of each pattern by half a spacing, so plants form triangles instead of squares |
| `--units ft` | label distances in feet (default is metres); use the same unit for every number |
| `--csv FILE` | save every plant's row and position, for staking out the plot in the field |
| `--svg FILE` | save a to-scale drawing you can open in a browser or print; each circle is as wide as that plant's spacing |
| `--no-map` | only print the counts |
| `--width-chars N` | make the text map narrower or wider (default 72) |

Positions in the CSV are measured from the plot's top-left corner: `x` along the rows, `y` across them.

# Running the tests

```bash
pip install pytest
python -m pytest
```
