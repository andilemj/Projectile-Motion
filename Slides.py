import tkinter as tk
from tk import Label, Button,Scale
from mainWindow import main_window
from inputs import velocity, angle, gravity
from canvasGraph import TScale,gScale,vScale,Scale
from projectile import projectile


scalev = Scale(main_window,
                       from_=1,
                       to=2000,
                       length=300,
                       bg='#606060',
                       command=vScale,
                       variable=velocity,
                       orient=tk.HORIZONTAL)
scalev.place(x=450, y=510)
scalev_label = Label(main_window, text='Initial Velocity:', bg='#606060')
scalev_label.place(x=360, y=520)

scaleT = Scale(main_window,
                       from_=1,
                       to=89,
                       length=300,
                       bg='#606060',
                       command=TScale,
                       variable=angle,
                       orient=tk.HORIZONTAL)
scaleT.place(x=450, y=550)
scaleT_label = Label(main_window, text='Angle:', bg='#606060')
scaleT_label.place(x=400, y=560)

scaleg = Scale(main_window,
                       from_=1,
                       to=20,
                       bg='#606060',
                       command=gScale,
                       variable=gravity,
                       orient=tk.HORIZONTAL)
scaleg.place(x=550, y=590)
scaleg_label = Label(main_window, text='Gravity:', bg='#606060')
scaleg_label.place(x=500, y=610)

Scale = Button(main_window, text="Range", bg='#606060', command=Scale)
Scale.place(x=567, y=640)

_button = Button(main_window, text="Calculate", command=projectile)