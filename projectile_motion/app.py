import math
import tkinter as tk
from time import monotonic
from tkinter import StringVar, messagebox, ttk
from tkinter import font as tkfont

from .physics import Trajectory

# ---------------------------------------------------------------------------
# Palette — explicit colors on every widget: aqua Tk in macOS dark mode swaps
# default text to white, which would vanish on this app's light background.
APP_BG = "#F5F7FA"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#DDE3EC"
TEXT = "#1E293B"
MUTED = "#64748B"
ACCENT = "#2563EB"
ACCENT_ACTIVE = "#1D4ED8"
SKY = "#FBFDFF"
GRID = "#E2E8F0"
AXIS = "#94A3B8"
GROUND = "#64748B"

TRAJECTORY_COLORS = ["#2563EB", "#DC2626", "#059669", "#D97706", "#7C3AED", "#DB2777"]
MAX_KEPT_PATHS = 5

GRAVITY_PRESETS = [
    ("Mercury", 3.70), ("Venus", 8.87), ("Earth", 9.81), ("Moon", 1.62),
    ("Mars", 3.71), ("Jupiter", 24.79), ("Saturn", 10.44), ("Uranus", 8.69),
    ("Neptune", 11.15), ("Pluto", 0.62),
]

# Slider spans (low, high). Typed values may go beyond a span, up to the
# *_LIMIT caps; the slider then stretches so its thumb still shows the value.
V_SPAN, ANGLE_SPAN, G_SPAN, K_SPAN = (1, 1000), (1, 89), (0.5, 30), (0, 0.05)
V_LIMIT, G_LIMIT, K_LIMIT = 5000, 500, 1

# Plot margins (px): room for tick labels and axis titles. The left margin is
# computed per-redraw from the widest y tick label; these are the fixed ones.
M_RIGHT, M_TOP, M_BOTTOM = 28, 28, 54
CHAR_W = 7  # rough per-character width of the axis font, for label sizing

ANIM_FRAME_MS = 16
TRAIL_FADE_SEGMENTS = 24


def nice_step(span, target=6):
    """A 'nice' tick step (1/2/5 x 10^k) giving roughly `target` ticks."""
    if span <= 0:
        return 1.0
    raw = span / target
    mag = 10.0 ** math.floor(math.log10(raw))
    for mult in (1, 2, 5, 10):
        if raw <= mult * mag:
            return mult * mag
    return 10 * mag


def blend(color, other, t):
    """Blend two #RRGGBB colors; t=0 gives `color`, t=1 gives `other`."""
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    o = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a + (b - a) * t) for a, b in zip(c, o))


class Shot(Trajectory):
    """One launch as drawn: its physics (see physics.py) plus a display color."""

    def __init__(self, v, angle_deg, g, drag, color):
        super().__init__(v, angle_deg, g, drag)
        self.color = color

    def label(self):
        text = f"v={self.v:g}  θ={self.angle:g}°  g={self.g:g}"
        return text + (f"  k={self.drag:g}" if self.drag else "")


class ProjectileApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Projectile Motion")
        self.root.configure(background=APP_BG)

        self._setup_fonts()
        self._setup_style()

        # Input variables
        self.velocity = StringVar()
        self.angle = StringVar()
        self.gravity = StringVar()
        self.drag = StringVar()
        self.keep_paths = tk.BooleanVar(value=False)

        # Result / live-readout variables
        self.res_range = StringVar(value="—")
        self.res_height = StringVar(value="—")
        self.res_time = StringVar(value="—")
        self.res_vx = StringVar(value="—")
        self.res_vy = StringVar(value="—")
        self.res_vacuum = StringVar(value="—")
        self.live_t = StringVar(value="—")
        self.live_x = StringVar(value="—")
        self.live_y = StringVar(value="—")
        self.flight_title = StringVar(value="FLIGHT")

        # Plot / animation state
        self.trajectories = []      # kept (overlaid) trajectories
        self.active = None          # most recent Shot
        self.reference = None       # the active launch without air, when it has drag
        self.anim = None            # {'start': monotonic, 'duration': s} while flying
        self.animation_after_id = None
        self.resize_after_id = None
        self.syncing_sliders = False
        self._color_index = 0
        self._trail_ids = []
        self._trail_last = None
        self._ball_id = None
        self._ready = False         # suppress traces while building

        self._build_ui()

        # Defaults (set after the UI exists so traces can sync the preset box)
        self._ready = True
        self.velocity.set('100')
        self.angle.set('45')
        self.gravity.set('9.81')
        self.drag.set('0')
        self._sync_sliders(100.0, 45.0, 9.81, 0.0)

        # Size the window: never smaller than the layout needs, then maximize
        self.root.update_idletasks()
        req_w = self.root.winfo_reqwidth()
        req_h = self.root.winfo_reqheight()
        self.root.minsize(req_w, req_h)
        self.root.geometry(f"{req_w}x{req_h}")
        self.maximize_window()

    # ------------------------------------------------------------------ setup

    def _setup_fonts(self):
        family = tkfont.nametofont('TkDefaultFont').actual('family')
        available = set(tkfont.families())
        mono = next((f for f in ("SF Mono", "Menlo", "Consolas", "DejaVu Sans Mono")
                     if f in available), "Courier")
        self.font_ui = (family, 12)
        self.font_small = (family, 11)
        self.font_title = (family, 20, "bold")
        self.font_card_title = (family, 11, "bold")
        self.font_mono = (mono, 12)
        self.font_axis = (family, 10)

    def _setup_style(self):
        style = ttk.Style(self.root)
        style.theme_use('clam')
        style.configure('.', background=APP_BG, foreground=TEXT, font=self.font_ui)
        style.configure('Title.TLabel', font=self.font_title, background=APP_BG)
        style.configure('Card.TLabel', background=CARD_BG, foreground=TEXT)
        style.configure('CardTitle.TLabel', background=CARD_BG, foreground=MUTED,
                        font=self.font_card_title)
        style.configure('Muted.TLabel', background=CARD_BG, foreground=MUTED,
                        font=self.font_small)
        style.configure('Value.TLabel', background=CARD_BG, foreground=TEXT,
                        font=self.font_mono)
        style.configure('TButton', padding=(12, 6))
        # lightcolor/darkcolor are clam's 3D bevel colors — set to the fill so
        # the accent button renders flat; focuscolor must contrast the fill or
        # the keyboard focus ring is invisible
        style.configure('Accent.TButton', background=ACCENT, foreground='#FFFFFF',
                        bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT,
                        focuscolor='#BFDBFE', padding=(14, 7))
        style.map('Accent.TButton',
                  background=[('pressed', ACCENT_ACTIVE), ('active', ACCENT_ACTIVE)],
                  foreground=[('pressed', '#FFFFFF'), ('active', '#FFFFFF')],
                  lightcolor=[('pressed', ACCENT_ACTIVE), ('active', ACCENT_ACTIVE)],
                  darkcolor=[('pressed', ACCENT_ACTIVE), ('active', ACCENT_ACTIVE)])
        style.configure('TEntry', fieldbackground='#FFFFFF', foreground=TEXT,
                        insertcolor=TEXT, padding=4)
        style.configure('Card.TCheckbutton', background=CARD_BG, foreground=TEXT,
                        font=self.font_small)
        style.map('Card.TCheckbutton', background=[('active', CARD_BG)])
        style.configure('Horizontal.TScale', troughcolor=GRID, background=ACCENT)
        style.configure('TCombobox', fieldbackground='#FFFFFF', foreground=TEXT,
                        arrowcolor=TEXT, padding=3)
        # clam maps the readonly (and readonly+focus) combobox field to gray /
        # dark navy, outranking the configure above — override the map itself
        style.map('TCombobox',
                  fieldbackground=[('readonly', '#FFFFFF')],
                  foreground=[('readonly', TEXT)])

    def _build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=APP_BG)
        header.pack(fill='x', padx=18, pady=(14, 6))
        ttk.Label(header, text="Projectile Motion", style='Title.TLabel').pack(side='left')
        ttk.Button(header, text="Help", command=self.show_help).pack(side='right')

        # Body: controls (left) + plot (right)
        body = tk.Frame(self.root, bg=APP_BG)
        body.pack(fill='both', expand=True, padx=18, pady=(4, 16))
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)

        left = tk.Frame(body, bg=APP_BG)
        left.grid(row=0, column=0, sticky='n')

        self._build_inputs_card(left)
        self._build_results_card(left)
        self._build_flight_card(left)

        # Plot card
        plot_border = tk.Frame(body, bg=CARD_BORDER)
        plot_border.grid(row=0, column=1, sticky='nsew', padx=(16, 0))
        self.canvas = tk.Canvas(plot_border, bg=SKY, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True, padx=1, pady=1)
        self.canvas.bind('<Configure>', self._on_canvas_resize)

    def _card(self, parent, title, title_var=None):
        border = tk.Frame(parent, bg=CARD_BORDER)
        border.pack(fill='x', pady=(0, 12))
        inner = tk.Frame(border, bg=CARD_BG, padx=14, pady=12)
        inner.pack(fill='both', expand=True, padx=1, pady=1)
        ttk.Label(inner, text=title, textvariable=title_var,
                  style='CardTitle.TLabel').pack(anchor='w', pady=(0, 8))
        return inner

    def _build_inputs_card(self, parent):
        card = self._card(parent, "LAUNCH PARAMETERS")
        grid = tk.Frame(card, bg=CARD_BG)
        grid.pack(fill='x')
        grid.grid_columnconfigure(0, weight=1)

        def param_row(row, label, var, slider_cmd, frm, to):
            ttk.Label(grid, text=label, style='Card.TLabel').grid(
                row=row, column=0, sticky='w', pady=(6, 0))
            entry = ttk.Entry(grid, textvariable=var, width=8, font=self.font_mono,
                              justify='right')
            entry.grid(row=row, column=1, sticky='e', pady=(6, 0))
            entry.bind('<Return>', lambda e: self.launch())
            scale = ttk.Scale(grid, from_=frm, to=to, orient='horizontal',
                              length=220, command=slider_cmd)
            scale.grid(row=row + 1, column=0, columnspan=2, sticky='ew', pady=(2, 2))
            return scale

        self.scale_v = param_row(0, "Initial velocity (m/s)", self.velocity,
                                 self._on_velocity_slider, *V_SPAN)
        self.scale_T = param_row(2, "Launch angle (°)", self.angle,
                                 self._on_angle_slider, *ANGLE_SPAN)
        self.scale_g = param_row(4, "Gravity (m/s²)", self.gravity,
                                 self._on_gravity_slider, *G_SPAN)
        self.scale_k = param_row(6, "Air drag k (1/m)", self.drag,
                                 self._on_drag_slider, *K_SPAN)

        # Gravity presets
        preset_row = tk.Frame(card, bg=CARD_BG)
        preset_row.pack(fill='x', pady=(8, 0))
        ttk.Label(preset_row, text="Preset", style='Card.TLabel').pack(side='left')
        self.preset_box = ttk.Combobox(
            preset_row, state='readonly', width=16,
            values=["Custom"] + [f"{name} — {g:g}" for name, g in GRAVITY_PRESETS])
        self.preset_box.pack(side='right')
        self.preset_box.bind('<<ComboboxSelected>>', self._on_preset_selected)
        self.gravity.trace_add('write', self._on_gravity_written)

        ttk.Checkbutton(card, text="Keep previous paths", variable=self.keep_paths,
                        style='Card.TCheckbutton').pack(anchor='w', pady=(10, 0))

        buttons = tk.Frame(card, bg=CARD_BG)
        buttons.pack(fill='x', pady=(10, 0))
        ttk.Button(buttons, text="Launch", style='Accent.TButton',
                   command=self.launch).pack(side='left')
        ttk.Button(buttons, text="Clear plot",
                   command=self.clear_plot).pack(side='right')

    def _build_results_card(self, parent):
        card = self._card(parent, "RESULTS")
        for text, var in [("Range", self.res_range),
                          ("Max height", self.res_height),
                          ("Flight time", self.res_time),
                          ("Velocity x", self.res_vx),
                          ("Velocity y", self.res_vy),
                          ("Range, no drag", self.res_vacuum)]:
            row = tk.Frame(card, bg=CARD_BG)
            row.pack(fill='x', pady=1)
            ttk.Label(row, text=text, style='Muted.TLabel').pack(side='left')
            ttk.Label(row, textvariable=var, style='Value.TLabel').pack(side='right')

    def _build_flight_card(self, parent):
        card = self._card(parent, "FLIGHT", self.flight_title)
        for text, var in [("Time", self.live_t),
                          ("Distance", self.live_x),
                          ("Height", self.live_y)]:
            row = tk.Frame(card, bg=CARD_BG)
            row.pack(fill='x', pady=1)
            ttk.Label(row, text=text, style='Muted.TLabel').pack(side='left')
            ttk.Label(row, textvariable=var, style='Value.TLabel').pack(side='right')

    def maximize_window(self):
        """Maximize the window. 'zoomed' only works on Windows — aqua Tk ignores
        it silently rather than raising — so verify it took effect and otherwise
        size the window to the largest usable area."""
        try:
            self.root.state('zoomed')
        except tk.TclError:
            pass
        self.root.update_idletasks()
        if self.root.state() != 'zoomed':
            width, height = self.root.wm_maxsize()
            self.root.geometry(f"{width}x{height}+0+0")

    def show_help(self):
        messagebox.showinfo(
            "Help",
            "Set the initial velocity, launch angle, and gravity — type values, "
            "drag the sliders, or pick a gravity preset — then press Launch "
            "(or Enter).\n\n"
            "Air drag k is 0 for a vacuum. Above 0 the path is computed with "
            "air resistance, and the same launch without air is drawn as a "
            "dashed line for comparison. Typical values: shot put 0.0004, "
            "cricket ball 0.007, football 0.014, table tennis ball 0.14.\n\n"
            "The projectile flies across the plot in scaled real time; the "
            "Flight panel shows its live position, and its title the playback "
            "speed. "
            "Tick \"Keep previous paths\" to overlay launches and compare them.")

    # ------------------------------------------------------------- validation

    def _read_inputs(self, show_errors):
        def invalid(msg):
            if show_errors:
                messagebox.showerror("Error", msg)

        try:
            v = float(self.velocity.get())
            T = float(self.angle.get())
            g = float(self.gravity.get())
            k = float(self.drag.get())
        except ValueError:
            invalid("Please enter numeric values.")
            return None

        # isfinite also rejects 'inf'/'nan', which parse as floats but would
        # break the plot scaling; the caps keep the math well-conditioned
        if not math.isfinite(v) or not 0 < v <= V_LIMIT:
            invalid(f"Initial velocity must be between 0 and {V_LIMIT} m/s.")
            return None
        if not math.isfinite(T) or not 0 < T < 90:
            invalid("Angle must be between 0 and 90 degrees.")
            return None
        if not math.isfinite(g) or not 0 < g <= G_LIMIT:
            invalid(f"Gravity must be between 0 and {G_LIMIT} m/s².")
            return None
        if not math.isfinite(k) or not 0 <= k <= K_LIMIT:
            invalid(f"Air drag k must be between 0 and {K_LIMIT} per metre.")
            return None
        return v, T, g, k

    # ---------------------------------------------------------------- actions

    def launch(self, show_errors=True, from_slider=False):
        """Validate inputs, then fire a new projectile.

        from_slider=True replaces the active trajectory in place instead of
        pushing it onto the kept list — otherwise a single slider drag would
        flood the overlay with one near-identical path per tick and evict the
        comparisons the user deliberately kept.
        """
        parsed = self._read_inputs(show_errors)
        if parsed is None:
            return
        v, T, g, k = parsed

        if self.active is not None:
            if self.keep_paths.get():
                if not from_slider:
                    self.trajectories.append(self.active)
                    self.trajectories = self.trajectories[-MAX_KEPT_PATHS:]
                    self._color_index += 1
            else:
                self.trajectories = []
                self._color_index = 0
        color = TRAJECTORY_COLORS[self._color_index % len(TRAJECTORY_COLORS)]
        self.active = Shot(v, T, g, k, color)
        # With drag, the same launch without air is the comparison path
        self.reference = self.active.vacuum() if k > 0 else None

        self.res_range.set(f"{self.active.range:,.2f} m")
        self.res_height.set(f"{self.active.max_height:,.2f} m")
        self.res_time.set(f"{self.active.flight_time:,.2f} s")
        self.res_vx.set(f"{self.active.vx:,.2f} m/s")
        self.res_vy.set(f"{self.active.vy:,.2f} m/s")
        self.res_vacuum.set(f"{self.reference.range:,.2f} m" if self.reference else "—")

        self._sync_sliders(v, T, g, k)
        self._start_animation()

    def clear_plot(self):
        self._cancel_animation()
        self.trajectories = []
        self.active = None
        self.reference = None
        self._color_index = 0
        for var in (self.res_range, self.res_height, self.res_time,
                    self.res_vx, self.res_vy, self.res_vacuum,
                    self.live_t, self.live_x, self.live_y):
            var.set("—")
        self.flight_title.set("FLIGHT")
        self.redraw()

    # ---------------------------------------------------------------- sliders

    def _sync_sliders(self, v, T, g, k):
        """Move the sliders to match typed values without re-triggering launch.

        A typed value outside a slider's usual span stretches that slider to
        include it, so the thumb never misstates the value; the span snaps
        back once the value is inside it again.
        """
        self.syncing_sliders = True
        try:
            for scale, (low, high), value in ((self.scale_v, V_SPAN, v),
                                              (self.scale_T, ANGLE_SPAN, T),
                                              (self.scale_g, G_SPAN, g),
                                              (self.scale_k, K_SPAN, k)):
                scale.configure(from_=min(low, value), to=max(high, value))
                scale.set(value)
            # Scale may deliver its command callback via an idle event; flush
            # those now while the guard is still up.
            self.root.update_idletasks()
        finally:
            self.syncing_sliders = False

    def _slider_changed(self, var, value, ndigits):
        """Round a slider delivery and apply it if it's a genuine user drag.

        Tk can deliver echo callbacks for programmatic sets (including one
        latched at first map), so a delivery matching the entry is ignored.
        """
        if self.syncing_sliders:
            return
        val = round(float(value), ndigits)
        if ndigits == 0:
            val = int(val)
        try:
            if float(var.get()) == float(val):
                return
        except ValueError:
            pass
        var.set(str(val))
        self.launch(show_errors=False, from_slider=True)

    def _on_velocity_slider(self, value):
        self._slider_changed(self.velocity, value, 0)

    def _on_angle_slider(self, value):
        self._slider_changed(self.angle, value, 0)

    def _on_gravity_slider(self, value):
        self._slider_changed(self.gravity, value, 1)

    def _on_drag_slider(self, value):
        self._slider_changed(self.drag, value, 3)

    # ---------------------------------------------------------------- presets

    def _on_preset_selected(self, event=None):
        choice = self.preset_box.get()
        for name, g in GRAVITY_PRESETS:
            if choice.startswith(name):
                self.gravity.set(f"{g:g}")
                self.launch(show_errors=False)
                return

    def _on_gravity_written(self, *args):
        """Keep the preset box in step with the gravity entry."""
        if not self._ready:
            return
        try:
            g = float(self.gravity.get())
        except ValueError:
            self.preset_box.set("Custom")
            return
        for name, preset_g in GRAVITY_PRESETS:
            if abs(g - preset_g) < 0.005:
                self.preset_box.set(f"{name} — {preset_g:g}")
                return
        self.preset_box.set("Custom")

    # ------------------------------------------------------------------- plot

    def _plot_geometry(self):
        w = max(self.canvas.winfo_width(), 320)
        h = max(self.canvas.winfo_height(), 240)
        return w, h, h - M_TOP - M_BOTTOM

    def _bounds(self):
        """Data range (x_max, y_max) in metres covering every shown trajectory."""
        trajs = self.trajectories + ([self.active] if self.active else [])
        if not trajs:
            return 100.0, 50.0
        if self.reference is not None:
            trajs.append(self.reference)
        return (max(t.range for t in trajs) * 1.05,
                max(t.max_height for t in trajs) * 1.10)

    def _to_px(self, x, y):
        x_max, y_max, plot_w, plot_h, m_left = self._xform
        return (m_left + x / x_max * plot_w,
                M_TOP + plot_h - y / y_max * plot_h)

    def _curve_coords(self, traj, t_end, samples=90):
        pts = []
        for i in range(samples + 1):
            t = t_end * i / samples
            pts.extend(self._to_px(*traj.pos(t)))
        return pts

    def redraw(self):
        """Full static redraw: axes, grid, kept curves, and the active curve
        (up to the current animation time if a flight is in progress)."""
        c = self.canvas
        c.delete('all')
        w, h, plot_h = self._plot_geometry()
        x_max, y_max = self._bounds()

        # Y ticks first: the left margin must fit the widest label so long
        # values never collide with the rotated axis title at the far left
        y_step = nice_step(y_max, target=5)
        y_ticks = []
        y = y_step
        while y <= y_max * 1.0001:
            y_ticks.append(y)
            y += y_step
        widest = max((len(f"{v:g}") for v in y_ticks), default=1)
        m_left = max(56, 34 + CHAR_W * widest)
        plot_w = w - m_left - M_RIGHT
        self._xform = (x_max, y_max, plot_w, plot_h, m_left)

        baseline = M_TOP + plot_h

        # Grid + ticks
        x_step = nice_step(x_max)
        x = x_step
        while x <= x_max * 1.0001:
            px = m_left + x / x_max * plot_w
            c.create_line(px, M_TOP, px, baseline, fill=GRID)
            c.create_text(px, baseline + 8, text=f"{x:g}", anchor='n',
                          fill=MUTED, font=self.font_axis)
            x += x_step
        for y in y_ticks:
            py = M_TOP + plot_h - y / y_max * plot_h
            c.create_line(m_left, py, m_left + plot_w, py, fill=GRID)
            c.create_text(m_left - 8, py, text=f"{y:g}", anchor='e',
                          fill=MUTED, font=self.font_axis)

        # Axes
        c.create_line(m_left, M_TOP, m_left, baseline, fill=AXIS)
        c.create_line(m_left, baseline, m_left + plot_w, baseline,
                      fill=GROUND, width=2)
        c.create_text(m_left, baseline + 8, text="0", anchor='n',
                      fill=MUTED, font=self.font_axis)
        c.create_text(m_left + plot_w / 2, h - 10, text="Distance (m)",
                      anchor='s', fill=MUTED, font=self.font_axis)
        c.create_text(14, M_TOP + plot_h / 2, text="Height (m)", angle=90,
                      anchor='center', fill=MUTED, font=self.font_axis)

        # Kept (overlaid) trajectories
        for traj in self.trajectories:
            c.create_line(*self._curve_coords(traj, traj.flight_time),
                          fill=blend(traj.color, SKY, 0.25), width=2, smooth=True)

        self._trail_ids = []
        self._ball_id = None

        if self.active is None:
            c.create_text(m_left + plot_w / 2, M_TOP + plot_h / 2,
                          text="Set parameters and press Launch",
                          fill=MUTED, font=self.font_ui)
            self._draw_legend(c, plot_w, m_left)
            return

        traj = self.active
        if self.reference is not None:
            self._draw_reference(c, plot_w, m_left)
        if self.anim is not None:
            # Mid-flight: faint dashed guide, trail so far, and the ball
            c.create_line(*self._curve_coords(traj, traj.flight_time),
                          fill=blend(traj.color, SKY, 0.75), width=1,
                          dash=(4, 4), smooth=True)
            sim_t = self._sim_time()
            if sim_t > 0:
                c.create_line(*self._curve_coords(traj, sim_t),
                              fill=traj.color, width=3, smooth=True)
            self._draw_legend(c, plot_w, m_left)
            px, py = self._to_px(*traj.pos(sim_t))
            self._trail_last = (px, py)
            self._ball_id = self._draw_ball(px, py, traj.color)
        else:
            # Finished: full curve plus apex / range markers
            c.create_line(*self._curve_coords(traj, traj.flight_time),
                          fill=traj.color, width=3, smooth=True)
            # With drag the highest point comes after the midpoint of the range
            apex_x, apex_y = self._to_px(traj.apex_x, traj.max_height)
            c.create_oval(apex_x - 3, apex_y - 3, apex_x + 3, apex_y + 3,
                          fill=traj.color, outline='')
            # Clamp the apex label inside the plot and clear of the ground line
            h_text = f"H = {traj.max_height:,.2f} m"
            half = CHAR_W * len(h_text) / 2
            hx = min(max(apex_x, m_left + half), m_left + plot_w - half)
            hy = max(min(apex_y - 10, baseline - 28), M_TOP + 8)
            c.create_text(hx, hy, text=h_text, anchor='s',
                          fill=TEXT, font=self.font_axis)
            end_x, end_y = self._to_px(traj.range, 0)
            c.create_oval(end_x - 4, end_y - 4, end_x + 4, end_y + 4,
                          fill=traj.color, outline='')
            # Range label sits left of the marker, clear of the descending
            # curve; flip it to the right when the landing is near the axis
            r_text = f"R = {traj.range:,.2f} m"
            if end_x - m_left < CHAR_W * len(r_text) + 14:
                rx, r_anchor = end_x + 10, 'sw'
            else:
                rx, r_anchor = end_x - 10, 'se'
            c.create_text(rx, end_y - 14, text=r_text, anchor=r_anchor,
                          fill=TEXT, font=self.font_axis)
            self._draw_legend(c, plot_w, m_left)

    def _draw_reference(self, c, plot_w, m_left):
        """The active launch without air, as a dashed gray guide with a label
        above its highest point."""
        ref = self.reference
        c.create_line(*self._curve_coords(ref, ref.flight_time),
                      fill=AXIS, width=1, dash=(6, 4), smooth=True)
        text = "no drag"
        half = CHAR_W * len(text) / 2
        apex_x, apex_y = self._to_px(ref.apex_x, ref.max_height)
        c.create_text(min(max(apex_x, m_left + half), m_left + plot_w - half),
                      max(apex_y - 6, M_TOP + 8), text=text, anchor='s',
                      fill=MUTED, font=self.font_axis)

    def _draw_legend(self, c, plot_w, m_left):
        """Legend on an opaque card so curves can't strike through the text."""
        legend = self.trajectories + ([self.active] if self.active else [])
        if len(legend) < 2:
            return
        rows = [(t.color, t.label()) for t in legend]
        width = CHAR_W * max(len(s) for _, s in rows) + 34
        height = 18 * len(rows) + 8
        x2 = m_left + plot_w - 6
        x1 = x2 - width
        y1 = M_TOP + 6
        c.create_rectangle(x1, y1, x2, y1 + height,
                           fill=CARD_BG, outline=CARD_BORDER)
        for i, (color, text) in enumerate(rows):
            y = y1 + 13 + i * 18
            c.create_line(x1 + 8, y, x1 + 22, y, fill=color, width=3)
            c.create_text(x1 + 28, y, text=text, anchor='w',
                          fill=TEXT, font=self.font_axis)

    def _draw_ball(self, px, py, color):
        return self.canvas.create_oval(px - 6, py - 6, px + 6, py + 6,
                                       fill=color, outline=blend(color, "#000000", 0.25),
                                       width=1)

    # -------------------------------------------------------------- animation

    def _start_animation(self):
        self._cancel_animation()
        traj = self.active
        duration = min(4.0, max(0.8, traj.flight_time * 0.25))
        self.anim = {'start': monotonic(), 'duration': duration}
        # The animation is squeezed into 0.8-4 s, so the card title says how
        # fast it is playing
        self.flight_title.set(f"FLIGHT  ·  {traj.flight_time / duration:,.1f}× REAL TIME")
        self.redraw()
        self._tick_animation()

    def _sim_time(self):
        p = (monotonic() - self.anim['start']) / self.anim['duration']
        return min(1.0, max(0.0, p)) * self.active.flight_time

    def _tick_animation(self):
        self.animation_after_id = None
        if self.anim is None or self.active is None:
            return
        traj = self.active
        sim_t = self._sim_time()
        x, y = traj.pos(sim_t)
        y = max(y, 0.0)

        self.live_t.set(f"{sim_t:,.2f} s")
        self.live_x.set(f"{x:,.2f} m")
        self.live_y.set(f"{y:,.2f} m")

        px, py = self._to_px(x, y)
        if self._trail_last is not None:
            seg = self.canvas.create_line(*self._trail_last, px, py,
                                          fill=traj.color, width=3,
                                          capstyle='round')
            self._trail_ids.append(seg)
            self._fade_trail(traj.color)
        self._trail_last = (px, py)
        if self._ball_id is not None:
            self.canvas.coords(self._ball_id, px - 6, py - 6, px + 6, py + 6)
            self.canvas.tag_raise(self._ball_id)

        if sim_t >= traj.flight_time:
            self.anim = None
            self.redraw()
        else:
            self.animation_after_id = self.root.after(ANIM_FRAME_MS,
                                                      self._tick_animation)

    def _fade_trail(self, color):
        """Comet effect: recent trail segments at full color, older ones settle
        at a lighter tint (still visible so the path remains drawn)."""
        recent = self._trail_ids[-TRAIL_FADE_SEGMENTS:]
        n = len(recent)
        for i, seg in enumerate(recent):
            t = 0.45 * (1 - (i + 1) / n)
            self.canvas.itemconfig(seg, fill=blend(color, SKY, t))

    def _cancel_animation(self):
        if self.animation_after_id is not None:
            self.root.after_cancel(self.animation_after_id)
            self.animation_after_id = None
        self.anim = None

    # ----------------------------------------------------------------- resize

    def _on_canvas_resize(self, event):
        if self.resize_after_id is not None:
            self.root.after_cancel(self.resize_after_id)
        self.resize_after_id = self.root.after(100, self._resize_redraw)

    def _resize_redraw(self):
        self.resize_after_id = None
        self.redraw()


def main():
    root = tk.Tk()
    app = ProjectileApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
