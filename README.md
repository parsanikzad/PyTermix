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

terminal = Terminal(
    mode="window",
    title="My Application",
    theme="cyberpunk",
    width=50,
)
terminal.print("Hello from PyTermix!")
```

Available modes:

- `classic` — writes plain text to the configured output stream.
- `window` — renders content inside a Unicode terminal frame.

## Themes

PyTermix includes seven named theme presets:

`midnight`, `dracula`, `cyberpunk`, `forest`, `sunset`, `nord`, and `monokai`.

You can also customize a theme:

```python
from pytermix import Theme, Terminal

custom = Theme().with_overrides(
    primary="#168BFF",
    success="#00C98D",
)

terminal = Terminal(mode="window", theme=custom)
terminal.print("Custom theme enabled")
```

## Components

The package provides reusable helpers for common CLI interfaces:

| Component | Purpose |
| --- | --- |
| `panel()` | Display content inside a Unicode panel |
| `banner()` | Create a framed banner |
| `table()` | Render aligned terminal tables |
| `progress()` | Create a progress bar |
| `Spinner` | Show an animated spinner while work runs |
| `prompt()` | Ask for text input |
| `confirm()` | Ask a yes/no question |
| `select()` / `menu()` | Let users choose from options |
| `LiveBorder` | Render framed messages with optional animated colors |

Example table:

```python
from pytermix import table

print(table(
    ["Task", "Status"],
    [
        ["Build", "Complete"],
        ["Tests", "Passing"],
    ],
    title="Project",
))
```

## Live dashboard (0.5.0 development)

The upcoming `Dashboard` API combines panels and progress bars into one view. In an interactive terminal, updates are redrawn in place instead of printing a new dashboard below the previous one.

```python
from pytermix import Dashboard
import time

app = Dashboard("My Application")
status = app.add_panel("Status", "Starting...")
progress = app.add_progress("Download", total=100)

app.run()

for value in range(0, 101, 10):
    with app.batch_update():
        status.update(f"Downloading... {value}%")
        progress.update(value)
    time.sleep(0.2)

app.stop()
```

Use `batch_update()` when changing multiple components together; the dashboard redraws once after the block. For non-interactive output streams (such as redirected logs), updates change the in-memory state without repeatedly appending snapshots. Call `refresh()` explicitly when you need another snapshot.

> This API is currently under development on the `feature/dashboard-0.5.0` branch. It is not part of the published 0.4.0 package yet.

## Colors and text effects

Use `paint()` with the `Color` and `Style` enums to apply ANSI colors and text styles.

```python
from pytermix import Color, Style, paint

print(paint("Build successful", color=Color.GREEN, styles=(Style.BOLD,)))
```

Additional helpers include `bold()`, `underline()`, `red()`, `green()`, `yellow()`, `blue()`, and `cyan()`.

## Animations and Termi

PyTermix includes small terminal-friendly effects such as `typing()`, `rainbow()`, `wave()`, `particles()`, and `celebration()`. The optional `Termi` companion provides a small terminal mascot.

Animations can be disabled where supported, which is useful for tests, logs, and non-interactive environments.

## Persian and RTL support

Install the optional Persian dependencies:

```bash
pip install "pytermix[persian]"
```

Then use the RTL helpers:

```python
from pytermix import rtl

rtl.print("سلام! به PyTermix خوش آمدید.")
print(rtl.panel("متن راست‌چین", title="وضعیت"))
```

## Development

Clone the repository and install the development extras:

```bash
git clone https://github.com/parsanikzad/PyTermix.git
cd PyTermix
python -m pip install -e ".[dev]"
pytest
```

## Project status

- Current published version: **0.4.0**
- Package: [PyPI – pytermix](https://pypi.org/project/pytermix/)
- Source code: [GitHub – parsanikzad/PyTermix](https://github.com/parsanikzad/PyTermix)

PyTermix is actively evolving. APIs may expand and improve in future releases.

## License

PyTermix is released under the [MIT License](LICENSE).
