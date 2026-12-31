"""Run from the root with Pillow, DM Sans and Fraunces font file paths."""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

scan, pause, commit, hit, miss, _ = map(
    json.loads, Path("examples/trace.jsonl").read_text().splitlines()
)
paper, ink, rust, faint = "#F5EFE2", "#442B1D", "#97482E", "#DCCAB4"


def draw_frame(kind, t):
    image = Image.new("RGB", (1536, 432), paper)
    pen = ImageDraw.Draw(image)

    def label(x, y, value, size=17, color=ink, face=1):
        pen.text(
            (2 * x, 2 * y),
            value,
            font=ImageFont.truetype(sys.argv[face], 2 * size),
            fill=color,
            anchor="lm",
        )

    def progress(start):
        x = max(0, min(1, (t - start) / 0.85))
        return x * x * (3 - 2 * x)

    if kind == "routing":
        label(32, 32, "01    /    CAPTURE", 14, rust)
        label(
            32,
            78,
            "A scan needs a second look" if t < 2 else "A resident confirms the model",
            34,
            ink,
            2,
        )
        labels = [
            scan["trace"][0],
            scan["status"],
            pause["status"],
            commit["trace"][-1],
        ]
        points = [48, 242, 445, 650]
        for j, x in enumerate(points):
            active = progress(j * 1.65)
            if j:
                start = points[j - 1]
                pen.line((start * 2, 272, x * 2, 272), faint, 3)
                pen.line(
                    (start * 2, 272, 2 * (start + active * (x - start)), 272), rust, 4
                )
        for j, x in enumerate(points):
            color = rust if t >= j * 1.65 else "#927F6B"
            pen.ellipse((2 * x - 15, 257, 2 * x + 15, 287), color)
            label(x - 15, 170, labels[j].capitalize(), 19, color)
        label(
            565,
            32,
            ["OCR     57%", "Retake requested", "OCR     98%", "K-42     /     Saved"][
                min(3, int(t / 1.65))
            ],
            16,
            rust,
        )
    else:
        label(30, 33, "02    /    LOOKUP", 14, rust)
        label(30, 84, hit["model"], 42, ink, 2)
        label(32, 142, "Clicking" if t < 4 else "Rattle", 21)
        pen.line((418, 44, 418, 380), faint, 3)
        p = progress(0.35 if t < 4 else 4)
        label(247, 45, "MATCHING PASSAGE" if t < 4 else "NO EVIDENCE", 14, rust)
        row = hit if t < 4 else miss
        label(247, 100, row["answer"][: round(p * len(row["answer"]))], 25, ink, 2)
        if p == 1:
            label(247, 161, row["citation"] or "No citation returned", 19, rust)
        pen.line((494, 262, 494 + int(900 * p), 262), rust, 3)
    return image.resize((768, 216), Image.Resampling.LANCZOS)


for kind in ("routing", "lookup"):
    frames = [draw_frame(kind, i / 12) for i in range(84)]
    frames += [Image.blend(frames[-1], frames[0], j / 12) for j in range(1, 13)]
    frames[0].save(
        "media/" + kind + ".gif",
        save_all=True,
        append_images=frames[1:],
        duration=[80, 80, 90] * 32,
        loop=0,
        optimize=True,
    )
