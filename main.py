from sys import exit
from mainWindow import main_window, inputs, item_placement, canvasGraph, output, projectile, Slides

def main_window_open():
    # Setup all GUI elements before starting the main event loop
    inputs()  # Call the function that creates input fields
    item_placement()  # Organize the items inside the window
    canvasGraph()  # Setup the canvas for drawing the graph
    output()  # Setup the output labels
    projectile()  # Prepare for projectile calculations
    Slides()  # Setup sliders for interactive input

    main_window.mainloop()  # Start the Tkinter main loop

def exit_():
    exit()  # Exit the program

if __name__ == "__main__":
    main_window_open()  # Run the application
