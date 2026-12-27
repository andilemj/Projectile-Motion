#!/bin/zsh
# Double-click launcher for macOS.
# Uses the bundled-Tk Python in ~/.local/python3.12 when it exists (the original
# development machine), otherwise the first python3 on PATH. Apple's system
# Python is skipped: it uses a 2011 Tk whose rendering is broken on modern macOS.
for PYTHON in "$HOME/.local/python3.12/bin/python3.12" "$(command -v python3)"; do
    if [ -x "$PYTHON" ] && [ "$PYTHON" != "/usr/bin/python3" ]; then
        exec "$PYTHON" "${0:A:h}/mainWindow.py"
    fi
done
echo "No suitable Python found (Apple's /usr/bin/python3 does not count) — see README.md" >&2
exit 1
