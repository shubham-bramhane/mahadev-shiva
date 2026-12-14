# Har Har Mahadev — Kailash Rudra Engine in Python

A Python creative-coding visualization of **Lord Shiva (Mahadev)** built with Pygame, NumPy, and Pillow — combining a **Holographic Kailash Cyber-Terminal**, **20,000 Sobel stardust particles**, Damru double-vortex assembly, molten Trinetra (Third Eye) ignition, and crackling Trishul lightning.

Created by **[@shubham_bramhane16](https://www.instagram.com/shubham_bramhane16/)**.

---

## Highlights

- **20,000 Cosmic Stardust Particles** extracted from [`mahadev_ref.png`](mahadev_ref.png) using Sobel edge + luminance weighting, with automatic Third Eye centroid detection
- **Holographic Kailash Cyber-Terminal**: Syntax-highlighted live typing launcher with animated progress bars that shatters into glowing vibhuti sparks
- **Damru Double-Vortex & Trinetra Awakening**: Particles spiral into place behind a rotating sacred mandala, followed by expanding Damru shockwave rings, molten Trinetra fire, rising embers, and Trishul lightning bolts
- **2K Reel Studio & Cover Generator** (`reel_export.py`): Exports native `1440x2560` @ `60 FPS` H.264 video with the **Tools Behind This Reel** outro card and grid-safe cover banner

---

## Quick Start

```bash
git clone https://github.com/shubham-bramhane/mahadev-shiva.git
cd mahadev-shiva
pip install pygame-ce numpy pillow
```

### Run Live Interactive Preview

```bash
python mahadev_shiva.py
```

### Export 2K @ 60 FPS MP4 & Cover *(optional)*

Requires `imageio-ffmpeg` (`pip install imageio-ffmpeg`) or `ffmpeg` on `PATH`:

```bash
python reel_export.py --export mahadev_shiva_2k.mp4
python reel_export.py --cover mahadev_cover.png
```

---

## Keyboard Controls

| Key | Action |
| :--- | :--- |
| `Space` | Pause / Resume animation |
| `R` | Restart from the beginning |
| `Esc` / `Q` | Quit window |

---

## Project Files

| File | Description |
| :--- | :--- |
| [`mahadev_shiva.py`](mahadev_shiva.py) | Core Kailash Rudra particle engine, cyber-terminal, and live desktop preview |
| [`reel_export.py`](reel_export.py) | Native `1440x2560` @ `60 FPS` MP4 exporter, outro stack card, and grid cover generator |
| [`mahadev_ref.png`](mahadev_ref.png) | High-contrast cosmic Lord Shiva reference portrait for particle extraction |
