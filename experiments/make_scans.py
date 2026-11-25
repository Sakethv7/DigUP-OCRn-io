"""Make two synthetic scanned PDFs from pages of a public paper (Adam, arXiv 1412.6980).
Deterministic: fixed seed. Output is image-only, slightly skewed and noisy."""
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
JOBS = {"scan_adam_a.pdf": (2, 3), "scan_adam_b.pdf": (7, 8)}
random.seed(7)

for name, (first, last) in JOBS.items():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "150", "-png", "-f", str(first), "-l", str(last),
                        str(SRC), f"{tmp}/p"], check=True)
        pages = []
        for png in sorted(Path(tmp).glob("p-*.png")):
            img = Image.open(png).convert("L")
            img = img.rotate(random.uniform(-0.7, 0.7), expand=False, fillcolor=255)
            img = img.filter(ImageFilter.GaussianBlur(0.6))
            px = img.load()
            for _ in range(img.width * img.height // 60):
                x, y = random.randrange(img.width), random.randrange(img.height)
                px[x, y] = max(0, px[x, y] - random.randint(20, 90))
            pages.append(img.convert("RGB"))
        pages[0].save(OUT / name, "PDF", save_all=True, append_images=pages[1:], resolution=150)
        print(OUT / name, len(pages), "pages")
