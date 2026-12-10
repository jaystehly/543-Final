"""Export the compiled deck with speaker notes and a playable GIF on slide 10."""
from io import BytesIO
from pathlib import Path
import re

import pymupdf
from pptx import Presentation
from pptx.util import Inches

ROOT = Path(__file__).resolve().parent
NOTES = re.findall(r"^\\note\{(.*)\}$", (ROOT/"presentation.tex").read_text(), re.M)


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
                picture = str(ROOT/"simulation.gif")
            else:
                pixmap = page.get_pixmap(matrix=pymupdf.Matrix(3.5,3.5), alpha=False)
                picture = BytesIO(pixmap.tobytes("png"))
            slide.shapes.add_picture(picture, 0, 0, deck.slide_width, deck.slide_height)
            slide.notes_slide.notes_text_frame.text = note.replace("--", "–")
    deck.save(ROOT/"Spacecraft_Attitude_Control.pptx")


if __name__ == "__main__":
    main()
