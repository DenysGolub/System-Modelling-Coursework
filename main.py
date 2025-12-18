import tkinter as tk
from gui import App

def entry_point():
    root = tk.Tk()
    app = App(root)
    app.mainloop()
    
entry_point()