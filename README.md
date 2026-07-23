# Projectile Motion

A Tkinter app that visualizes projectile motion. Enter an initial velocity,
launch angle, and gravity (or drag the sliders), and it calculates the
horizontal range, maximum height, and flight time, then animates the
trajectory on a canvas.

## Running

Requires Python 3.8+ with Tkinter. No third-party dependencies.

On this Mac, double-click `Projectile Motion.command`, or run:

```bash
~/.local/python3.12/bin/python3.12 mainWindow.py
```

> **macOS note:** do NOT use Apple's system `/usr/bin/python3` — it is built
> against Tcl/Tk 8.5.9 (from 2011), whose drawing engine is broken on modern
> macOS: only buttons render, everything else stays blank. A standalone
> Python 3.12 with a current Tk lives in `~/.local/python3.12` (from the
> [python-build-standalone](https://github.com/astral-sh/python-build-standalone)
> project); alternatively install Python from
> [python.org](https://www.python.org/downloads/macos/).

## Building an executable

The project includes a PyInstaller spec used to produce the Windows build in
`dist/`:

```bash
pyinstaller mainWindow.spec
```

## Physics

For initial velocity `v`, launch angle `T`, and gravity `g`:

- Range: `x = v² · sin(2T) / g`
- Max height: `h = v² · sin²(T) / (2g)`
- Flight time: `t = 2v · sin(T) / g`
