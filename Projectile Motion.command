#!/bin/zsh
# Launches the app with the bundled-Tk Python in ~/.local/python3.12
# (Apple's system Python uses a 2011 Tk whose rendering is broken on modern macOS).
PYTHON="$HOME/.local/python3.12/bin/python3.12"
if [ ! -x "$PYTHON" ]; then
    echo "Python 3.12 not found at $PYTHON — see README.md" >&2
    exit 1
fi
exec "$PYTHON" "${0:A:h}/mainWindow.py"
