"""Replay the verified nonlinear trajectories for a course presentation."""
import argparse
from pathlib import Path

CASES = ("nominal", "mismatch", "pulse", "observer", "combined")


def save_gif(scenario, destination):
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
        parser.exit(1, "The replay requires Pillow. Install it with: python -m pip install Pillow\n")
    print(f"Saved {args.export_gif.resolve()}")
    raise SystemExit

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    from PIL import ImageTk
    from render_replay import FRAME_DELAY_MS, load_traces, render
except ModuleNotFoundError as error:
    if error.name != "PIL":
        raise
    parser.exit(1, "The replay requires Pillow. Install it with: python -m pip install Pillow\n")

root = tk.Tk()
root.title("Spacecraft pointing | nonlinear simulation replay")
case = tk.StringVar(value=args.case)
menu = ttk.Combobox(root, textvariable=case, state="readonly", values=CASES)
menu.pack()
chart = ttk.Label(root)
chart.pack()
index = 0
job = None
traces = []


def frame():
    global index, job
    picture = ImageTk.PhotoImage(render(traces, index), master=root)
    chart.configure(image=picture)
    chart.image = picture

    if index < len(traces[0])-1:
        index += 1
        job = root.after(FRAME_DELAY_MS, frame)
    else:
        job = None


def replay(*_):
    global index, job, traces
    if job is not None:
        root.after_cancel(job)
    traces = load_traces(case.get())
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
    except OSError as error:
        messagebox.showerror("GIF export failed", str(error), parent=root)
    else:
        messagebox.showinfo("GIF exported", f"Saved to {destination}", parent=root)


menu.bind("<<ComboboxSelected>>", replay)
ttk.Button(root,text="Replay",command=replay).pack()
ttk.Button(root,text="Export GIF",command=export_selected).pack()
replay()
root.mainloop()
