"""Render recorded trajectories as a one-pass GIF."""
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SIZE = (760, 420)
CASES = ("nominal", "mismatch", "pulse", "observer", "combined")
METHOD_COLORS = (("PP", "navy"), ("LQR", "firebrick"))
FRAME_DELAY_MS = 50
FONT = ImageFont.load_default(size=13)


def load_traces(scenario):
    traces = []
    for method, _ in METHOD_COLORS:
        data = (ROOT / "results" / f"{method}_{scenario}.dat").read_text().splitlines()
        traces.append([tuple(map(float, row.split()[:3])) for row in data[1:]])
    return traces


def render(traces, index):
    """Draw the chart shown in the simulation window and in exported frames."""
    image = Image.new("P", SIZE, 255)
    palette = [channel for gray in range(256) for channel in (gray,)*3]
    for i, (_, color) in enumerate(METHOD_COLORS, start=1):
        palette[3*i:3*i+3] = ImageColor.getrgb(color)
    image.putpalette(palette)
    draw = ImageDraw.Draw(image)
    left, right = 55, 710

    for top, column, cap, label in (
        (30, 1, 12, "Pointing error (deg)"),
        (220, 2, .32, "Commanded torque (N m)"),
    ):
        bottom = top + 140

        def position(time, value):
            return left + (right-left)*time/40, bottom - 140*value/cap

        draw.text((left, top-12), label, fill=0, font=FONT, anchor="lm")
        draw.line((left, top, left, bottom, right, bottom), fill=0)
        for value in (0, cap/2, cap):
            _, y = position(0, value)
            draw.text((48, y), f"{value:g}", fill=0, font=FONT, anchor="rm")
        for sec in (0, 10, 20, 30, 40):
            x, _ = position(sec, 0)
            draw.text((x, bottom+12), str(sec), fill=0, font=FONT, anchor="mm")
        for color, trace in enumerate(traces, start=1):
            points = [position(row[0], row[column]) for row in trace[:index+1]]
            if len(points) > 1:
                draw.line(points, fill=color, width=2)

    time = traces[0][index][0]
    draw.text((380,398), f"Time (s)     t = {time:.1f} s     |     PP (blue)     LQR (red)",
              fill=0, font=FONT, anchor="mm")
    return image


def export_replay(scenario, output, *, still_output=None):
    """Save the full selected case, independent of the live replay position."""
    traces = load_traces(scenario)
    last = len(traces[0])-1
    still = render(traces, last)
    if still_output is not None:
        still.save(still_output)
    indices = [*range(0, last, 4), last]
    frames = [render(traces, i) for i in indices]
    frames[0].save(output, format="GIF", save_all=True, append_images=frames[1:],
                   duration=[(b-a)*FRAME_DELAY_MS for a, b in zip(indices, indices[1:])]+[3000], optimize=True, disposal=1)


if __name__ == "__main__":
    export_replay("combined", ROOT/"simulation.gif",
                  still_output=ROOT/"simulation_still.png")
