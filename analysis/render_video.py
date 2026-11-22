#!/usr/bin/env python3
"""Merender jejak posisi burung menjadi video demo dan gambar diam.

Tiap burung digambar sebagai huruf V (dua segmen sayap), sehingga kawanan
terlihat seperti siluet murmuration terhadap langit senja.

Pemakaian:
    .venv/bin/python analysis/render_video.py --trace out/jejak-a.csv \
        --video out/demo-a.mp4 --snapshot figures/fig08-snapshot.png
"""

import argparse
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection

ROOT = Path(__file__).resolve().parent.parent

PANJANG = 1.1          # bentang sayap tiap burung (patch)
BATAS = 22             # setengah lebar pandangan (patch)
WARNA_BURUNG = "#161311"
WARNA_ELANG = "#7f1d1d"


def kanvas(batas=BATAS):
    fig, ax = plt.subplots(figsize=(6.4, 6.4), dpi=200)
    fig.subplots_adjust(0, 0, 1, 1)
    grad = np.linspace(0, 1, 512).reshape(-1, 1)
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
        "senja", ["#f6c98a", "#e0a887", "#a58ea0", "#54637f"])
    ax.imshow(grad, extent=[-batas, batas, -batas, batas], aspect="auto",
              origin="lower", cmap=cmap, zorder=0)
    ax.set_xlim(-batas, batas)
    ax.set_ylim(-batas, batas)
    ax.axis("off")
    return fig, ax


def goresan(sub):
    """Tiap burung digambar sebagai V: dua segmen sayap searah terbangnya."""
    rad = np.deg2rad(sub["heading"].to_numpy())
    x = sub["x"].to_numpy()
    y = sub["y"].to_numpy()
    fx, fy = np.sin(rad), np.cos(rad)
    sx, sy = np.cos(rad), -np.sin(rad)
    depan = np.c_[x + 0.35 * PANJANG * fx, y + 0.35 * PANJANG * fy]
    kiri = np.c_[x - 0.25 * PANJANG * fx + 0.45 * PANJANG * sx,
                 y - 0.25 * PANJANG * fy + 0.45 * PANJANG * sy]
    kanan = np.c_[x - 0.25 * PANJANG * fx - 0.45 * PANJANG * sx,
                  y - 0.25 * PANJANG * fy - 0.45 * PANJANG * sy]
    return np.stack([np.stack([depan, kiri], axis=1),
                     np.stack([depan, kanan], axis=1)], axis=1).reshape(-1, 2, 2)


def baca(trace):
    df = pd.read_csv(trace).dropna(subset=["tick", "x", "y"])
    return df[df["jenis"] == "burung"], df[df["jenis"] == "elang"], sorted(df["tick"].unique())


def snapshot(trace, keluar):
    burung, elang, ticks = baca(trace)
    t = int(ticks[len(ticks) * 3 // 4])
    fig, ax = kanvas()
    b = burung[burung["tick"] == t]
    ax.add_collection(LineCollection(goresan(b), colors=WARNA_BURUNG,
                                     linewidths=0.55, alpha=0.9))
    e = elang[elang["tick"] == t]
    if len(e):
        ax.scatter(e["x"], e["y"], s=90, c=WARNA_ELANG, marker="^", zorder=5)
    fig.savefig(ROOT / keluar, dpi=300)
    plt.close(fig)
    print("snapshot:", keluar, "tick", t, len(b), "burung")


def video(trace, keluar, fps=25, frame_dir="out/frames"):
    burung, elang, ticks = baca(trace)
    fd = ROOT / frame_dir
    fd.mkdir(parents=True, exist_ok=True)
    for f in fd.glob("f*.png"):
        f.unlink()

    fig, ax = kanvas()
    b0 = burung[burung["tick"] == ticks[0]]
    lc = LineCollection(goresan(b0), colors=WARNA_BURUNG, linewidths=0.55, alpha=0.9)
    ax.add_collection(lc)
    e0 = elang[elang["tick"] == ticks[0]]
    titik = ax.scatter(e0["x"] if len(e0) else [], e0["y"] if len(e0) else [],
                       s=90, c=WARNA_ELANG, marker="^", zorder=5)
    ket = ax.text(0.03, 0.03, "", transform=ax.transAxes, color="#1b1b1b",
                  fontsize=9, alpha=0.75, ha="left", va="bottom",
                  family="Helvetica Neue")

    for i, t in enumerate(ticks):
        b = burung[burung["tick"] == t]
        lc.set_segments(goresan(b))
        e = elang[elang["tick"] == t]
        titik.set_offsets(np.c_[e["x"], e["y"]] if len(e) else np.empty((0, 2)))
        ket.set_text(f"murmuration · {len(b)} burung · tick {int(t)}")
        fig.savefig(fd / f"f{i:04d}.png", dpi=200)
        if i % 100 == 0:
            print("frame", i, "/", len(ticks))
    plt.close(fig)

    out = ROOT / keluar
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
        "-i", str(fd / "f%04d.png"), "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
        str(out)], check=True)
    print("video:", keluar)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--trace", default="out/jejak.csv")
    p.add_argument("--video", default=None)
    p.add_argument("--snapshot", default=None)
    p.add_argument("--frames", default="out/frames")
    a = p.parse_args()
    if a.snapshot:
        snapshot(a.trace, a.snapshot)
    if a.video:
        video(a.trace, a.video, frame_dir=a.frames)
