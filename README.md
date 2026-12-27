# PyTermix

<p align="center">
  <strong>More Than a Library. A Developer’s Companion.</strong>
  <br />
  A modern Python toolkit for colorful terminal output and reusable CLI components.
</p>

<p align="center">
  <a href="https://pypi.org/project/pytermix/"><img src="https://img.shields.io/pypi/v/pytermix.svg" alt="PyPI version" /></a>
  <a href="https://pypi.org/project/pytermix/"><img src="https://img.shields.io/pypi/pyversions/pytermix.svg" alt="Python versions" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License" /></a>
</p>

PyTermix helps you build expressive command-line experiences without having to assemble every visual element yourself. It includes terminal rendering, themes, colors, panels, tables, progress bars, prompts, animations, and optional Persian/Arabic text helpers.

## Installation

Requires Python 3.10 or newer.

```bash
pip install pytermix
```

For Persian and Arabic text shaping and bidirectional display, install the optional dependencies:

```bash
pip install "pytermix[persian]"
```

For development and testing:

```bash
pip install "pytermix[dev]"
```

## Quick start

```python
from pytermix import Terminal, panel, progress

terminal = Terminal()
terminal.print("Welcome to PyTermix!")
print(panel("Your application is ready.", title="Status"))
print(progress(7, 10, label="Loading"))
```

## Terminal renderer

Use classic output when you want normal terminal text, or window mode for a framed terminal-style view.

```python
from pytermix import Terminal

terminal = Terminal(mode="window", title="My Application", theme="cyberpunk", width=50)
terminal.print("Hello from PyTermix!")
```

Available modes: `classic` writes plain text; `window` renders a Unicode terminal frame.

## Themes

PyTermix includes seven presets: `midnight`, `dracula`, `cyberpunk`, `forest`, `sunset`, `nord`, and `monokai`.

```python
from pytermix import Theme, Terminal

custom = Theme().with_overrides(primary="#168BFF", success="#00C98D")
Terminal(mode="window", theme=custom).print("Custom theme enabled")
```

## Components

| Component | Purpose |
| --- | --- |
| `panel()` | Unicode information panel |
| `banner()` | Framed banner |
| `table()` | Aligned terminal table |
| `progress()` | Progress bar |
| `Spinner` | Animated activity indicator |
| `prompt()` / `confirm()` | User input |
| `select()` / `menu()` | Interactive choices |
| `LiveBorder` | Framed messages with optional animated colors |

## Live dashboard (0.5.0 development)

Create multi-column terminal dashboards with live panels, colored status cards, and progress bars. Updates redraw in place in interactive terminals.

```python
import time
from pytermix import Dashboard

app = Dashboard("Deployment Monitor", columns=2, width=80)
api = app.add_status("API", "Online", status="success")
database = app.add_status("Database", "Connected", status="success")
worker = app.add_status("Worker", "Starting", status="warning")
download = app.add_progress("Deployment", total=100, color="36")

app.run()
for value in range(0, 101, 10):
    with app.batch_update():
        worker.update("Deploying" if value < 100 else "Ready")
        download.update(value)
    time.sleep(0.3)
app.stop()
```

### Example output

The following is a plain-text preview of the final dashboard frame. Status colors are shown without ANSI color codes so the example remains readable on GitHub mobile.

```text
┌ PyTermix Dashboard ┐
│ Deployment Monitor  │
└─────────────────────┘

┌ API ─────────────────────────────────┐  ┌ Database ───────────────────────────┐
│ Online                              │  │ Connected                           │
└─────────────────────────────────────┘  └─────────────────────────────────────┘

┌ Worker ─────────────────────────────┐
│ Ready                               │
└─────────────────────────────────────┘

Deployment [████████████████████████] 100%
```

- `columns` controls how many information panels appear on each row.
- `width` sets the dashboard layout width; when omitted, the terminal width is detected.
- `add_status(label, value, status=...)` supports `success`, `warning`, `error`, and `info`.
- `batch_update()` groups changes into one redraw.
- Non-interactive streams receive a snapshot; call `refresh()` for another snapshot.

> Dashboard is under development on `feature/dashboard-0.5.0`; it is not included in the published 0.4.0 package.

## Colors and text effects

```python
from pytermix import Color, Style, paint

print(paint("Build successful", color=Color.GREEN, styles=(Style.BOLD,)))
```

Helpers include `bold()`, `underline()`, `red()`, `green()`, `yellow()`, `blue()`, and `cyan()`.

## Animations and Termi

Effects include `typing()`, `rainbow()`, `wave()`, `particles()`, and `celebration()`. The optional `Termi` companion provides a small terminal mascot.

## Persian and RTL support

Install optional dependencies with `pip install "pytermix[persian]"`, then:

```python
from pytermix import rtl

rtl.print("سلام! به PyTermix خوش آمدید.")
print(rtl.panel("متن راست‌چین", title="وضعیت"))
```

## Development

```bash
git clone https://github.com/parsanikzad/PyTermix.git
cd PyTermix
python -m pip install -e ".[dev]"
pytest
```

## Project status

- Current published version: **0.4.0**
- Package: [PyPI – pytermix](https://pypi.org/project/pytermix/)
- Source: [GitHub – parsanikzad/PyTermix](https://github.com/parsanikzad/PyTermix)

## License

MIT
