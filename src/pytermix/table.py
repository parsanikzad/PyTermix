"""Unicode terminal tables."""
from __future__ import annotations
from .colors import Color, paint

def table(headers: list[object] | tuple[object, ...],
          rows: list[list[object] | tuple[object, ...]] | tuple = (),
          *, title: str | None = None, border_color: Color | str | None = None,
          header_color: Color | str | None = Color.CYAN,
          align: str = "left") -> str:
    """Render a table and return it as a string."""
    if not headers: raise ValueError("headers cannot be empty")
    if align not in {"left", "center", "right"}:
        raise ValueError("align must be 'left', 'center' or 'right'")
    header_values = [str(value) for value in headers]
    data = [[str(value) for value in row] for row in rows]
    if any(len(row) != len(header_values) for row in data):
        raise ValueError("every row must have the same number of cells as headers")
    widths = [max(len(header_values[i]), *(len(row[i]) for row in data))
              for i in range(len(header_values))]
    def cell(value: str, width: int) -> str:
        if align == "center": return value.center(width)
        if align == "right": return value.rjust(width)
        return value.ljust(width)
    def line(left: str, middle: str, right: str) -> str:
        return left + middle.join("─" * (width + 2) for width in widths) + right
    output = [line("┌", "┬", "┐")]
    header = "│" + "│".join(f" {cell(v, w)} " for v, w in zip(header_values, widths)) + "│"
    if header_color is not None: header = paint(header, color=header_color)
    output.append(header)
    output.append(line("├", "┼", "┤"))
    for row in data:
        output.append("│" + "│".join(f" {cell(v, w)} " for v, w in zip(row, widths)) + "│")
    output.append(line("└", "┴", "┘"))
    if title: output.insert(0, str(title))
    rendered = "\n".join(output)
    return paint(rendered, color=border_color) if border_color is not None else rendered
