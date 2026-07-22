from tkinter import Label, Entry,StringVar
from mainWindow import main_window

#---- Inputs ------#
#------------------#
input_label = Label(main_window, text="Inputs", bg="#606060")
input_label.config(font=("Courier", 24))


#---- Velocity ----#
#------------------#
velocity_label = Label(main_window, text="Initial Velocity", bg="#606060")
velocity = StringVar()
velocity_entry = Entry(main_window, textvariable=velocity)


#_____  Angle  ______#
#____________________#
angle_label = Label(main_window,
                    text="Angle From the Horizontal",
                    bg="#606060")
angle = StringVar()
angle_entry = Entry(main_window, textvariable=angle)


#-----  gravity  ------#
#----------------------#
gravity_label = Label(main_window, text="Gravity", bg="#606060")
gravity = StringVar()
gravity_entry = Entry(main_window, textvariable=gravity)