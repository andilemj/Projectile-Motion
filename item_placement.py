import tkinter as tk
import tkinter.messagebox
from mainWindow import main_window
from inputs import input_label, velocity_label, velocity, velocity_entry, angle_label, angle, angle_entry, gravity_label, gravity,gravity_entry
from output import output_label, hd, r_hd, max_h,r_max_h, tt,r_tt

#Presets
velocity.set('100')
angle.set('45')
gravity.set('10')

#Placing
input_label.place(x=50, y=10)

velocity_label.place(x=20, y=75)

velocity_entry.place(x=10, y=95)

angle_label.place(x=20, y=130)

angle_entry.place(x=10, y=150)

gravity_label.place(x=20, y=185)

gravity_entry.place(x=10, y=205)

_button.place(x=55, y=255)

output_label.place(x=1100, y=10)

hd.place(x=1040, y=75)

r_hd.place(x=1205, y=75)

max_h.place(x=1050, y=110)

r_max_h.place(x=1205, y=110)

#
tt.place(x=1050, y=145)

r_tt.place(x=1205, y=145)






help1 = tk.Button(main_window, text="Help", bg='#606060', command=Help)
help1.place(x=1250, y=720)