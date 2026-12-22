"""進捗報告の動画の共通スタイル．図（figstyle）と同じ font・配色・言葉にそろえる．

compose():   映像を白い背景に並べ，label・結果・出来事・速度を付けて mp4 と代表画面の PNG を書き出す．
filmstrip(): 同じ映像の要る場面を，論文に載せられる連続写真の図にする．
時刻はすべて，元の映像の秒数で渡す．ffmpeg が要る．
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from figstyle import BASE, FAIL, INK, SUCCESS, new_fig, save, setup

W, FPS, MARGIN, GAP = 1280, 30, 24, 24
TEXT_PX, ROW = 28, 48      # 文字の高さと，映像の上下に取る余白
HOLD, EVENT = 1.0, 1.5     # 最後の画面を止める秒数，出来事を出す秒数（出力の時間）
MAX_LEN = 20
OUTCOME = {"Success": SUCCESS, "Failure": FAIL}  # ほかの結果は灰色の印


@dataclass
class Clip:
    path: str
    label: str
    start: float = 0.0
    end: float | None = None
    outcome: str | None = None
    events: list = field(default_factory=list)   # [(時刻, "Fold"), ...]


def _run(*args):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stdout


def _probe(path):
    d = json.loads(_run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", path))
    s = d["streams"][0]
    w, h = s["width"], s["height"]
    if any(abs(int(x.get("rotation", 0))) % 180 == 90 for x in s.get("side_data_list", [])):
        w, h = h, w
    return w, h, float(d["format"]["duration"])


def _png(path, h, draw, transparent=False):
    fig = plt.figure(figsize=(W / 100, h / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W), ax.set_ylim(h, 0), ax.axis("off")
    draw(ax)
    fig.savefig(path, dpi=100, transparent=transparent)
    plt.close(fig)


def _check(clips, length):
    for c in clips:
        for s in [c.label, c.outcome or ""] + [e[1] for e in c.events]:
            if re.search(r"[^\x00-\x7F]", s):
                print(f"[style] 英語でない文字: {s!r}", file=sys.stderr)
            if len(s.split()) > 4:
                print(f"[style] label が長い（4 語まで）: {s!r}", file=sys.stderr)
    if length > MAX_LEN:
        print(f"[style] {length:.0f} 秒ある．{MAX_LEN} 秒までに切るか，速度を上げる", file=sys.stderr)


def compose(clips, out, speed=1):
    if not 1 <= len(clips) <= 4:
        raise ValueError("並べるのは 4 本まで")
    setup()
    out, size = Path(out), TEXT_PX * 72 / 100
    info = [_probe(c.path) for c in clips]
    ends = [c.end if c.end is not None else i[2] for c, i in zip(clips, info)]
    length = max((e - c.start) / speed for c, e in zip(clips, ends)) + HOLD
    _check(clips, length)

    cols = {1: 1, 2: 2, 3: 3, 4: 2}[len(clips)]
    tw = (W - 2 * MARGIN - (cols - 1) * GAP) // cols // 2 * 2
    if cols == 1:
        tw = 960
    th = int(max(tw * h / w for w, h, _ in info)) // 2 * 2
    left = (W - cols * tw - (cols - 1) * GAP) // 2
    rows = (len(clips) + cols - 1) // cols
    H = (rows * (th + 2 * ROW) + ROW) // 2 * 2
    pos = [(left + (i % cols) * (tw + GAP), ROW + (i // cols) * (th + 2 * ROW)) for i in range(len(clips))]

    with tempfile.TemporaryDirectory() as tmp:
        def base(ax):
            kw = dict(fontsize=size, color=INK, va="center")
            for c, (x, y) in zip(clips, pos):
                ax.text(x, y - ROW / 2, c.label, **kw)
                if c.outcome:
                    ax.add_patch(Rectangle((x, y + th + ROW / 2 - 9), 18, 18, color=OUTCOME.get(c.outcome, BASE), lw=0))
                    ax.text(x + 28, y + th + ROW / 2, c.outcome, **kw)
            ax.text(W - left, H - ROW / 2, f"{speed:g}x", ha="right", **kw)
        _png(f"{tmp}/base.png", H, base)

        args = ["-loop", 1, "-framerate", FPS, "-t", f"{length:.3f}", "-i", f"{tmp}/base.png"]
        chain, last = [], "[0:v]"
        for i, (c, e, (x, y)) in enumerate(zip(clips, ends, pos), 1):
            args += ["-ss", c.start, "-t", f"{e - c.start:.3f}", "-i", c.path]
            chain.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale={tw}:{th}:force_original_aspect_ratio=decrease,"
                         f"pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:white,setsar=1,tpad=stop_mode=clone:stop_duration={length:.3f}[c{i}]")
            chain.append(f"{last}[c{i}]overlay={x}:{y}:shortest=0[o{i}]")
            last = f"[o{i}]"
        n = len(clips)
        for c, (x, y) in zip(clips, pos):
            for t, name in c.events:
                n += 1
                a = (t - c.start) / speed
                _png(f"{tmp}/e{n}.png", H, lambda ax: ax.text(
                    x + tw, y + th + ROW / 2, name, fontsize=size, color=INK, ha="right", va="center"), True)
                args += ["-loop", 1, "-framerate", FPS, "-t", f"{length:.3f}", "-i", f"{tmp}/e{n}.png"]
                chain.append(f"{last}[{n}:v]overlay=0:0:enable='between(t,{a:.3f},{a + EVENT:.3f})'[o{n}]")
                last = f"[o{n}]"
        _run("ffmpeg", "-y", "-v", "error", *args, "-filter_complex", ";".join(chain), "-map", last, "-an",
             "-t", f"{length:.3f}", "-r", FPS, "-c:v", "libx264", "-crf", 20, "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", out)
    _run("ffmpeg", "-y", "-v", "error", "-ss", f"{max(length - 0.5, 0):.3f}", "-i", out, "-frames:v", 1, out.with_suffix(".png"))
    print(f"{out.name}: {W}x{H}, {length:.1f} s, {out.stat().st_size / 1e6:.1f} MB")


def filmstrip(path, times, labels, out):
    """times の画面を左から時間順に並べる．下に，最初の画面からの秒数を書く．"""
    if len(times) != len(labels) or not 2 <= len(times) <= 4:
        raise ValueError("画面は 2〜4 枚で，label と同じ数にする")
    setup()
    w, h, _ = _probe(path)
    width = "single" if len(times) == 2 else "double"
    from figstyle import WIDTH
    tile = WIDTH[width] / len(times) - 0.08
    fig, axes = new_fig(width, tile * h / w + 0.5, ncols=len(times))
    with tempfile.TemporaryDirectory() as tmp:
        for ax, t, name in zip(axes, times, labels):
            _run("ffmpeg", "-y", "-v", "error", "-ss", t, "-i", path, "-frames:v", 1, f"{tmp}/f.png")
            ax.imshow(plt.imread(f"{tmp}/f.png"))
            ax.set_xticks([]), ax.set_yticks([]), ax.spines[:].set_visible(False)
            ax.set_title(name, pad=4), ax.set_xlabel(f"{t - times[0]:.1f} s", labelpad=3)
        save(fig, out)
