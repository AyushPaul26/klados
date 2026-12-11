"""Render synthetic worktrees on macOS. Run uv run --with pillow==13.0.0 python scripts/render_demo.py."""

import io
import os
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from rich.console import Console
from rich.text import Text

from klados.cli import render
from klados.inventory import Tree

OUT = Path(__file__).resolve().parents[1] / "docs/demo"
WIDTH = 104
TEAL, WHITE, MUTED = "#7ae6bc", "#edf6ff", "#a1b7ce"
COLORS = {1: "#ff8b8b", 2: TEAL, 3: "#f2bd78", 6: "#86cafa"}
CHAPTERS = [
    ("All repositories", "klados ~/code", "all"),
    ("Quiet for a month", "klados ~/code --linked --stale", "stale"),
    ("Compare projects", "klados ~/code --stats", "stats"),
    ("Review before removing", "klados ~/code --clean", "clean"),
]


def output(view):
    now = 1796083200
    rows = []
    for project, branch, age, last, ahead, behind, block in [
        ("atlas", "main", 182, 0, 0, 0, "primary"),
        ("atlas", "fix/headers", 48, 41, 0, 17, ""),
        ("atlas", "ai/search", 9, 2, 4, 3, "changes"),
        ("atlas", "docs/setup", 24, 16, 0, 8, ""),
        ("lumen", "main", 210, 1, 0, 0, "primary"),
        ("lumen", "ai/metrics", 54, 33, 3, 16, ""),
        ("lumen", "fix/icons", 49, 47, 0, 23, "locked"),
        ("orbit", "main", 160, 0, 0, 0, "primary"),
        ("orbit", "ui/filters", 60, 51, 0, 37, ""),
        ("orbit", "ai/billing", 5, 1, 0, 4, "untracked"),
    ]:
        reasons = ([block] if block else []) + (["unmerged"] if ahead else [])
        primary = branch == "main"
        path = "~/code/" + project if primary else "~/trees/" + project + "/" + branch
        rows.append(
            Tree(
                "~/code/" + project,
                path,
                branch,
                "c0ffee123",
                "refs/heads/main",
                "c0ffee123",
                now - age * 86400,
                now - last * 86400,
                ahead,
                behind,
                modified=3 if block == "changes" else 0,
                untracked=1 if block == "untracked" else 0,
                blockers=reasons,
                merged=not ahead,
                candidate=not reasons,
                primary=primary,
            )
        )
    if view == "stale":
        rows = [t for t in rows if not t.primary and now - t.last >= 30 * 86400]
    if view == "clean":
        rows = [t for t in rows if t.candidate]
    buf = io.StringIO()
    console = Console(
        file=buf,
        width=WIDTH,
        height=32,
        force_terminal=True,
        color_system="standard",
        highlight=False,
        no_color=False,
    )
    render(console, rows, now, summary=view == "stats", preview=view == "clean")
    return [
        list(console.render(Text.from_ansi(line)))
        for line in buf.getvalue().strip("\n").splitlines()
    ]


def font(size, bold=False):
    face = "Bold" if bold else "Regular"
    file = Path.home() / f"Library/Fonts/JetBrainsMonoNerdFont-{face}.ttf"
    if file.is_file():
        return ImageFont.truetype(str(file), size)
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size, index=int(bold))


def terminal(chapter, lines, size, typing=None, step=None):
    title, command, _ = chapter
    regular, bold = font(size), font(size, True)
    cell = regular.getlength("0")
    line = round(1.42 * size)
    pad = 2 * size
    w = round(WIDTH * cell) + 2 * pad
    h = 5 * line + (len(lines) if step is None else 24) * line
    img = Image.new("RGB", (w, h), "#071218")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (size // 2, size // 2, w - size // 2, h - size // 2),
        size,
        fill="#101f27",
        outline="#30465b",
        width=2,
    )
    d.text((pad, line * 1.4), "Klados", font=bold, fill=TEAL, anchor="lm")
    d.text(
        (pad + cell * 8, line * 1.4),
        "/  " + title,
        font=regular,
        fill=MUTED,
        anchor="lm",
    )
    if step is not None:
        for i in range(len(CHAPTERS)):
            x = w - pad - (len(CHAPTERS) - i) * 2 * size
            d.rounded_rectangle(
                (x, line * 1.4 - 2, x + size * 1.6, line * 1.4 + 2),
                2,
                fill=TEAL if i == step else "#354c60",
            )
    d.line((pad, line * 2.2, w - pad, line * 2.2), fill="#30465b")
    d.text(
        (pad, line * 3.2), "$ " + command[:typing], font=bold, fill=TEAL, anchor="lm"
    )
    if typing is not None:
        x = pad + (typing + 2) * cell
        d.rectangle(
            (x, line * 3.2 - size / 2, x + cell - 2, line * 3.2 + size / 2), fill=TEAL
        )
        return img
    for i, segments in enumerate(lines):
        x, y = pad, (4.7 + i) * line
        for seg in segments:
            if seg.text == "\n":
                continue
            style = seg.style
            color = (
                COLORS.get(style.color.number, WHITE)
                if style and style.color
                else WHITE
            )
            if style and style.dim:
                color = MUTED
            d.text(
                (x, y),
                seg.text,
                font=bold if style and style.bold else regular,
                fill=color,
                anchor="lm",
            )
            x += cell * len(seg.text)
    return img


def main():
    os.environ["TZ"] = "UTC"
    time.tzset()
    OUT.mkdir(exist_ok=True, parents=True)
    frames, durations = [], []
    for index, chapter in enumerate(CHAPTERS):
        lines = output(chapter[2])
        if not index:
            terminal(chapter, lines, 24).save(OUT / "dashboard.png", optimize=True)
        for n in range(0, len(chapter[1]), 2):
            frames.append(terminal(chapter, lines, 17, n, index))
            durations.append(90)
        frames.append(terminal(chapter, lines, 17, len(chapter[1]), index))
        durations.append(350)
        frames.append(terminal(chapter, lines, 17, step=index))
        durations.append(4200)
    # A static preview should show actual output, even when animation is disabled.
    start = durations.index(4200)
    frames = frames[start:] + frames[:start]
    durations = durations[start:] + durations[:start]
    frames[0].save(
        OUT / "terminal-demo.gif",
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


if __name__ == "__main__":
    main()
