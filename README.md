# Projectile Motion

A Tkinter app that visualizes projectile motion. Enter an initial velocity,
launch angle, and gravity — or drag the sliders, or pick a gravity preset
(Mercury through Pluto) — and it computes the range, maximum height, flight
time, and velocity components, then animates the projectile along its arc in
scaled real time with a live position readout. Overlay several launches to
compare trajectories side by side.

## Requirements

- **Python 3.8 or newer** with **Tkinter built against Tk 8.6+**
- **No third-party packages** — the app uses only the Python standard library

## Running

```bash
python3 mainWindow.py
```

Platform notes:

| OS | What you need |
|---|---|
| **Windows** | Nothing extra — any [python.org](https://www.python.org/downloads/) installer includes a modern Tk. Run `python mainWindow.py`. |
| **Linux** | Tkinter may be a separate package: `sudo apt install python3-tk` (Debian/Ubuntu) or `sudo dnf install python3-tkinter` (Fedora). |
| **macOS** | Install Python from [python.org](https://www.python.org/downloads/macos/), which bundles a current Tk. Do **not** use Apple's system `/usr/bin/python3` — it links against Tcl/Tk 8.5.9 (from 2011), whose drawing engine is broken on modern macOS: only buttons render and the rest of the window stays blank. |

`Projectile Motion.command` is a personal launcher for the original
development machine (it points at a local Python in `~/.local`); other users
should just run `mainWindow.py` with their own Python as above.

## Building an executable

The included PyInstaller spec produces a standalone Windows build:

```bash
pyinstaller mainWindow.spec
```

## Physics

For initial velocity `v`, launch angle `T`, and gravity `g` (no air
resistance):

- Range: `x = v² · sin(2T) / g`
- Max height: `h = v² · sin²(T) / (2g)`
- Flight time: `t = 2v · sin(T) / g`
- Position at time `t`: `x(t) = v·cos(T)·t`, `y(t) = v·sin(T)·t − ½gt²`
