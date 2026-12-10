"""Replay the verified nonlinear trajectories for a course presentation."""
import argparse
from pathlib import Path

CASES = ("nominal", "mismatch", "pulse", "observer", "combined")


def save_gif(scenario, destination):
    # Import lazily so the on-screen replay still runs without Pillow.
    from render_replay import export_replay
    export_replay(scenario, destination)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--case", choices=CASES, default="combined")
parser.add_argument("--export-gif", type=Path, metavar="PATH",
                    help="Export the entire selected run and exit without opening Tk.")
args = parser.parse_args()
if args.export_gif is not None:
    try:
        save_gif(args.case, args.export_gif)
    except ModuleNotFoundError as error:
        if error.name != "PIL":
            raise
        parser.exit(1, "GIF export requires Pillow. Install it with: python -m pip install Pillow\n")
    print(f"Saved {args.export_gif.resolve()}")
    raise SystemExit

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

root = tk.Tk()
root.title("Spacecraft pointing | nonlinear simulation replay")
case = tk.StringVar(value=args.case)
menu = ttk.Combobox(root, textvariable=case, state="readonly",
                    values=CASES)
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


def export_selected():
    scenario = case.get()
    destination = filedialog.asksaveasfilename(
        parent=root, title="Export simulation GIF", defaultextension=".gif",
        filetypes=[("GIF animation", "*.gif")], initialfile=f"{scenario}_simulation.gif",
    )
    if not destination:
        return
    try:
        save_gif(scenario, destination)
    except ModuleNotFoundError as error:
        if error.name != "PIL":
            raise
        messagebox.showerror("GIF export",
                             "Install Pillow with: python -m pip install Pillow", parent=root)
    except OSError as error:
        messagebox.showerror("GIF export failed", str(error), parent=root)
    else:
        messagebox.showinfo("GIF exported", f"Saved to {destination}", parent=root)


menu.bind("<<ComboboxSelected>>", replay)
ttk.Button(root,text="Replay",command=replay).pack()
ttk.Button(root,text="Export GIF",command=export_selected).pack()
replay()
root.mainloop()
