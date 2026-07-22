from tkinter import StringVar
from inputs import velocity_entry, angle_entry, gravity_entry
from output import text3, text4, text5
from canvasGraph import p_graph
import math
from test import CheckV,CheckT,Checkg

#Calculator
def projectile():
    global v, T, g, Text3, Text4, text5
    v = velocity_entry.get()  #Asks the user to enter the velocity
    T = angle_entry.get()  #Asks the user to enter the angle
    g = gravity_entry.get()  #Asks the user to enter gravity

    v_test = CheckV()
    T_test = CheckT()
    g_test = Checkg()

    if v_test is True and T_test is True and g_test is True:  # Runs the following code if all
        # the functions return true
        X = ((v**2) * (math.sin(math.radians(2 * T)))) / g

        h = ((v**2) * (math.sin(math.radians((T))))**2) / (2 * g)

        t = (2 * v * math.sin(math.radians(T))) / g

        text3.set(StringVar("%.3f" % X))
        text4.set(StringVar("%.3f" % h))
        text5.set(StringVar("%.3f" % t))

        p_graph(T, v, g)

        return X, h, t
