"""Adds weekday, month and day labels to the snake SVGs made by Platane/snk.

Usage: python legenda.py dist/*.svg  (files with "dark" in the name get the dark theme color)
"""

import re
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

CELL = 16  # px between cells in the SVG
LEFT, TOP = 34, 30  # extra room for the labels
WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def last_day(row: int, today):
    """Date of the last cell: today, or a neighbor day if the calendar is in another time zone."""
    for shift in (0, -1, 1):
        day = today + timedelta(days=shift)
        if day.isoweekday() % 7 == row:
            return day
    raise ValueError(f"the last cell (row {row}) does not match {today}")


def add_labels(svg: str, color: str, today) -> str:
    """Return the SVG with a wider viewBox and the labels around the grid."""
    cells = [
        (int(float(x) // CELL), int(float(y) // CELL))
        for x, y in re.findall(r'<rect class="c[^"]*" x="([\d.]+)" y="([\d.]+)"', svg)
    ]
    if len(cells) < 300:
        raise ValueError(f"only {len(cells)} days in the grid: the calendar was not read")
    last_column, last_row = max(cells)
    last_sunday = last_day(last_row, today) - timedelta(days=last_row)

    texts = [
        f'<text x="-20" y="{row * CELL + 11.5}" text-anchor="end">{name}</text>'
        for row, name in enumerate(WEEKDAYS)
    ]
    month, label_column = None, -3
    for column in range(last_column + 1):
        sunday = last_sunday - timedelta(weeks=last_column - column)
        x = column * CELL + CELL / 2
        if column % 2 == last_column % 2:  # every other week, so the numbers can breathe
            texts.append(f'<text x="{x}" y="-35" text-anchor="middle">{sunday.day}</text>')
        if sunday.month != month:
            if month is None and sunday.day > 14:  # too close to the next month's label
                month = sunday.month
                continue
            month = sunday.month
            if column - label_column >= 3:
                name = MONTHS[month - 1]
                texts.append(f'<text x="{column * CELL + 2}" y="-49" font-weight="600">{name}</text>')
                label_column = column

    x, y, width, height = map(int, re.search(r'viewBox="(\S+) (\S+) (\S+) (\S+)"', svg).groups())
    width, height = width + LEFT, height + TOP
    svg = re.sub(
        r'viewBox="[^"]*" width="\d+" height="\d+"',
        f'viewBox="{x - LEFT} {y - TOP} {width} {height}" width="{width}" height="{height}"',
        svg,
        count=1,
    )
    font = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
    group = f'<g fill="{color}" font-size="10" font-family="{font}">{"".join(texts)}</g>'
    return svg.replace("</svg>", f"{group}</svg>")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        file = Path(name)
        color = "#9198a1" if "dark" in file.name else "#59636e"
        svg = add_labels(file.read_text(encoding="utf-8"), color, datetime.now(UTC).date())
        file.write_text(svg, encoding="utf-8")
