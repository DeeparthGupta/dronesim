# Architecture

## Purpose

Dronesim is a Python simulation project. Its current application is a small,
interactive grid-world prototype built with Pygame.

## World state and coordinates

[`World`](../src/dronesim/main.py#L19) stores `height` and `width` as positive
integer cell counts. Its constructor uses
[`positive_integer_check()`](../src/dronesim/main.py#L37) to validate both
dimensions, raises `ValueError` for invalid values, and converts accepted
values to integers before storing them. Positive whole-valued numbers such as
`3.0` and integer text such as `"3"` are accepted. Fractional values such as
`1.5`, booleans, nonpositive values, and failed conversions are rejected.

[`World.contains()`](../src/dronesim/main.py#L27) checks `(x, y)` positions
against half-open bounds: `0 <= x < width` and `0 <= y < height`. It performs
bounds comparisons without validating coordinate types.

The grid uses a top-left origin, with x increasing right and y increasing down.
The cursor is stored separately from `World` in the application loop. It starts
at `(0, 0)` and moves by integer cell offsets from the arrow keys. A candidate
position replaces the cursor only when `World.contains()` returns true.

## Viewer configuration and rendering

[`parse_args()`](../src/dronesim/main.py#L64) accepts independent `--width` and
`--height` options, each defaulting to 10 cells, and `--cell-side`, defaulting to
32 pixels. All three options use
[`positive_integer_argument()`](../src/dronesim/main.py#L57), which calls the
shared boolean validator, raises `argparse.ArgumentTypeError` for invalid
input, and returns an integer for accepted input. The validator returns a
boolean without raising the caller's exceptions. It accepts integer text after
successful positive conversion and checks numeric equality with the converted
integer to reject truncation. Text such as `"1.5"` or `"3.0"` fails integer
conversion and returns `False`.

[`main()`](../src/dronesim/main.py#L82) creates the Pygame window with pixel
dimensions `(width * cell_side, height * cell_side)`.
[`draw_grid()`](../src/dronesim/main.py#L72) multiplies cell indices by the
pixel cell size to draw horizontal and vertical grid lines.
[`cell_rect()`](../src/dronesim/main.py#L32) performs the same multiplication
to produce the cursor's pixel rectangle.

Each frame fills the background, draws the grid, fills and outlines the cursor
cell, and updates the display. The loop calls
[`clock.tick_busy_loop(60)`](../src/dronesim/main.py#L131) to target 60 FPS
using busy-loop timing. Its elapsed-time return value is not used to update
world or cursor state; cursor movement is driven by keyboard events. A window
close event exits the loop, and the cleanup calls `pygame.quit()`.

## Package entry point

[`pyproject.toml`](../pyproject.toml) registers the `dronesim` command as
`dronesim:main`. [`__init__.py`](../src/dronesim/__init__.py) re-exports the
function defined in [`main.py`](../src/dronesim/main.py#L82).
