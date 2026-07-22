import tkinter as tk
import tkinter.messagebox

def CheckV():
    global v
    p = v.partition('.')
    if (p[0].isdigit() and p[1] == '.' and p[2].isdigit()) or (
            p[0] == '' and p[1] == '.'
            and p[2].isdigit()) or (p[0].isdigit() and p[1] == '.'
                                    and p[2] == '') or v.isdigit():
        v = float(v)
        if v > 0:
            return True
        else:
            tk.messagebox.showerror("Error", "The velocity cannot be 0")
            return False

    else:
        tk.messagebox.showerror("Error", "The velocity is cannot be 0")
        return False


def Checkg():
    global g
    p = g.partition('.')
    if (p[0].isdigit() and p[1] == '.' and p[2].isdigit()) or (
            p[0] == '' and p[1] == '.'
            and p[2].isdigit()) or (p[0].isdigit() and p[1] == '.'
                                    and p[2] == '') or g.isdigit():
        g = float(g)
        if g > 0:
            return True
        else:
            tkinter.messagebox.showerror("ERROR", "The gravity cannot be 0")
            return False
    else:
        tkinter.messagebox.showerror("ERROR",
                                     "The gravity entered is not valid")
        return False

def Help():
    message = " This application is designed to give a visual representation of projectile motion. You can input the desired values of initial velocity, angle and gravity on the left and then press calculate, or you can use the sliders below the graph. The results will be displayed on the right."
    tkinter.messagebox.showinfo("HELP", message)
