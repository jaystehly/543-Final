"""Export the compiled deck with speaker notes and an editable GIF area."""
from io import BytesIO
from pathlib import Path
import re

import pymupdf
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
NOTES = re.findall(r"^\\note\{(.*)\}$", (ROOT/"presentation.tex").read_text(), re.M)

INK = RGBColor.from_string("12334B")
PAPER = RGBColor.from_string("F2F7FA")
WHITE = RGBColor.from_string("FFFFFF")


def add_text(slide, x, y, width, height, lines, size, *, color=INK, bold=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = line
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = color
    return box


def panel(slide, x, y, width, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                   Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_simulation_slide(slide):
    panel(slide, 0, 0, 13.334, 1.05, INK)
    add_text(slide, .46, .25, 12, .49, ["Combined simulation"], 26, color=WHITE, bold=True)
    add_text(slide, .46, 1.22, 12.42, .5,
             ["Attitude-only sensing   |   Inertia errors +20%, −15%, +10%   |   Torque pulse 10–15 s"], 17)
    placeholder = panel(slide, .55, 1.95, 8.0, 4.5, PAPER)
    placeholder.name = "GIF insertion area (16:9)"
    placeholder.line.color.rgb = RGBColor.from_string("C6D7E2")
    placeholder.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    label = placeholder.text_frame.paragraphs[0]
    label.text = "Insert simulation GIF here"
    label.alignment = PP_ALIGN.CENTER
    label.font.size = Pt(18)
    label.font.color.rgb = INK
    add_text(slide, 8.91, 2.03, 3.86, .35, ["Pointing tolerance"], 18, bold=True)
    add_text(slide, 8.91, 2.4, 3.86, .38, ["0.2° sustained"], 17)
    add_text(slide, 8.91, 3.02, 3.86, .35, ["Settling time"], 18, bold=True)
    add_text(slide, 8.91, 3.39, 3.86, .8, ["Pole placement  28.74 s", "LQR  23.90 s"], 17)
    add_text(slide, 8.91, 4.52, 3.86, .35, ["Peak torque"], 18, bold=True)
    add_text(slide, 8.91, 4.89, 3.86, .8, ["Pole placement  0.255 N·m", "LQR  0.295 N·m"], 17)
    panel(slide, 0, 7.16, 13.334, .34, PAPER)
    add_text(slide, .45, 7.16, 10, .32, ["MMAE 543  |  Spacecraft attitude control"], 11)
    add_text(slide, 12.37, 7.16, .5, .32, ["10"], 11)


def main():
    deck = Presentation()
    deck.slide_width = Inches(13 + 1/3)
    deck.slide_height = Inches(7.5)
    with pymupdf.open(ROOT/"presentation.pdf") as pages:
        if len(pages) != len(NOTES):
            raise ValueError("The PDF and source must have the same number of slides and notes.")
        for page, note in zip(pages, NOTES):
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            if page.number == 9:
                add_simulation_slide(slide)
            else:
                pixmap = page.get_pixmap(matrix=pymupdf.Matrix(3.5,3.5), alpha=False)
                slide.shapes.add_picture(BytesIO(pixmap.tobytes("png")), 0, 0,
                                         deck.slide_width, deck.slide_height)
            slide.notes_slide.notes_text_frame.text = note.replace("--", "–")
    deck.save(ROOT/"Spacecraft_Attitude_Control_Themed.pptx")


if __name__ == "__main__":
    main()
