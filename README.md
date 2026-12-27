# Projectile Motion

A Tkinter app that visualizes projectile motion. Enter an initial velocity,
launch angle, and gravity — or drag the sliders, or pick a gravity preset
(Mercury through Pluto) — and it computes the range, maximum height, flight
time, and velocity components, then animates the projectile along its arc in
scaled real time with a live position readout. Set the air drag above zero and
the path is computed with air resistance, with the same launch without air
drawn as a dashed line for comparison. Overlay several launches to compare
trajectories side by side.

![The app comparing a launch with air drag against the same launch without it](docs/screenshot.png)

## Requirements

- **Python 3.8 or newer** with **Tkinter built against Tk 8.6+**
- **No third-party packages** to run the app — it uses only the Python
  standard library. Running the tests needs `pytest`.

## Running

```bash
python3 mainWindow.py
```

Or install it (`python3 -m pip install .`) and run `projectile-motion`, or
`python3 -m projectile_motion`.

Platform notes:

| OS | What you need |
|---|---|
| **Windows** | Nothing extra — any [python.org](https://www.python.org/downloads/) installer includes a modern Tk. Run `python mainWindow.py`. |
| **Linux** | Tkinter may be a separate package: `sudo apt install python3-tk` (Debian/Ubuntu) or `sudo dnf install python3-tkinter` (Fedora). |
| **macOS** | Install Python from [python.org](https://www.python.org/downloads/macos/), which bundles a current Tk. Do **not** use Apple's system `/usr/bin/python3` — it links against Tcl/Tk 8.5.9 (from 2011), whose drawing engine is broken on modern macOS: only buttons render and the rest of the window stays blank. |

`Projectile Motion.command` is a double-click launcher for macOS. It uses the
Python in `~/.local/python3.12` when that exists (the original development
machine) and otherwise the first `python3` on your `PATH`, skipping Apple's
system Python.

## Layout

| Path | What it holds |
|---|---|
| `projectile_motion/physics.py` | The model. Imports without Tkinter, so it can be used and tested on its own. |
| `projectile_motion/app.py` | The window: inputs, plot, animation. |
| `mainWindow.py` | Launcher that opens the window. |
| `tests/` | `pytest` tests of the physics, plus tests that drive the real window. |

## Tests

```bash
python3 -m pip install pytest
python3 -m pytest
```

The physics tests check the model against three references: hand-computed
closed-form values, the closed form itself (the numerical integrator run with
zero drag must reproduce it), and the analytic solution for a vertical launch
with quadratic drag. The window tests open the real app and skip themselves
when there is no Tkinter or no display. GitHub Actions runs the tests on every
push to `main` and every pull request.

## Building an executable

The included PyInstaller spec produces a standalone, windowed Windows build
named `Projectile Motion`:

```bash
pyinstaller mainWindow.spec
```

## Physics

For initial velocity `v`, launch angle `T`, and gravity `g`, with no air
resistance:

- Range: `x = v² · sin(2T) / g`
- Max height: `h = v² · sin²(T) / (2g)`
- Flight time: `t = 2v · sin(T) / g`
- Position at time `t`: `x(t) = v·cos(T)·t`, `y(t) = v·sin(T)·t − ½gt²`

### Air drag

With the drag constant `k` above zero, the projectile is slowed by a force
proportional to the square of its speed:

```
dv/dt = −g·ĵ − k·|v|·v        k = ρ·Cd·A / (2m)   (units: 1/m)
```

where `ρ` is the air density, `Cd` the drag coefficient, `A` the frontal area
and `m` the mass. This has no closed-form solution, so the path is integrated
numerically with the fourth-order Runge–Kutta method. The step is at most
1/1000 of the vacuum flight time and at most 2% of the drag time-scale
`1 / (k|v| + √(g·k))`. Against the analytic vertical-launch solution the
results agree to better than one part in a million.

Rough values of `k` for a sphere in sea-level air (`ρ` = 1.225 kg/m³), from
`projectile_motion.physics.drag_constant`. The drag coefficients are assumed
typical values, so treat these as orders of magnitude:

| Object | Mass | Diameter | Assumed Cd | k (1/m) |
|---|---|---|---|---|
| Shot put | 7.26 kg | 0.12 m | 0.47 | 0.0004 |
| Cricket ball | 0.16 kg | 0.072 m | 0.45 | 0.007 |
| Football | 0.43 kg | 0.22 m | 0.25 | 0.014 |
| Table tennis ball | 2.7 g | 0.040 m | 0.50 | 0.14 |

What the model leaves out: wind, spin and lift, a drag coefficient that changes
with speed, air that thins with height, and any launch height other than
ground level. The gravity presets change `g` only — `k` is whatever you enter,
so a preset does not give you that planet's atmosphere.
