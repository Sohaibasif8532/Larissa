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
        return draw_lookup(t)

    return image.resize((768, 216), Image.Resampling.LANCZOS)


def draw_lookup(t):
    """Two readable, distinct scenarios; never cross-fade overlapping text."""
    image = Image.new("RGB", (1536, 544), paper)
    pen = ImageDraw.Draw(image)
    no_match = t >= 4
    row = miss if no_match else hit
    local = t - 4 if no_match else t

    def write(x, y, value, size, color=ink, face=1, max_width=None):
        font = ImageFont.truetype(sys.argv[face], 2 * size)
        bounds = pen.textbbox((x * 2, y * 2), value, font=font, anchor="lt")
        if max_width is not None and bounds[2] - bounds[0] > max_width * 2:
            raise ValueError(f"Text exceeds column: {value}")
        pen.text((x * 2, y * 2), value, font=font, fill=color, anchor="lt")

    def rule(x1, y1, x2, y2, color=faint, width=2):
        pen.line((x1 * 2, y1 * 2, x2 * 2, y2 * 2), fill=color, width=width * 2)

    def arrow(x, finished):
        color = rust if finished else faint
        rule(x, 142, x + 17, 142, color, 1)
        rule(x + 11, 136, x + 17, 142, color, 1)
        rule(x + 11, 148, x + 17, 142, color, 1)

    write(30, 22, "02  /  GROUNDED RETRIEVAL", 13, rust, max_width=405)
    write(30, 47, "From question to evidence", 30, ink, 2, max_width=705)
    rule(30, 92, 738, 92, faint, 1)
    # Each step owns a bounded column. Reveal emphasis through color, not text overlap.
    write(30, 110, "01  ASK", 13, rust, max_width=185)
    write(30, 138, "Why is my fridge", 20, ink, max_width=181)
    write(30, 163, "rattling?" if no_match else "clicking?", 20, ink, max_width=181)
    arrow(220, local >= 0.6)
    write(263, 110, "02  REMEMBER", 13, rust, max_width=190)
    write(263, 137, "K-42", 32, ink, 1, max_width=165)
    write(263, 176, "Kitchen fridge", 17, ink, max_width=175)
    arrow(431, local >= 1.2)
    write(478, 110, "03  FIND EVIDENCE", 13, rust, max_width=250)
    if no_match:
        write(478, 138, "No matching", 24, ink, 2, max_width=250)
        write(478, 166, "passage", 24, ink, 2, max_width=250)
        write(478, 202, "No citation returned", 15, rust, max_width=250)
    else:
        write(478, 138, "A click can precede", 21, ink, 2, max_width=250)
        write(478, 163, "ice release.", 21, ink, 2, max_width=250)
        write(478, 202, "Source: " + row["citation"], 15, rust, max_width=250)
    # Timeline strip communicates which action is active without obscuring wording.
    rule(30, 233, 738, 233, faint, 1)
    active = min(3, int(local / 0.6) + 1)
    lengths = [206, 214, 261]
    xs = [30, 263, 478]
    for i, (x, length) in enumerate(zip(xs, lengths), start=1):
        rule(x, 232, x + length, 232, rust if active >= i else faint, 2)
    write(30, 246, "No match? No invented answer." if no_match else "A remembered model narrows the search to its own manual.", 15, ink, max_width=705)
    return image.resize((768, 272), Image.Resampling.LANCZOS)


for kind in (sys.argv[3:] or ["routing", "lookup"]):
    if kind == "lookup":
        frames = [draw_lookup(i / 12) for i in range(96)]
    else:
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
