from mainWindow import main_window
import tkinter as tk
import math
from projectile import projectile





######Canvas for Projection######
#################################

canvas = tk.Canvas(main_window, bg="#2D8C94", width=1500, height=720)
canvas.place(x=0, y=-3)


def p_graph(T, v, g, a=1, b=1):
    canvas.delete(tk.ALL)
    prex = 0
    prey = 0
    for x in range(0, 800):
        y = -b * ((x * a * math.tan(math.radians(T))) -
                  ((g * (x * a)**2) / (2 * (v**2) *
                                       ((math.cos(math.radians(T)))**2))))
        canvas.create_line(prex, prey + 500, x, y + 500, width=3)
        prex = x
        prey = y
        if y > 10:
            break

    xmax = ((v**2) * (math.sin(math.radians(2 * T)))) / g
    ymax = ((v**2) * (math.sin(math.radians(T)))**2) / (2 * g)

    canvas.create_text((xmax * (1 / a)) - 40,
                       475,
                       text=str(round(xmax, 3)) + "m")
    canvas.create_text((xmax * (1 / a)) - 45, 460, text="Range")
    canvas.create_text((xmax * (1 / a) / 2),
                       475 - (ymax * b),
                       text=str(round(ymax, 3)) + "m")
    canvas.create_text((xmax * (1 / a) / 2),
                       460 - (ymax * b),
                       text="Max Height")


def TScale(T):
    canvas.delete(tk.ALL)
    T = int(scaleT.get())
    v = int(scalev.get())
    g = int(scaleg.get())
    projectile()
    p_graph(T, v, g)


def vScale(v):
    canvas.delete(tk.ALL)
    T = int(scaleT.get())
    v = int(scalev.get())
    g = int(scaleg.get())
    projectile()
    p_graph(T, v, g)


def gScale(g):
    canvas.delete(tk.ALL)
    T = int(scaleT.get())
    v = int(scalev.get())
    g = int(scaleg.get())


def Scale():
    canvas.delete(tk.ALL)
    T = int(scaleT.get())
    v = int(scalev.get())
    g = int(scaleg.get())
    xmax = ((v**2) * (math.sin(math.radians(2 * T)))) / g
    ymax = ((v**2) * (math.sin(math.radians(T)))**2) / (2 * g)

    a = (xmax) / 800
    b = 440 / (ymax)

    p_graph(T, v, g, a, b)

