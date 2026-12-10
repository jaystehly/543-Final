"""Render recorded trajectories as a one-pass GIF."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SIZE = (1280, 720)
INK = "#12334b"
TEAL = "#007572"
RUST = "#b04a21"
SCENARIOS = {
    "nominal": "Nominal inertia and full-state sensing",
    "mismatch": "20% inertia increase and full-state sensing",
    "pulse": "Full-state sensing with an external torque pulse",
    "observer": "Attitude-only sensing and nominal inertia",
    "combined": "Attitude-only sensing, unequal inertia, external torque pulse",
}


def text(draw, pos, label, size, *, color=INK, anchor="la", bold=False):
    font = ImageFont.load_default(size=size)
    draw.text(pos, label, fill=color, font=font, anchor=anchor,
              stroke_width=int(bold), stroke_fill=color)


def read_trace(method, scenario):
    data = (ROOT/"results"/f"{method}_{scenario}.dat").read_text().splitlines()
    return [tuple(map(float, row.split()[:3])) for row in data[1:]]


def render(traces, index, scenario):
    image = Image.new("RGB", SIZE, "white")
    draw = ImageDraw.Draw(image)
    time = traces[0][index][0]
    text(draw, (55,42), f"{scenario.title()} simulation", 44, bold=True)
    text(draw, (55,101), SCENARIOS[scenario], 25)
    text(draw, (1225,54), f"{time:4.1f} / 40 s", 29, anchor="ra")
    text(draw, (55,155), "Pole placement", 24, color=TEAL, bold=True)
    text(draw, (265,155), "LQR", 24, color=RUST, bold=True)
    has_pulse = scenario in ("pulse", "combined")
    if has_pulse:
        text(draw, (1225,155), "Shaded interval: torque pulse (10–15 s)", 23, anchor="ra")

    for left, column, top_label, scale, ticks in (
        (105,1,"Pointing error (deg)",11.,[0,2,4,6,8,10]),
        (722,2,"Commanded torque norm (N·m)",.32,[0,.08,.16,.24,.32]),
    ):
        right, top, bottom = left+482, 240, 574

        def pos(t, value):
            return left+(right-left)*t/40, bottom-(bottom-top)*value/scale

        if has_pulse:
            draw.rectangle((pos(10,scale)[0],top,pos(15,0)[0],bottom), fill="#fff1d8")
        for value in ticks:
            y = pos(0,value)[1]
            draw.line((left,y,right,y),fill="#dce5eb",width=2)
            text(draw,(left-11,y),f"{value:g}",21,anchor="rm")
        for tick in (0,10,20,30,40):
            x = pos(tick,0)[0]
            draw.line((x,top,x,bottom),fill="#dce5eb")
            text(draw,(x,bottom+12),str(tick),20,anchor="mt")
        draw.line((left,top,left,bottom,right,bottom),fill=INK,width=2)
        if column == 1:
            y = pos(0,.2)[1]
            for x in range(left,right,12):
                draw.line((x,y,min(x+6,right),y),fill="#748994",width=2)
        for trace, color in zip(traces,(TEAL,RUST)):
            points = [pos(row[0],row[column]) for row in trace[:index+1]]
            if len(points)>1:
                draw.line(points,fill=color,width=5)
            x,y = points[-1]
            draw.ellipse((x-5,y-5,x+5,y+5),fill=color)
        text(draw,(left,203),top_label,25,bold=True)
        text(draw,((left+right)/2,613),"Simulation time (s)",22,anchor="mt")

    text(draw,(55,670),"Dashed line: 0.2° pointing tolerance  |  Playback: 2× simulation speed",23)
    return image


def export_replay(scenario, output, *, still_output=None):
    """Save the full selected case, independent of the live replay position."""
    traces = [read_trace(method, scenario) for method in ("PP","LQR")]
    last = len(traces[0])-1
    still = render(traces, last, scenario)
    if still_output is not None:
        still.save(still_output)
    palette = still.quantize(colors=128)
    indices = [*range(0, last, 4), last]
    frames = [render(traces, i, scenario).quantize(palette=palette, dither=Image.Dither.NONE)
              for i in indices]
    frames[0].save(output, format="GIF", save_all=True, append_images=frames[1:],
                   duration=[200]*(len(frames)-1)+[3000], optimize=True, disposal=1)


if __name__ == "__main__":
    export_replay("combined", ROOT/"simulation.gif",
                  still_output=ROOT/"simulation_still.png")
