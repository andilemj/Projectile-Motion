# Projectile Motion

A Tkinter app that visualizes projectile motion. Enter an initial velocity,
launch angle, and gravity (or drag the sliders), and it calculates the
horizontal range, maximum height, and flight time, then animates the
trajectory on a canvas.

## Running

Requires Python 3.8+ with Tkinter (included in the standard python.org
installers). No third-party dependencies.

```bash
python3 mainWindow.py
```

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
