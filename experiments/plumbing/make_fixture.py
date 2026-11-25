"""Make a synthetic two-page scanned PDF. Plumbing only, not adoption evidence."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "synthetic_two_page.pdf"
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
W, H = 1240, 1754  # A4 at 150 dpi


def page(lines: list[str], table: list[list[str]] | None = None) -> Image.Image:
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    body, head = ImageFont.truetype(FONT, 34), ImageFont.truetype(FONT, 48)
    y = 120
    d.text((100, y), lines[0], font=head, fill="black")
    y += 110
    for line in lines[1:]:
        d.text((100, y), line, font=body, fill="black")
        y += 60
    if table:
        y += 40
        for r, row in enumerate(table):
            for c, cell in enumerate(row):
                d.text((100 + c * 340, y), cell, font=body, fill="black")
            d.line((100, y + 48, 1100, y + 48), fill="black", width=2 if r == 0 else 1)
            y += 64
    return img


p1 = page(["Pump Station Report", "Document: SYN-001 (synthetic test file).",
           "Pump P-101 design flow is 42.5 L/min.",
           "Relief valve V-7 opens at 6.3 bar."])
p2 = page(["Test Results", "Measured on the synthetic bench."],
          [["Unit", "Flow L/min", "Pressure bar", "Temp C"],
           ["P-101", "41.8", "5.9", "37"],
           ["P-102", "39.2", "6.1", "41"],
           ["P-103", "44.7", "5.4", "35"]])
p1.save(OUT, "PDF", save_all=True, append_images=[p2], resolution=150)
print(OUT)
