from tkinter import Label, StringVar
from mainWindow import main_window

###### Outputs #######
######################
output_label = Label(main_window, text="Results", bg="#393939")
output_label.config(font=("Courier", 24))


###### Distance ######
######################
hd = Label(main_window, text="Horizontal Distane (m) :", bg="#393939")
text3 = StringVar()
r_hd = Label(main_window, textvariable=text3)


###### Height ########
######################
max_h = Label(main_window, text="Maximum height (m):", bg="#393939")
text4 = StringVar()
r_max_h = Label(main_window, textvariable=text4)
r_max_h.pack()


##### Time Taken #####
######################
tt = Label(main_window, text="Time Taken (s): ", bg="#606060")
text5 = StringVar()
r_tt = Label(main_window, textvariable=text5)

