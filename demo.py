"""Replay the verified nonlinear trajectories for a course presentation."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("Spacecraft pointing | nonlinear simulation replay")
case = tk.StringVar(value="combined")
menu = ttk.Combobox(root, textvariable=case, state="readonly",
                    values=("nominal", "mismatch", "pulse", "observer", "combined"))
menu.pack()
canvas = tk.Canvas(root, width=760, height=420, background="white")
canvas.pack()
index = 0
job = None
traces = {}


def frame():
    global index, job
    canvas.delete("all")
    for panel, (col, cap, label) in enumerate([(1, 12, "Pointing error (deg)"),
                                               (2, .32, "Commanded torque (N m)")]):
        top = 30 + 190*panel
        canvas.create_text(55, top-12, text=label, anchor="w")
        canvas.create_line(55,top,55,top+140,710,top+140)
        for v in (0, cap/2, cap):
            canvas.create_text(48,top+140-140*v/cap,text=f"{v:g}",anchor="e")
        for sec in (0,10,20,30,40):
            canvas.create_text(55+655*sec/40,top+151,text=str(sec))
        for method, color in (("PP","navy"),("LQR","firebrick")):
            points = []
            for row in traces[method][:index+1]:
                points.extend((55+655*row[0]/40, top+140-140*row[col]/cap))
            if len(points)>=4:
                canvas.create_line(*points,fill=color,width=2)
    canvas.create_text(380,398,text=f"Time (s)     t = {index/10:.1f} s     |     PP (blue)     LQR (red)")
    if index < 400:
        index += 1
        job = root.after(50, frame)
    else:
        job = None


def replay(*_):
    global index, job
    if job is not None:
        root.after_cancel(job)
    for method in ("PP","LQR"):
        path = Path(__file__).resolve().parent/"results"/f"{method}_{case.get()}.dat"
        traces[method] = [list(map(float,row.split())) for row in path.read_text().splitlines()[1:]]
    index = 0
    frame()


menu.bind("<<ComboboxSelected>>", replay)
ttk.Button(root,text="Replay",command=replay).pack()
replay()
root.mainloop()
