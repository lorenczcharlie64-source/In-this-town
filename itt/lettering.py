"""Render a transparent lower-third strip for FFmpeg, no libass required."""

import os
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont


@lru_cache(maxsize=48)
def _font(size):
    paths = [
        os.getenv("ITT_FONT"),
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "DejaVuSans-Bold.ttf",
    ]
    for name in paths:
        if name:
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                if name == os.getenv("ITT_FONT"):
                    raise ValueError("ITT_FONT must point to a readable TrueType/OpenType font.")
    return ImageFont.load_default(size=size)


def _layout(text, width, scale):
    tokens = text.split()
    # Minimize imbalance between lines when a phrase does not fit on one line.
    for size in range(round(scale * width), 3, -1):
        font = _font(size)
        lengths = [font.getlength(w) for w in tokens]
        space = font.getlength(" ")
        full = sum(lengths) + space * (len(tokens) - 1)
        if full <= width * 0.82:
            return font, [(0, len(tokens), full)]
        choices = []
        for i in range(1, len(tokens)):
            left = sum(lengths[:i]) + (i - 1) * space
            right = full - left - space
            if max(left, right) <= width * 0.82:
                choices.append((abs(left - right), [(0, i, left), (i, len(tokens), right)]))
        if choices:
            return font, min(choices)[1]
    raise ValueError("A caption token is too wide. Insert a space or choose another font.")


def _plate(text, width, band, style, active):
    frame = Image.new("RGBA", (width, band))
    draw = ImageDraw.Draw(frame)
    tokens = text.split()
    font, lines = _layout(text, width, 0.057 if style == "clean" else 0.071)
    line_step = round(font.size * 1.12)
    y = (band - (len(lines) - 1) * line_step) / 2
    if style == "clean":
        half_x = max(length for _, _, length in lines) / 2 + 0.03 * width
        half_y = len(lines) * line_step / 2 + 0.015 * width
        draw.rounded_rectangle(
            (width / 2 - half_x, band / 2 - half_y, width / 2 + half_x, band / 2 + half_y),
            radius=0.02 * width,
            fill=(9, 20, 40, 218),
        )
    stroke = 0 if style == "clean" else max(1, round(0.0065 * width))
    for lo, hi, length in lines:
        x = (width - length) / 2
        for i in range(lo, hi):
            word = tokens[i]
            if stroke:
                draw.text(
                    (x, y + stroke * 0.75),
                    word,
                    font=font,
                    anchor="lm",
                    fill="#091331",
                    stroke_fill="#091331",
                    stroke_width=stroke,
                )
            draw.text(
                (x, y),
                word,
                font=font,
                anchor="lm",
                fill="#FFDB59" if i == active else "white",
                stroke_width=stroke,
                stroke_fill="#10213B",
            )
            x += font.getlength(word) + font.getlength(" ")
        y += line_step
    return frame


def _active(cue, seconds):
    if cue.get("words"):
        return next((i for i, w in enumerate(cue["words"]) if w["start"] <= seconds < w["end"]), -1)
    return min(
        len(cue["text"].split()) - 1,
        int((seconds - cue["start"]) / (cue["end"] - cue["start"]) * len(cue["text"].split())),
    )


def strips(cues, width, band, fps, frames, style):
    blank = bytes(width * band * 4)
    index, key = 0, None
    for number in range(frames):
        t = (number + 0.5) / fps
        while index < len(cues) and t >= cues[index]["end"]:
            index += 1
        if index >= len(cues) or t < cues[index]["start"]:
            yield blank
            continue
        cue = cues[index]
        active = _active(cue, t) if style == "highlight" else -1
        if key != (index, active):
            key = index, active
            plate = _plate(cue["text"], width, band, style, active)
            static = plate.tobytes()
        progress = (t - cue["start"]) / 0.11
        if progress < 1:
            moved = Image.new("RGBA", plate.size)
            moved.paste(plate, (0, round(width * 0.012 * (1 - progress) ** 2)))
            yield moved.tobytes()
        else:
            yield static
