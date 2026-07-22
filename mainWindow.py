import tkinter as tk
import math
from tkinter import Label, StringVar, Entry, Button, Scale, Canvas, messagebox, Frame


class ProjectileApp:
    def __init__(self, root):
        # Initialize main window
        self.root = root
        self.root.geometry("1000x600")
        self.root.title("Projectile Motion")
        self.root.configure(background="White")
        self.maximize_window()
        
        # Configure the root window grid to center content
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.parent_frame = tk.Frame(self.root, bg="White")
        self.parent_frame.grid(row=0, column=0, sticky="nsew")  # Center the frame in root window

        # Configure grid for parent frame to center content
        self.parent_frame.grid_rowconfigure(0, weight=1)
        self.parent_frame.grid_columnconfigure(0, weight=1)
        self.parent_frame.grid_rowconfigure(1, weight=1)
        self.parent_frame.grid_columnconfigure(1, weight=1)

        # Bind the resize event to handle dynamic resizing of elements
        self.root.bind('<Configure>', self.on_resize)

        # Initialize variables for inputs and results
        self.velocity = StringVar()
        self.angle = StringVar()
        self.gravity = StringVar()
        self.text3 = StringVar()  # For horizontal distance
        self.text4 = StringVar()  # For max height
        self.text5 = StringVar()  # For time taken

        # Handle to the pending animation callback so it can be cancelled
        self.animation_after_id = None

        # Setup all UI components
        self.setup_ui()

    def maximize_window(self):
        """Maximize the window in a cross-platform way ('zoomed' is Windows-only)."""
        try:
            self.root.state('zoomed')
        except tk.TclError:
            self.root.geometry(f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}")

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
        self.input_frame = Frame(self.parent_frame, bg="White")
        self.input_frame.grid(row=0, column=0, pady=10, padx=50, sticky="nsew")

        self.canvas_frame = tk.Frame(self.parent_frame, bg="White")
        self.canvas_frame.grid(row=0, column=1, columnspan=1, pady=20, sticky="nsew")

        self.output_frame = tk.Frame(self.parent_frame, bg="White")
        self.output_frame.grid(row=0, column=2, padx=80, pady=10, sticky="nsew")

        

        self.slider_frame = tk.Frame(self.parent_frame, bg="White")
        self.slider_frame.grid(row=2, column=1, columnspan=1, pady=10, sticky="nsew")

        

        # Allow frames to expand evenly
        self.parent_frame.grid_rowconfigure(0, weight=1)
        self.parent_frame.grid_rowconfigure(1, weight=1)
        self.parent_frame.grid_rowconfigure(2, weight=1)
        self.parent_frame.grid_columnconfigure(0, weight=1)
        self.parent_frame.grid_columnconfigure(1, weight=1)

    def setup_inputs(self):
        """Define input fields within the input frame."""
        input_label = Label(self.input_frame, text="Inputs", bg="White")
        input_label.config(font=("Courier", 18))
        input_label.grid(row=0, column=0, columnspan=2, pady=10)

        # Velocity Input
        velocity_label = Label(self.input_frame, text="Initial Velocity", bg="White")
        velocity_label.grid(row=1, column=0, sticky="w", padx=10)
        velocity_entry = Entry(self.input_frame, textvariable=self.velocity)
        velocity_entry.grid(row=1, column=1, pady=5)

        # Angle Input
        angle_label = Label(self.input_frame, text="Angle From the Horizontal", bg="White")
        angle_label.grid(row=2, column=0, sticky="w", padx=10)
        angle_entry = Entry(self.input_frame, textvariable=self.angle)
        angle_entry.grid(row=2, column=1, pady=5)

        # Gravity Input
        gravity_label = Label(self.input_frame, text="Gravity", bg="White")
        gravity_label.grid(row=3, column=0, sticky="w", padx=10)
        gravity_entry = Entry(self.input_frame, textvariable=self.gravity)
        gravity_entry.grid(row=3, column=1, pady=5)

        # Set default values for input fields
        self.velocity.set('100')
        self.angle.set('45')
        self.gravity.set('9.8')

    def setup_output_labels(self):
        """Define output labels within the output frame."""
        output_label = Label(self.output_frame, text="Results", bg="White")
        output_label.config(font=("Courier", 18))
        output_label.grid(row=0, column=0, columnspan=2, pady=10)

        # Horizontal Distance
        hd = Label(self.output_frame, text="Horizontal Distance (m):", bg="White")
        hd.grid(row=1, column=0, sticky="w", padx=10)
        r_hd = Label(self.output_frame, textvariable=self.text3, bg="White")
        r_hd.grid(row=1, column=1, sticky="w", padx=10)

        # Maximum Height
        max_h = Label(self.output_frame, text="Maximum Height (m):", bg="White")
        max_h.grid(row=2, column=0, sticky="w", padx=10)
        r_max_h = Label(self.output_frame, textvariable=self.text4, bg="White")
        r_max_h.grid(row=2, column=1, sticky="w", padx=10)

        # Time Taken
        tt = Label(self.output_frame, text="Time Taken (s):", bg="White")
        tt.grid(row=3, column=0, sticky="w", padx=10)
        r_tt = Label(self.output_frame, textvariable=self.text5, bg="White")
        r_tt.grid(row=3, column=1, sticky="w", padx=10)

    def setup_canvas(self):
        """Sets up a larger canvas for graphing projectile motion within the canvas frame."""
        self.canvas = Canvas(self.canvas_frame, bg="White")
        self.canvas.grid(row=1, column=1, sticky="nsew")

    def setup_sliders(self):
        """Define sliders for velocity, angle, and gravity within the slider frame."""
        # Velocity Slider
        self.scalev = Scale(self.slider_frame, from_=1, to=2000, length=300, bg='#C0C0C0', orient=tk.HORIZONTAL)
        self.scalev.set(float(self.velocity.get()))
        self.scalev.config(command=self.vScale)
        self.scalev.grid(row=0, column=0, pady=10)
        scalev_label = Label(self.slider_frame, text="Initial Velocity:", bg="#C0C0C0")
        scalev_label.grid(row=0, column=1)

        # Angle Slider
        self.scaleT = Scale(self.slider_frame, from_=1, to=89, length=300, bg='#C0C0C0', orient=tk.HORIZONTAL)
        self.scaleT.set(float(self.angle.get()))
        self.scaleT.config(command=self.TScale)
        self.scaleT.grid(row=1, column=0, pady=10)
        scaleT_label = Label(self.slider_frame, text="Angle:", bg='#C0C0C0')
        scaleT_label.grid(row=1, column=1)

        # Gravity Slider
        self.scaleg = Scale(self.slider_frame, from_=1, to=20, resolution=0.1, length=300, bg='#C0C0C0', orient=tk.HORIZONTAL)
        self.scaleg.set(float(self.gravity.get()))
        self.scaleg.config(command=self.gScale)
        self.scaleg.grid(row=2, column=0, pady=10)
        scaleg_label = Label(self.slider_frame, text="Gravity:", bg='#C0C0C0')
        scaleg_label.grid(row=2, column=1)

    def setup_buttons(self):
        """Sets up buttons for actions (Calculate, Help, etc.)."""
        calculate_button = Button(self.input_frame, text="Calculate", command=self.projectile)
        calculate_button.grid(row=4, column=0, columnspan=2, pady=10)

        help_button = Button(self.parent_frame, text="Help", bg='White', command=self.show_help)
        help_button.grid(row=10, column=0, columnspan=2, pady=10)

    def show_help(self):
        """Shows a help message."""
        message = ("This application helps you visualize projectile motion. "
                   "Enter initial velocity, angle, and gravity, or use sliders. "
                   "Results are displayed on the right.")
        messagebox.showinfo("Help", message)

    def on_resize(self, event):
        """Handle window resize event."""
        if event.widget is not self.root:
            return
        width = event.width
        height = event.height
        self.canvas.config(width=width - 400, height=height - 220)

    def projectile(self):
        """Calculate the projectile motion and update the results."""
        try:
            v = float(self.velocity.get())
            T = float(self.angle.get())
            g = float(self.gravity.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter numeric values.")
            return

        if v <= 0:
            messagebox.showerror("Error", "Initial velocity must be greater than 0.")
            return
        if not 0 < T < 90:
            messagebox.showerror("Error", "Angle must be between 0 and 90 degrees.")
            return
        if g <= 0:
            messagebox.showerror("Error", "Gravity must be greater than 0.")
            return

        X = ((v**2) * math.sin(math.radians(2 * T))) / g
        h = ((v**2) * (math.sin(math.radians(T)))**2) / (2 * g)
        t = (2 * v * math.sin(math.radians(T))) / g

        self.text3.set(f"{X:.3f}")
        self.text4.set(f"{h:.3f}")
        self.text5.set(f"{t:.3f}")

        self.animate_projectile(T, v, g)

    def animate_projectile(self, T, v, g):
        """Animate the projectile motion on the canvas."""
        if self.animation_after_id is not None:
            self.root.after_cancel(self.animation_after_id)  # Stop any running animation
            self.animation_after_id = None
        self.canvas.delete(tk.ALL)  # Clear previous drawings

        x_range = ((v**2) * math.sin(math.radians(2 * T))) / g
        max_height = ((v**2) * (math.sin(math.radians(T)))**2) / (2 * g)
        a = x_range / 800  # Scaling factor: metres per canvas pixel (x)
        b = 440 / max_height  # Scaling factor: canvas pixels per metre (y)

        def move_arrow(x, prex, prey):
            # Calculate the next position
            y = -b * ((x * a * math.tan(math.radians(T))) -
                      ((g * (x * a)**2) / (2 * (v**2) *
                                           ((math.cos(math.radians(T)))**2))))

            # Draw the arrow body and head
            self.canvas.create_line(prex, prey + 500, x, y + 500, width=3)
            self.canvas.create_polygon(x, y + 500, x - 5, y + 495, x - 5, y + 505, fill="red")
            if x < 800:
                self.animation_after_id = self.root.after(10, move_arrow, x + 5, x, y)
            else:
                self.animation_after_id = None

        move_arrow(0, 0, 0)

    def TScale(self, T):
        """Handle changes to the angle slider."""
        self.angle.set(self.scaleT.get())
        self.projectile()

    def vScale(self, v):
        """Handle changes to the velocity slider."""
        self.velocity.set(self.scalev.get())
        self.projectile()

    def gScale(self, g):
        """Handle changes to the gravity slider."""
        self.gravity.set(self.scaleg.get())
        self.projectile()


def main():
    root = tk.Tk()
    app = ProjectileApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
