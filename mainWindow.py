import tkinter as tk
import math
from tkinter import Label, StringVar, Entry, Button, Scale, Canvas, messagebox, Frame

# Explicit colors on every widget: aqua Tk in macOS dark mode swaps the
# default text color to white, which vanishes on this app's white background.
BG = "white"
FG = "black"
SLIDER_BG = "#C0C0C0"


class ProjectileApp:
    def __init__(self, root):
        # Initialize main window
        self.root = root
        self.root.title("Projectile Motion")
        self.root.configure(background=BG)

        # Configure the root window grid to center content
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.parent_frame = tk.Frame(self.root, bg=BG)
        self.parent_frame.grid(row=0, column=0, sticky="nsew")

        # Layout: inputs | canvas | results on row 0, sliders on row 1,
        # help on row 2. Only the canvas cell absorbs extra space, so the
        # side panels and sliders always stay on screen.
        self.parent_frame.grid_rowconfigure(0, weight=1)
        self.parent_frame.grid_columnconfigure(1, weight=1)

        # Initialize variables for inputs and results
        self.velocity = StringVar()
        self.angle = StringVar()
        self.gravity = StringVar()
        self.text3 = StringVar()  # For horizontal distance
        self.text4 = StringVar()  # For max height
        self.text5 = StringVar()  # For time taken

        # Handle to the pending animation callback so it can be cancelled
        self.animation_after_id = None
        # Guard so programmatic slider moves don't re-trigger calculation
        self.syncing_sliders = False

        # Setup all UI components
        self.setup_ui()

        # Size the window: never smaller than the layout needs, then maximize
        self.root.update_idletasks()
        req_w = self.parent_frame.winfo_reqwidth()
        req_h = self.parent_frame.winfo_reqheight()
        self.root.minsize(req_w, req_h)
        self.root.geometry(f"{req_w}x{req_h}")
        self.maximize_window()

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

    def setup_ui(self):
        """Sets up all UI components (inputs, canvas, sliders, etc.)."""
        self.setup_frames()
        self.setup_inputs()
        self.setup_output_labels()
        self.setup_canvas()
        self.setup_sliders()
        self.setup_buttons()

    def setup_frames(self):
        """Create frames for each section to group widgets logically."""
        self.input_frame = Frame(self.parent_frame, bg=BG)
        self.input_frame.grid(row=0, column=0, padx=20, pady=10, sticky="n")

        self.canvas_frame = tk.Frame(self.parent_frame, bg=BG)
        self.canvas_frame.grid(row=0, column=1, pady=10, sticky="nsew")
        self.canvas_frame.grid_rowconfigure(0, weight=1)
        self.canvas_frame.grid_columnconfigure(0, weight=1)

        self.output_frame = tk.Frame(self.parent_frame, bg=BG)
        self.output_frame.grid(row=0, column=2, padx=20, pady=10, sticky="n")

        self.slider_frame = tk.Frame(self.parent_frame, bg=BG)
        self.slider_frame.grid(row=1, column=1, pady=10)

    def setup_inputs(self):
        """Define input fields within the input frame."""
        input_label = Label(self.input_frame, text="Inputs", bg=BG, fg=FG)
        input_label.config(font=("Courier", 18))
        input_label.grid(row=0, column=0, columnspan=2, pady=10)

        # Velocity Input
        velocity_label = Label(self.input_frame, text="Initial Velocity", bg=BG, fg=FG)
        velocity_label.grid(row=1, column=0, sticky="w", padx=10)
        velocity_entry = Entry(self.input_frame, textvariable=self.velocity,
                               bg=BG, fg=FG, insertbackground=FG, highlightbackground=BG)
        velocity_entry.grid(row=1, column=1, pady=5)

        # Angle Input
        angle_label = Label(self.input_frame, text="Angle From the Horizontal", bg=BG, fg=FG)
        angle_label.grid(row=2, column=0, sticky="w", padx=10)
        angle_entry = Entry(self.input_frame, textvariable=self.angle,
                            bg=BG, fg=FG, insertbackground=FG, highlightbackground=BG)
        angle_entry.grid(row=2, column=1, pady=5)

        # Gravity Input
        gravity_label = Label(self.input_frame, text="Gravity", bg=BG, fg=FG)
        gravity_label.grid(row=3, column=0, sticky="w", padx=10)
        gravity_entry = Entry(self.input_frame, textvariable=self.gravity,
                              bg=BG, fg=FG, insertbackground=FG, highlightbackground=BG)
        gravity_entry.grid(row=3, column=1, pady=5)

        # Set default values for input fields
        self.velocity.set('100')
        self.angle.set('45')
        self.gravity.set('9.8')

    def setup_output_labels(self):
        """Define output labels within the output frame."""
        output_label = Label(self.output_frame, text="Results", bg=BG, fg=FG)
        output_label.config(font=("Courier", 18))
        output_label.grid(row=0, column=0, columnspan=2, pady=10)

        # Horizontal Distance
        hd = Label(self.output_frame, text="Horizontal Distance (m):", bg=BG, fg=FG)
        hd.grid(row=1, column=0, sticky="w", padx=10)
        r_hd = Label(self.output_frame, textvariable=self.text3, bg=BG, fg=FG)
        r_hd.grid(row=1, column=1, sticky="w", padx=10)

        # Maximum Height
        max_h = Label(self.output_frame, text="Maximum Height (m):", bg=BG, fg=FG)
        max_h.grid(row=2, column=0, sticky="w", padx=10)
        r_max_h = Label(self.output_frame, textvariable=self.text4, bg=BG, fg=FG)
        r_max_h.grid(row=2, column=1, sticky="w", padx=10)

        # Time Taken
        tt = Label(self.output_frame, text="Time Taken (s):", bg=BG, fg=FG)
        tt.grid(row=3, column=0, sticky="w", padx=10)
        r_tt = Label(self.output_frame, textvariable=self.text5, bg=BG, fg=FG)
        r_tt.grid(row=3, column=1, sticky="w", padx=10)

    def setup_canvas(self):
        """Sets up the canvas for graphing projectile motion; it fills its grid cell."""
        self.canvas = Canvas(self.canvas_frame, bg=BG,
                             highlightthickness=1, highlightbackground="#B0B0B0")
        self.canvas.grid(row=0, column=0, sticky="nsew")

    def setup_sliders(self):
        """Define sliders for velocity, angle, and gravity within the slider frame."""
        # Velocity Slider
        self.scalev = Scale(self.slider_frame, from_=1, to=2000, length=300,
                            bg=SLIDER_BG, fg=FG, orient=tk.HORIZONTAL)
        self.scalev.set(float(self.velocity.get()))
        self.scalev.config(command=self.vScale)
        self.scalev.grid(row=0, column=0, pady=10)
        scalev_label = Label(self.slider_frame, text="Initial Velocity:", bg=SLIDER_BG, fg=FG)
        scalev_label.grid(row=0, column=1)

        # Angle Slider
        self.scaleT = Scale(self.slider_frame, from_=1, to=89, length=300,
                            bg=SLIDER_BG, fg=FG, orient=tk.HORIZONTAL)
        self.scaleT.set(float(self.angle.get()))
        self.scaleT.config(command=self.TScale)
        self.scaleT.grid(row=1, column=0, pady=10)
        scaleT_label = Label(self.slider_frame, text="Angle:", bg=SLIDER_BG, fg=FG)
        scaleT_label.grid(row=1, column=1)

        # Gravity Slider
        self.scaleg = Scale(self.slider_frame, from_=1, to=20, resolution=0.1, length=300,
                            bg=SLIDER_BG, fg=FG, orient=tk.HORIZONTAL)
        self.scaleg.set(float(self.gravity.get()))
        self.scaleg.config(command=self.gScale)
        self.scaleg.grid(row=2, column=0, pady=10)
        scaleg_label = Label(self.slider_frame, text="Gravity:", bg=SLIDER_BG, fg=FG)
        scaleg_label.grid(row=2, column=1)

    def setup_buttons(self):
        """Sets up buttons for actions (Calculate, Help, etc.)."""
        calculate_button = Button(self.input_frame, text="Calculate",
                                  command=self.projectile, highlightbackground=BG)
        calculate_button.grid(row=4, column=0, columnspan=2, pady=10)

        help_button = Button(self.parent_frame, text="Help",
                             command=self.show_help, highlightbackground=BG)
        help_button.grid(row=2, column=1, pady=10)

    def show_help(self):
        """Shows a help message."""
        message = ("This application helps you visualize projectile motion. "
                   "Enter initial velocity, angle, and gravity, or use sliders. "
                   "Results are displayed on the right.")
        messagebox.showinfo("Help", message)

    def projectile(self, show_errors=True):
        """Calculate the projectile motion and update the results.

        show_errors=False suppresses the error dialogs; slider callbacks use it
        so dragging a slider while another entry is mid-edit doesn't pop a
        modal dialog on every tick.
        """
        def invalid(msg):
            if show_errors:
                messagebox.showerror("Error", msg)

        try:
            v = float(self.velocity.get())
            T = float(self.angle.get())
            g = float(self.gravity.get())
        except ValueError:
            invalid("Please enter numeric values.")
            return

        # isfinite also rejects 'inf'/'nan', which parse as floats but would
        # crash the slider sync and the animation scaling
        if not math.isfinite(v) or v <= 0:
            invalid("Initial velocity must be a positive number.")
            return
        if not math.isfinite(T) or not 0 < T < 90:
            invalid("Angle must be between 0 and 90 degrees.")
            return
        if not math.isfinite(g) or g <= 0:
            invalid("Gravity must be a positive number.")
            return

        X = ((v**2) * math.sin(math.radians(2 * T))) / g
        h = ((v**2) * (math.sin(math.radians(T)))**2) / (2 * g)
        t = (2 * v * math.sin(math.radians(T))) / g

        self.text3.set(f"{X:.3f}")
        self.text4.set(f"{h:.3f}")
        self.text5.set(f"{t:.3f}")

        self.sync_sliders(v, T, g)
        self.animate_projectile(T, v, g)

    def sync_sliders(self, v, T, g):
        """Move the sliders to match typed values without re-triggering calculation."""
        self.syncing_sliders = True
        try:
            self.scalev.set(v)
            self.scaleT.set(T)
            self.scaleg.set(g)
            # Scale may deliver its command callback via an idle event; flush
            # those now while the guard is still up.
            self.root.update_idletasks()
        finally:
            self.syncing_sliders = False

    def animate_projectile(self, T, v, g):
        """Animate the projectile motion on the canvas, scaled to its current size."""
        if self.animation_after_id is not None:
            self.root.after_cancel(self.animation_after_id)  # Stop any running animation
            self.animation_after_id = None
        self.canvas.delete(tk.ALL)  # Clear previous drawings

        self.canvas.update_idletasks()
        margin = 40
        plot_w = max(self.canvas.winfo_width() - 2 * margin, 100)
        plot_h = max(self.canvas.winfo_height() - 2 * margin, 100)
        baseline = plot_h + margin  # y coordinate of the ground line

        x_range = ((v**2) * math.sin(math.radians(2 * T))) / g
        max_height = ((v**2) * (math.sin(math.radians(T)))**2) / (2 * g)
        a = x_range / plot_w  # metres per canvas pixel (x)
        b = plot_h / max_height  # canvas pixels per metre (y)

        # Ground line
        self.canvas.create_line(margin, baseline, margin + plot_w, baseline, fill="#808080")

        def move_arrow(x, prex, prey):
            # Calculate the next position
            y = -b * ((x * a * math.tan(math.radians(T))) -
                      ((g * (x * a)**2) / (2 * (v**2) *
                                           ((math.cos(math.radians(T)))**2))))

            # Draw the arrow body and head
            self.canvas.create_line(margin + prex, baseline + prey,
                                    margin + x, baseline + y, width=3, fill=FG)
            self.canvas.create_polygon(margin + x, baseline + y,
                                       margin + x - 5, baseline + y - 5,
                                       margin + x - 5, baseline + y + 5, fill="red")
            if x < plot_w:
                self.animation_after_id = self.root.after(
                    10, move_arrow, min(x + 5, plot_w), x, y)
            else:
                self.animation_after_id = None

        move_arrow(0, 0, 0)

    def _slider_moved(self, var, value):
        """True when the slider no longer matches its entry — i.e. a user drag.

        Tk latches a Scale's command at .set() time and delivers it when the
        scale is next displayed (even at first map), so a callback alone does
        not mean the user did anything. A delivery carrying the value the entry
        already holds is one of those echoes and must not recalculate.
        """
        try:
            return float(var.get()) != float(value)
        except ValueError:
            return True

    def TScale(self, value):
        """Handle changes to the angle slider."""
        if self.syncing_sliders or not self._slider_moved(self.angle, value):
            return
        self.angle.set(value)
        self.projectile(show_errors=False)

    def vScale(self, value):
        """Handle changes to the velocity slider."""
        if self.syncing_sliders or not self._slider_moved(self.velocity, value):
            return
        self.velocity.set(value)
        self.projectile(show_errors=False)

    def gScale(self, value):
        """Handle changes to the gravity slider."""
        if self.syncing_sliders or not self._slider_moved(self.gravity, value):
            return
        self.gravity.set(value)
        self.projectile(show_errors=False)


def main():
    root = tk.Tk()
    app = ProjectileApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
