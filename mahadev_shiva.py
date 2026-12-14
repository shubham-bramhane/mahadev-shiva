"""Lord Shiva (Mahadev) — Kailash Rudra Engine & Holographic Cyber-Terminal.

A resolution-independent Python creative-coding visualization built with
Pygame, NumPy, and Pillow. Features an instant 0.9s flash hook, a full-screen
Holographic Kailash Cyber-Terminal that shatters into cosmic vibhuti sparks,
Damru double-vortex particle assembly, Trinetra awakening + Trishul lightning,
and a calm divine typography climax.
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pygame
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DURATION = 18.50
DEFAULT_W = 540
DEFAULT_H = 960
TARGET_FPS = 60
PARTICLE_COUNT = 20000

REF_PATH = Path(__file__).resolve().with_name("mahadev_ref.png")

# Kailash Electric Neelkanth Blue + Molten Rudra Fire palette
BG_COLOR = (3, 4, 10)
TERMINAL_BG = (4, 6, 13)
CYAN = (0, 212, 255)
SKY = (56, 189, 248)
VIOLET = (167, 139, 250)
GOLD = (255, 209, 102)
MOLTEN = (255, 122, 0)
SILVER = (228, 240, 255)
MUTED = (130, 148, 178)

FONT_CONSOLA = r"C:\Windows\Fonts\consola.ttf"
FONT_CONSOLAB = r"C:\Windows\Fonts\consolab.ttf"
FONT_GEORGIA = r"C:\Windows\Fonts\georgia.ttf"
FONT_GEORGIAB = r"C:\Windows\Fonts\georgiab.ttf"
FONT_GEORGIAI = r"C:\Windows\Fonts\georgiai.ttf"
FONT_NIRMALA = r"C:\Windows\Fonts\Nirmala.ttc"


def clamp01(val: float) -> float:
    return 0.0 if val < 0.0 else (1.0 if val > 1.0 else val)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = clamp01((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    u = 1.0 - t
    return 1.0 - u * u * u


def load_pil_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, max(8, int(size)))
    except OSError:
        return ImageFont.load_default()


def make_glow_banner(
    width: int,
    height: int,
    text: str,
    font_path: str,
    font_size: int,
    fill_rgb: tuple[int, int, int],
    glow_rgb: tuple[int, int, int],
    blur_radius: float,
    om_glyph: bool = False,
) -> np.ndarray:
    """Render crisp centered text with Gaussian neon bloom on pure black RGB."""
    base_glow = Image.new("RGB", (width, height), (0, 0, 0))
    draw_g = ImageDraw.Draw(base_glow)
    font = load_pil_font(font_path, font_size)

    if om_glyph:
        om_font = load_pil_font(FONT_NIRMALA, int(font_size * 1.15))
        om_char = "\u0950"
        om_w = om_font.getbbox(om_char)[2] - om_font.getbbox(om_char)[0]
        txt_bbox = font.getbbox(text)
        txt_w = txt_bbox[2] - txt_bbox[0]
        gap = max(8, int(font_size * 0.55))
        total_w = om_w + gap + txt_w + gap + om_w
        x0 = (width - total_w) // 2
        cy = height // 2

        draw_g.text((x0, cy), om_char, font=om_font, fill=glow_rgb, anchor="lm")
        draw_g.text((x0 + om_w + gap, cy), text, font=font, fill=glow_rgb, anchor="lm")
        draw_g.text((x0 + om_w + gap + txt_w + gap, cy), om_char, font=om_font, fill=glow_rgb, anchor="lm")

        blurred = base_glow.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        blurred_double = base_glow.filter(ImageFilter.GaussianBlur(radius=blur_radius * 2.1))
        arr = np.clip(
            np.asarray(blurred, dtype=np.float32) * 1.35 + np.asarray(blurred_double, dtype=np.float32) * 0.85,
            0,
            255,
        ).astype(np.uint8)
        crisp = Image.fromarray(arr, mode="RGB")
        draw_c = ImageDraw.Draw(crisp)
        draw_c.text((x0, cy), om_char, font=om_font, fill=fill_rgb, anchor="lm")
        draw_c.text((x0 + om_w + gap, cy), text, font=font, fill=fill_rgb, anchor="lm")
        draw_c.text((x0 + om_w + gap + txt_w + gap, cy), om_char, font=om_font, fill=fill_rgb, anchor="lm")
        return np.asarray(crisp, dtype=np.uint8)

    cx, cy = width // 2, height // 2
    draw_g.text((cx, cy), text, font=font, fill=glow_rgb, anchor="mm")
    blurred = base_glow.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    blurred_double = base_glow.filter(ImageFilter.GaussianBlur(radius=blur_radius * 2.0))
    arr = np.clip(
        np.asarray(blurred, dtype=np.float32) * 1.35 + np.asarray(blurred_double, dtype=np.float32) * 0.80,
        0,
        255,
    ).astype(np.uint8)
    crisp = Image.fromarray(arr, mode="RGB")
    draw_c = ImageDraw.Draw(crisp)
    draw_c.text((cx, cy), text, font=font, fill=fill_rgb, anchor="mm")
    return np.asarray(crisp, dtype=np.uint8)


def make_radial_flare(size: int, inner_rgb: tuple[int, int, int], outer_rgb: tuple[int, int, int]) -> np.ndarray:
    """Create a smooth additive radial aura sprite as (H, W, 3) float32."""
    half = size / 2.0
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dx = (xx - half + 0.5) / half
    dy = (yy - half + 0.5) / half
    r = np.sqrt(dx * dx + dy * dy)
    core = np.exp(-r * r * 11.0)
    halo = np.exp(-r * r * 3.2) * (1.0 - smoothstep_arr(0.65, 1.0, r))
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    for c in range(3):
        rgb[:, :, c] = np.clip(core * inner_rgb[c] + halo * outer_rgb[c], 0.0, 255.0)
    return rgb


def smoothstep_arr(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def build_sacred_mandala(size: int) -> np.ndarray:
    """Pre-render a sharp dark Kailash sacred geometry mandala ring onto RGB array."""
    img = Image.new("RGB", (size, size), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = size // 2
    r_outer = int(size * 0.44)
    r_mid = int(size * 0.35)
    r_inner = int(size * 0.23)

    # Outer concentric circles
    draw.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), outline=(14, 108, 168), width=2)
    draw.ellipse((cx - r_mid, cy - r_mid, cx + r_mid, cy + r_mid), outline=(72, 54, 150), width=2)
    draw.ellipse((cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner), outline=(22, 130, 185), width=2)

    # 12-petal sacred lotus arcs & spokes
    for k in range(12):
        ang = k * (math.tau / 12.0)
        x1 = cx + math.cos(ang) * r_inner
        y1 = cy + math.sin(ang) * r_inner
        x2 = cx + math.cos(ang) * r_outer
        y2 = cy + math.sin(ang) * r_outer
        draw.line((x1, y1, x2, y2), fill=(18, 86, 138), width=1)

        ang_next = (k + 1) * (math.tau / 12.0)
        xm = cx + math.cos((ang + ang_next) * 0.5) * (r_outer * 0.92)
        ym = cy + math.sin((ang + ang_next) * 0.5) * (r_outer * 0.92)
        draw.line((x1, y1, xm, ym), fill=(35, 118, 178), width=2)
        x1n = cx + math.cos(ang_next) * r_inner
        y1n = cy + math.sin(ang_next) * r_inner
        draw.line((x1n, y1n, xm, ym), fill=(68, 72, 175), width=2)

    # Dual interlocking Shiva-Shakti triangles inside
    for offset in (0.0, math.pi):
        pts = []
        for i in range(3):
            a = offset - math.pi / 2.0 + i * (math.tau / 3.0)
            pts.append((cx + math.cos(a) * r_mid * 0.95, cy + math.sin(a) * r_mid * 0.95))
        draw.polygon(pts, outline=(36, 158, 218), width=2)

    glow = img.filter(ImageFilter.GaussianBlur(radius=max(2.0, size * 0.012)))
    merged = np.clip(np.asarray(img, dtype=np.float32) * 0.85 + np.asarray(glow, dtype=np.float32) * 1.15, 0, 255)
    return merged.astype(np.uint8)


def extract_particles_and_anchor(
    ref_path: Path, width: int, height: int, count: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, tuple[float, float]]:
    """Extract Sobel + luminance particles and detect Third Eye (Trinetra) anchor."""
    with Image.open(ref_path) as raw:
        rgb_img = raw.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)

    img_arr = np.asarray(rgb_img, dtype=np.float32)
    lum = 0.299 * img_arr[:, :, 0] + 0.587 * img_arr[:, :, 1] + 0.114 * img_arr[:, :, 2]

    # Pure NumPy Sobel edge magnitude (no cv2 dependency)
    pad = np.pad(lum, 1, mode="edge")
    gx = (
        -pad[:-2, :-2] + pad[:-2, 2:]
        - 2.0 * pad[1:-1, :-2] + 2.0 * pad[1:-1, 2:]
        - pad[2:, :-2] + pad[2:, 2:]
    )
    gy = (
        -pad[:-2, :-2] - 2.0 * pad[:-2, 1:-1] - pad[:-2, 2:]
        + pad[2:, :-2] + 2.0 * pad[2:, 1:-1] + pad[2:, 2:]
    )
    sobel = np.hypot(gx, gy)
    sobel_norm = sobel / (sobel.max() + 1e-6)
    lum_norm = lum / (lum.max() + 1e-6)

    # Auto-detect Third Eye centroid via warm saffron/gold intensity R - B in forehead zone
    y0, y1 = int(height * 0.28), int(height * 0.48)
    x0, x1 = int(width * 0.40), int(width * 0.60)
    roi = img_arr[y0:y1, x0:x1]
    warmth = np.clip(roi[:, :, 0] - roi[:, :, 2], 0.0, 255.0) * (roi[:, :, 0] / 255.0)
    if warmth.max() > 35.0:
        # Take weighted centroid of top warm core pixels
        thresh = warmth.max() * 0.65
        ys, xs = np.where(warmth >= thresh)
        w_vals = warmth[ys, xs]
        ty = (y0 + float(np.average(ys, weights=w_vals))) / height
        tx = (x0 + float(np.average(xs, weights=w_vals))) / width
    else:
        tx, ty = 0.50, 0.37

    # Sampling score favors razor-sharp rims, Third Eye, Crescent Moon & Trishul
    score = np.power(sobel_norm, 0.85) * 0.68 + np.power(lum_norm, 1.15) * 0.32
    score[lum < 14.0] = 0.0
    total_score = float(score.sum())
    if total_score <= 1e-6:
        raise ValueError("Reference portrait appears empty.")

    rng = np.random.default_rng(108)
    probs = (score / total_score).ravel()
    chosen = rng.choice(probs.size, size=count, replace=True, p=probs)
    py, px = np.divmod(chosen, width)

    px_f = px.astype(np.float32) + rng.uniform(-0.35, 0.35, size=count).astype(np.float32)
    py_f = py.astype(np.float32) + rng.uniform(-0.35, 0.35, size=count).astype(np.float32)
    targets = np.stack([px_f, py_f], axis=1)

    colors = img_arr[py, px].copy()
    # Slightly boost neon saturation so particles sparkle cleanly on dark obsidian
    colors = np.clip(colors * 1.18 + 8.0, 0.0, 255.0).astype(np.uint8)

    # Pre-baked portrait glow layer for razor-sharp core clarity once assembled
    portrait_soft = rgb_img.filter(ImageFilter.GaussianBlur(radius=max(1.2, width * 0.0025)))
    core_arr = np.clip(
        img_arr * 0.72 + np.asarray(portrait_soft, dtype=np.float32) * 0.32,
        0.0,
        255.0,
    ).astype(np.uint8)

    # Smooth interior silhouette mask (1.0 inside Mahadev's figure, 0.0 outside) so background mandala sits behind Him
    sil_raw = Image.fromarray(np.clip(lum * 3.0, 0, 255).astype(np.uint8), mode="L")
    sil_blur = sil_raw.filter(ImageFilter.GaussianBlur(radius=max(3.0, width * 0.012)))
    sil_mask = np.clip(np.asarray(sil_blur, dtype=np.float32) / 140.0, 0.0, 1.0)

    return targets, colors, core_arr, sil_mask, (tx, ty)


class MahadevEngine:
    """High-FPS Kailash Rudra particle, shader-like glow, and terminal engine."""

    def __init__(self, width: int = DEFAULT_W, height: int = DEFAULT_H, ref_path: Path = REF_PATH) -> None:
        self.w = int(width)
        self.h = int(height)
        self.scale = self.w / 540.0
        self.ref_path = ref_path

        self.targets, self.colors, self.portrait_core, self.sil_mask, self.trinetra_norm = extract_particles_and_anchor(
            ref_path, self.w, self.h, PARTICLE_COUNT
        )
        self.core_u16 = self.portrait_core.astype(np.uint16)
        self.colors_f32 = self.colors.astype(np.float32)
        self.tx = self.trinetra_norm[0] * self.w
        self.ty = self.trinetra_norm[1] * self.h
        self.trishul_x = self.w * 0.21
        self.trishul_y = self.h * 0.42

        print(f"Detected Trinetra anchor (normalized): ({self.trinetra_norm[0]:.4f}, {self.trinetra_norm[1]:.4f})")

        self._init_particle_physics()
        self._init_environment_assets()
        self._init_terminal_data()
        self._init_typography_caches()

        # Reusable NumPy frame buffers (zero per-frame large allocations)
        self.rgb_buf = np.zeros((self.w, self.h, 3), dtype=np.uint8)
        self.canvas_u16 = np.zeros((self.h, self.w, 3), dtype=np.uint16)
        self.flat_len = self.w * self.h

    def _init_particle_physics(self) -> None:
        rng = np.random.default_rng(777)
        cx, cy = self.w * 0.50, self.h * 0.47
        dx = self.targets[:, 0] - cx
        dy = self.targets[:, 1] - cy
        self.target_rad = np.hypot(dx, dy)
        self.target_ang = np.arctan2(dy, dx)

        self.spin_dir = rng.choice([-1.0, 1.0], size=PARTICLE_COUNT).astype(np.float32)
        self.orbit_rad = self.target_rad + rng.uniform(0.18 * self.w, 0.72 * self.w, size=PARTICLE_COUNT).astype(np.float32)
        self.orbit_ang = self.target_ang + rng.uniform(-math.pi, math.pi, size=PARTICLE_COUNT).astype(np.float32)
        self.phase = rng.uniform(0.0, math.tau, size=PARTICLE_COUNT).astype(np.float32)
        self.assemble_delay = rng.uniform(0.0, 0.34, size=PARTICLE_COUNT).astype(np.float32)
        self.spark_mask = rng.random(PARTICLE_COUNT) < 0.22

        # Code-to-Vibhuti shatter sparks (launch outward from cyber-terminal lines)
        n_shatter = 560
        self.shatter_x0 = rng.uniform(0.10 * self.w, 0.90 * self.w, size=n_shatter).astype(np.float32)
        self.shatter_y0 = rng.uniform(0.18 * self.h, 0.82 * self.h, size=n_shatter).astype(np.float32)
        ang_s = np.arctan2(self.shatter_y0 - cy, self.shatter_x0 - cx) + rng.uniform(-0.35, 0.35, size=n_shatter)
        spd_s = rng.uniform(0.28 * self.w, 0.92 * self.w, size=n_shatter).astype(np.float32)
        self.shatter_vx = (np.cos(ang_s) * spd_s).astype(np.float32)
        self.shatter_vy = (np.sin(ang_s) * spd_s).astype(np.float32)
        self.shatter_col = np.where(
            rng.random((n_shatter, 1)) < 0.72,
            np.array([CYAN], dtype=np.uint8),
            np.array([GOLD], dtype=np.uint8),
        )

        # Drifting Himalayan vibhuti snow/ash motes
        n_vibhuti = 110
        self.vib_x0 = rng.uniform(0.0, float(self.w), size=n_vibhuti).astype(np.float32)
        self.vib_y0 = rng.uniform(0.0, float(self.h), size=n_vibhuti).astype(np.float32)
        self.vib_vx = rng.uniform(-16.0, 16.0, size=n_vibhuti).astype(np.float32) * self.scale
        self.vib_vy = rng.uniform(10.0, 28.0, size=n_vibhuti).astype(np.float32) * self.scale
        self.vib_bright = rng.uniform(0.45, 1.0, size=n_vibhuti).astype(np.float32)

        # Rising molten Rudra fire embers (from bottom during Trinetra awakening)
        n_embers = 95
        self.emb_x0 = rng.uniform(0.08 * self.w, 0.92 * self.w, size=n_embers).astype(np.float32)
        self.emb_y0 = rng.uniform(0.55 * self.h, 1.08 * self.h, size=n_embers).astype(np.float32)
        self.emb_vy = rng.uniform(42.0, 96.0, size=n_embers).astype(np.float32) * self.scale
        self.emb_sway = rng.uniform(8.0, 24.0, size=n_embers).astype(np.float32) * self.scale
        self.emb_phase = rng.uniform(0.0, math.tau, size=n_embers).astype(np.float32)

    def _init_environment_assets(self) -> None:
        mandala_sz = int(self.w * 0.92)
        mandala_rgb = build_sacred_mandala(mandala_sz)
        self.mandala_surf = pygame.surfarray.make_surface(np.transpose(mandala_rgb, (1, 0, 2)))

        flare_sz = max(96, int(self.w * 0.42))
        self.trinetra_flare = make_radial_flare(flare_sz, (255, 200, 105), MOLTEN)
        self.cyan_flare = make_radial_flare(int(self.w * 0.56), (170, 245, 255), (0, 120, 220))

        # Subtle static ambient deep-space star backdrop (H, W, 3) uint8
        rng = np.random.default_rng(303)
        bg = np.zeros((self.h, self.w, 3), dtype=np.float32)
        bg[:, :, 0] = BG_COLOR[0]
        bg[:, :, 1] = BG_COLOR[1]
        bg[:, :, 2] = BG_COLOR[2]

        # Vertical Neelkanth nebula vignette centered slightly behind Mahadev
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        nx = (xx - self.w * 0.50) / (self.w * 0.52)
        ny = (yy - self.h * 0.46) / (self.h * 0.40)
        radial = np.exp(-(nx * nx + ny * ny) * 1.45)
        bg[:, :, 0] += radial * 6.0
        bg[:, :, 1] += radial * 18.0
        bg[:, :, 2] += radial * 36.0

        n_stars = 140
        sx = rng.integers(0, self.w, size=n_stars)
        sy = rng.integers(0, self.h, size=n_stars)
        sb = rng.uniform(45.0, 155.0, size=n_stars)
        bg[sy, sx, 0] += sb * 0.55
        bg[sy, sx, 1] += sb * 0.80
        bg[sy, sx, 2] += sb
        self.bg_base = np.clip(bg, 0, 255).astype(np.uint8)

    def _init_terminal_data(self) -> None:
        self.font_hud = pygame.font.Font(FONT_CONSOLAB, max(10, int(13 * self.scale)))
        self.font_code = pygame.font.Font(FONT_CONSOLA, max(11, int(13.5 * self.scale)))
        self.font_code_bold = pygame.font.Font(FONT_CONSOLAB, max(11, int(13.5 * self.scale)))
        self.font_stat = pygame.font.Font(FONT_CONSOLAB, max(10, int(12 * self.scale)))

        # Syntax-highlighted token segments: list of (text, color) tuples per line
        self.code_lines: list[list[tuple[str, tuple[int, int, int]]]] = [
            [("> ", GOLD), ("python ", SILVER), ("mahadev_shiva.py ", CYAN), ("--freq 108Hz", VIOLET)],
            [("", SILVER)],
            [("from ", VIOLET), ("kailash ", SILVER), ("import ", VIOLET), ("Trinetra, Damru, Trishul", CYAN)],
            [("import ", VIOLET), ("cosmic_vibhuti ", SILVER), ("as ", VIOLET), ("kv", CYAN)],
            [("", SILVER)],
            [("def ", VIOLET), ("awaken_mahadev", SKY), ("(particles=", SILVER), ("20000", GOLD), ("):", SILVER)],
            [("    shiva = kv.sculpt(", SILVER), ('"mahadev_ref.png"', GOLD), (", n=particles)", SILVER)],
            [("    trishul.charge(color=", SILVER), ('"#00D4FF"', CYAN), (", volts=", SILVER), ("10800", GOLD), (")", SILVER)],
            [("    trinetra.ignite(temp=", SILVER), ('"molten_fire"', MOLTEN), (")", SILVER)],
            [("    damru.shockwave(bpm=", SILVER), ("108", GOLD), (", aura=", SILVER), ("True", VIOLET), (")", SILVER)],
            [("    ", SILVER), ("return ", VIOLET), ('"HAR HAR MAHADEV"', GOLD)],
            [("", SILVER)],
            [("> ", GOLD), ("awaken_mahadev()", SKY), ("  # Executing core...", MUTED)],
        ]
        self.total_code_chars = sum(sum(len(seg[0]) for seg in line) for line in self.code_lines)

        self.progress_tasks = [
            ("Loading Kailash Vibhuti", 2.15, 2.75, CYAN),
            ("Igniting Trinetra Core ", 2.55, 3.15, GOLD),
            ("Syncing Trishul Energy ", 2.90, 3.45, VIOLET),
        ]

    def _init_typography_caches(self) -> None:
        ban_h = max(64, int(self.h * 0.10))
        self.hook_banner = make_glow_banner(
            self.w,
            ban_h,
            "HAR HAR MAHADEV",
            FONT_GEORGIAB,
            int(28 * self.scale),
            (255, 238, 195),
            MOLTEN,
            max(3.5, 4.5 * self.scale),
        )
        self.top_mantra_banner = make_glow_banner(
            self.w,
            ban_h,
            "OM NAMAH SHIVAYA",
            FONT_GEORGIAB,
            int(23 * self.scale),
            (225, 248, 255),
            CYAN,
            max(3.0, 4.0 * self.scale),
            om_glyph=True,
        )
        self.quote_1_banner = make_glow_banner(
            self.w,
            ban_h,
            "When the world goes quiet...",
            FONT_GEORGIAI,
            int(22 * self.scale),
            (220, 232, 250),
            SKY,
            max(2.5, 3.2 * self.scale),
        )
        self.quote_2_banner = make_glow_banner(
            self.w,
            ban_h,
            "Mahadev takes control.",
            FONT_GEORGIAI,
            int(23 * self.scale),
            (255, 242, 215),
            (180, 120, 255),
            max(2.5, 3.4 * self.scale),
        )
        self.final_sub_banner = make_glow_banner(
            self.w,
            ban_h,
            "HAR HAR MAHADEV",
            FONT_GEORGIAB,
            int(25 * self.scale),
            (255, 230, 170),
            MOLTEN,
            max(3.2, 4.2 * self.scale),
        )

    def _blend_additive_region(
        self,
        canvas: np.ndarray,
        overlay: np.ndarray,
        top_y: int,
        left_x: int,
        alpha: float,
        occlude_factor: float = 0.0,
    ) -> None:
        if alpha <= 0.01:
            return
        oh, ow, _ = overlay.shape
        x0 = max(0, left_x)
        y0 = max(0, top_y)
        x1 = min(self.w, left_x + ow)
        y1 = min(self.h, top_y + oh)
        if x1 <= x0 or y1 <= y0:
            return
        ox0 = x0 - left_x
        oy0 = y0 - top_y
        ox1 = ox0 + (x1 - x0)
        oy1 = oy0 + (y1 - y0)

        src_slice = overlay[oy0:oy1, ox0:ox1].astype(np.float32) * alpha
        if occlude_factor > 0.0:
            sil_slice = self.sil_mask[y0:y1, x0:x1, None]
            src_slice *= 1.0 - occlude_factor * sil_slice
        canvas[y0:y1, x0:x1] += src_slice.astype(np.uint16)

    def _splat_points(self, flat_idx: np.ndarray, colors_u8: np.ndarray) -> None:
        """Fast vectorized additive scatter via C-level np.bincount (2x2 glow at 2K+)."""
        if flat_idx.size == 0:
            return
        if self.scale >= 2.0:
            # Clamp away from right/bottom edge so +1 / +w never wraps rows
            safe = (flat_idx % self.w < self.w - 1) & (flat_idx < self.flat_len - self.w)
            fi = flat_idx[safe]
            col = colors_u8[safe]
            soft = col // 2
            diag = col // 3
            all_idx = np.concatenate([fi, fi + 1, fi + self.w, fi + self.w + 1])
            all_col = np.concatenate([col, soft, soft, diag], axis=0)
        else:
            all_idx = flat_idx
            all_col = colors_u8

        for c in range(3):
            sums = np.bincount(all_idx, weights=all_col[:, c], minlength=self.flat_len)
            self.canvas_u16[:, :, c] += sums.reshape(self.h, self.w).astype(np.uint16)

    def _draw_lightning_bolts(self, surf: pygame.Surface, t: float, intensity: float) -> None:
        if intensity <= 0.02:
            return
        # Deterministic seed stepped every 90ms for crisp crackling bolts
        bucket = int(t / 0.09)
        rng = np.random.default_rng(900 + bucket)
        bolt_origins = [
            (self.trishul_x, self.trishul_y - 0.06 * self.h),
            (self.trishul_x + 0.04 * self.w, self.trishul_y + 0.04 * self.h),
            (self.w * 0.77, self.h * 0.44),
        ]
        for idx, (sx, sy) in enumerate(bolt_origins):
            if rng.random() > 0.78 and idx > 0:
                continue
            pts = [(int(sx), int(sy))]
            ang = rng.uniform(-math.pi, math.pi)
            step_len = self.w * 0.032
            cx, cy = sx, sy
            for seg in range(7):
                ang += rng.uniform(-0.85, 0.85)
                cx += math.cos(ang) * step_len
                cy += math.sin(ang) * step_len
                pts.append((int(cx), int(cy)))
                if seg == 3 and rng.random() < 0.65:
                    # Short fork branch
                    bx = cx + math.cos(ang + 0.75) * step_len * 1.4
                    by = cy + math.sin(ang + 0.75) * step_len * 1.4
                    pygame.draw.line(surf, (40, 175, 240), (int(cx), int(cy)), (int(bx), int(by)), max(1, int(2 * self.scale)))
            outer_col = (int(0), int(165 * intensity), int(235 * intensity))
            core_col = (int(215 * intensity), int(248 * intensity), int(255 * intensity))
            pygame.draw.lines(surf, outer_col, False, pts, max(2, int(3.5 * self.scale)))
            pygame.draw.lines(surf, core_col, False, pts, max(1, int(1.3 * self.scale)))

    def _draw_damru_ring(self, surf: pygame.Surface, cx: float, cy: float, radius: float, alpha: float, color: tuple[int, int, int]) -> None:
        if alpha <= 0.02 or radius <= 4.0:
            return
        col = tuple(int(c * alpha) for c in color)
        soft = tuple(int(c * alpha * 0.45) for c in color)
        w1 = max(2, int(3.5 * self.scale))
        w2 = max(1, int(1.5 * self.scale))
        pygame.draw.circle(surf, soft, (int(cx), int(cy)), int(radius), w1 + 2)
        pygame.draw.circle(surf, col, (int(cx), int(cy)), int(radius), w2)

    def _render_terminal_scene(self, surf: pygame.Surface, t: float) -> None:
        """Render the full-screen Holographic Kailash Cyber-Terminal (0.90s - 3.90s)."""
        surf.fill(TERMINAL_BG)

        # Subtle rotating sacred mandala behind terminal
        rot_angle = (t - 0.90) * 14.0
        rotated = pygame.transform.rotate(self.mandala_surf, rot_angle)
        rw, rh = rotated.get_size()
        mandala_arr = pygame.surfarray.array3d(rotated)
        # Scale down brightness to 16% so code remains hyper-legible
        dim_mandala = (mandala_arr.astype(np.float32) * 0.16).astype(np.uint8)
        dim_surf = pygame.surfarray.make_surface(dim_mandala)
        surf.blit(dim_surf, ((self.w - rw) // 2, (self.h - rh) // 2), special_flags=pygame.BLEND_RGB_ADD)

        # Terminal fade/shatter envelope
        shatter_p = smoothstep(3.55, 4.05, t)
        ui_fade = (1.0 - shatter_p) * smoothstep(0.88, 1.12, t)
        if ui_fade <= 0.01:
            return

        # Sleek Cybernetic HUD Corner Brackets (safe inset)
        mx = int(self.w * 0.055)
        top_y = int(self.h * 0.095)
        bot_y = int(self.h * 0.885)
        b_len = int(self.w * 0.055)
        bracket_col = tuple(int(c * ui_fade * 0.72) for c in CYAN)
        bw = max(1, int(2 * self.scale))
        corners = [
            ((mx, top_y), (mx + b_len, top_y), (mx, top_y + b_len)),
            ((self.w - mx, top_y), (self.w - mx - b_len, top_y), (self.w - mx, top_y + b_len)),
            ((mx, bot_y), (mx + b_len, bot_y), (mx, bot_y - b_len)),
            ((self.w - mx, bot_y), (self.w - mx - b_len, bot_y), (self.w - mx, bot_y - b_len)),
        ]
        for p0, p1, p2 in corners:
            pygame.draw.line(surf, bracket_col, p0, p1, bw)
            pygame.draw.line(surf, bracket_col, p0, p2, bw)

        # Inner Glass Frame border
        pad_x = int(self.w * 0.075)
        frame_rect = pygame.Rect(pad_x, int(self.h * 0.118), self.w - 2 * pad_x, int(self.h * 0.735))
        pygame.draw.rect(surf, (10, 16, 30), frame_rect, border_radius=max(8, int(12 * self.scale)))
        border_w = max(1, int(round(1.2 * self.scale)))
        pygame.draw.rect(surf, tuple(int(c * 0.35 * ui_fade) for c in SKY), frame_rect, width=border_w, border_radius=max(8, int(12 * self.scale)))

        # Top HUD Bar
        hud_y = int(self.h * 0.138)
        hud_lbl = self.font_hud.render("SHIVA_ENGINE v3.0 // KAILASH_CORE", True, tuple(int(c * ui_fade) for c in CYAN))
        surf.blit(hud_lbl, (pad_x + int(16 * self.scale), hud_y))

        pulse = 0.65 + 0.35 * math.sin(t * 7.5)
        pill_col = (int(20 * ui_fade), int(185 * ui_fade * pulse), int(145 * ui_fade * pulse))
        pill_lbl = self.font_hud.render("[LIVE]", True, pill_col)
        surf.blit(pill_lbl, (frame_rect.right - pill_lbl.get_width() - int(16 * self.scale), hud_y))

        div_y = hud_y + int(28 * self.scale)
        pygame.draw.line(
            surf,
            tuple(int(c * 0.32 * ui_fade) for c in VIOLET),
            (frame_rect.left + int(14 * self.scale), div_y),
            (frame_rect.right - int(14 * self.scale), div_y),
            max(1, int(round(self.scale))),
        )

        # Typing syntax-highlighted code lines
        type_frac = ease_out_cubic(clamp01((t - 1.00) / 1.45))
        chars_allowed = int(type_frac * self.total_code_chars)
        chars_used = 0

        code_x = frame_rect.left + int(18 * self.scale)
        code_y = div_y + int(22 * self.scale)
        line_step = int(28 * self.scale)

        for idx, segments in enumerate(self.code_lines):
            # Subtle radial shatter displacement during 3.55s - 4.05s
            shift_x = ((idx % 2) * 2 - 1) * shatter_p * self.w * 0.12
            shift_y = (idx - 6) * shatter_p * self.h * 0.025
            cur_x = int(code_x + shift_x)
            cur_y = int(code_y + idx * line_step + shift_y)

            line_drawn = False
            for seg_text, seg_col in segments:
                if chars_used >= chars_allowed:
                    break
                take = min(len(seg_text), chars_allowed - chars_used)
                chars_used += take
                if take > 0:
                    piece = seg_text[:take]
                    col = tuple(int(c * ui_fade) for c in seg_col)
                    surf_seg = self.font_code.render(piece, True, col)
                    surf.blit(surf_seg, (cur_x, cur_y))
                    cur_x += surf_seg.get_width()
                    line_drawn = True

            if chars_used >= chars_allowed and (line_drawn or idx == 0) and shatter_p < 0.25:
                # Blinking cyber cursor
                if int(t * 6.0) % 2 == 0:
                    pygame.draw.rect(
                        surf,
                        tuple(int(c * ui_fade) for c in GOLD),
                        (cur_x + int(3 * self.scale), cur_y + int(2 * self.scale), max(5, int(7 * self.scale)), int(15 * self.scale)),
                    )
                break

        # Animated Execution Progress Bars (bottom half of glass frame)
        bar_top = code_y + len(self.code_lines) * line_step + int(28 * self.scale)
        bar_w = frame_rect.width - int(36 * self.scale)
        bar_h = max(7, int(9 * self.scale))
        for b_idx, (label, t_start, t_end, bar_col) in enumerate(self.progress_tasks):
            if t < t_start - 0.10:
                continue
            by = bar_top + b_idx * int(48 * self.scale)
            prog = ease_out_cubic(clamp01((t - t_start) / (t_end - t_start)))
            pct = int(prog * 100)
            status = " [OK]" if prog >= 0.99 else f" {pct:3d}%"
            lbl_col = tuple(int(c * ui_fade) for c in SILVER)
            st_col = tuple(int(c * ui_fade) for c in (GOLD if prog >= 0.99 else bar_col))

            t_lbl = self.font_stat.render(label, True, lbl_col)
            t_st = self.font_stat.render(status, True, st_col)
            surf.blit(t_lbl, (code_x, by))
            surf.blit(t_st, (frame_rect.right - int(18 * self.scale) - t_st.get_width(), by))

            track_y = by + int(20 * self.scale)
            pygame.draw.rect(surf, (18, 28, 48), (code_x, track_y, bar_w, bar_h), border_radius=4)
            fill_w = max(2, int(bar_w * prog))
            pygame.draw.rect(surf, tuple(int(c * ui_fade) for c in bar_col), (code_x, track_y, fill_w, bar_h), border_radius=4)

        # Bottom Telemetry Bar
        tel_y = frame_rect.bottom - int(30 * self.scale)
        tel_txt = "PARTICLES: 20,000  |  FREQ: 108Hz  |  FPS: 60"
        tel_surf = self.font_stat.render(tel_txt, True, tuple(int(c * ui_fade * 0.85) for c in MUTED))
        surf.blit(tel_surf, ((self.w - tel_surf.get_width()) // 2, tel_y))

    def _render_cosmic_scene(self, surf: pygame.Surface, t: float) -> None:
        """Render Flash Hook, Vibhuti Vortex Assembly, Trinetra Ignition & Climax."""
        np.copyto(self.canvas_u16, self.bg_base)

        # Subtle rotating sacred mandala behind Mahadev (masked cleanly behind silhouette)
        if t < 0.95:
            mandala_vis = 0.44 * (1.0 - smoothstep(0.65, 0.95, t))
        else:
            mandala_vis = 0.44 * smoothstep(4.0, 5.4, t)
        if mandala_vis > 0.01:
            rot = pygame.transform.rotate(self.mandala_surf, t * 9.0)
            rw, rh = rot.get_size()
            m_arr_hw = np.transpose(pygame.surfarray.pixels3d(rot), (1, 0, 2))
            occlude = 0.88 if t < 0.95 else 0.88 * smoothstep(5.0, 7.2, t)
            self._blend_additive_region(
                self.canvas_u16,
                m_arr_hw,
                int(self.h * 0.44 - rh // 2),
                int(self.w * 0.50 - rw // 2),
                mandala_vis,
                occlude_factor=occlude,
            )

        # Portrait Core Illumination: instant peak in Hook (0.0-0.9s), then crisp reveal after assembly (5.8s+)
        if t < 0.92:
            core_alpha = 0.88 * (1.0 - smoothstep(0.62, 0.92, t))
        else:
            core_alpha = 0.90 * smoothstep(5.55, 7.65, t)
        if core_alpha > 0.01:
            a_int = int(core_alpha * 256.0)
            self.canvas_u16 += (self.core_u16 * a_int) >> 8

        # Vectorized Particle Positions + Single Batched Splat
        splat_indices: list[np.ndarray] = []
        splat_colors: list[np.ndarray] = []

        if t < 0.92:
            jitter = math.sin(t * 26.0) * 1.1 * self.scale
            px = self.targets[:, 0] + np.cos(self.phase + t * 8.0) * jitter
            py = self.targets[:, 1] + np.sin(self.phase + t * 8.0) * jitter
            p_alpha = 1.0 - smoothstep(0.65, 0.92, t)
        else:
            raw_u = clamp01((t - 3.85) / 3.55)
            u_p = np.clip((raw_u - self.assemble_delay * 0.55) / (1.0 - self.assemble_delay * 0.55 + 1e-5), 0.0, 1.0)
            inv_u = 1.0 - u_p
            eased = 1.0 - inv_u * inv_u * inv_u

            swirl = (1.0 - eased) * self.spin_dir * 4.8 + self.orbit_ang * (1.0 - eased) + self.target_ang * eased
            rad = self.orbit_rad * (1.0 - eased) + self.target_rad * eased
            cx, cy = self.w * 0.50, self.h * 0.47
            vortex_x = cx + np.cos(swirl) * rad
            vortex_y = cy + np.sin(swirl) * rad

            snap = smoothstep(5.40, 7.40, t)
            px = vortex_x * (1.0 - snap) + self.targets[:, 0] * snap
            py = vortex_y * (1.0 - snap) + self.targets[:, 1] * snap

            breathe = (0.8 + 0.5 * math.sin(t * 2.6)) * self.scale * snap
            px += np.cos(self.phase + t * 2.2) * breathe * self.spark_mask
            py += np.sin(self.phase + t * 2.2) * breathe * self.spark_mask
            p_alpha = smoothstep(3.65, 4.10, t)

        if p_alpha > 0.01:
            ix = np.rint(px).astype(np.int32)
            iy = np.rint(py).astype(np.int32)
            valid = (ix >= 0) & (ix < self.w) & (iy >= 0) & (iy < self.h)
            splat_indices.append(iy[valid] * self.w + ix[valid])
            splat_colors.append((self.colors_f32[valid] * p_alpha).astype(np.uint8))

        # Code-to-Vibhuti Shatter Sparks (3.55s - 4.75s)
        if 3.55 <= t <= 4.75:
            dt_s = t - 3.55
            s_fade = (1.0 - smoothstep(4.20, 4.75, t)) * smoothstep(3.55, 3.68, t)
            sx = np.rint(self.shatter_x0 + self.shatter_vx * dt_s).astype(np.int32)
            sy = np.rint(self.shatter_y0 + self.shatter_vy * dt_s).astype(np.int32)
            s_ok = (sx >= 1) & (sx < self.w - 1) & (sy >= 1) & (sy < self.h - 1)
            f_s = sy[s_ok] * self.w + sx[s_ok]
            sc = (self.shatter_col[s_ok].astype(np.float32) * s_fade).astype(np.uint8)
            splat_indices.extend([f_s, f_s + self.w, f_s + 1])
            splat_colors.extend([sc, sc // 2, sc // 2])

        # Drifting Himalayan Vibhuti Snow / Ash Motes (t >= 4.0s)
        if t >= 4.0:
            vib_fade = smoothstep(4.0, 5.2, t)
            vx_m = np.mod(self.vib_x0 + self.vib_vx * (t - 4.0) + np.sin(t * 1.4 + self.vib_y0 * 0.02) * 14.0 * self.scale, self.w).astype(np.int32)
            vy_m = np.mod(self.vib_y0 + self.vib_vy * (t - 4.0), self.h).astype(np.int32)
            splat_indices.append(vy_m * self.w + vx_m)
            splat_colors.append(
                np.stack(
                    [
                        (175.0 * self.vib_bright * vib_fade).astype(np.uint8),
                        (225.0 * self.vib_bright * vib_fade).astype(np.uint8),
                        (255.0 * self.vib_bright * vib_fade).astype(np.uint8),
                    ],
                    axis=1,
                )
            )

        # Rising Molten Fire Embers during Trinetra Awakening & Climax (8.2s+)
        if t >= 8.2:
            emb_fade = smoothstep(8.2, 9.2, t) * (1.0 - 0.35 * smoothstep(14.0, 17.5, t))
            dt_e = t - 8.2
            ex = np.rint(self.emb_x0 + np.sin(dt_e * 2.2 + self.emb_phase) * self.emb_sway).astype(np.int32)
            ey = np.rint(self.h - np.mod(self.h - self.emb_y0 + self.emb_vy * dt_e, self.h * 1.1)).astype(np.int32)
            e_ok = (ex >= 1) & (ex < self.w - 1) & (ey >= 1) & (ey < self.h - 1)
            f_e = ey[e_ok] * self.w + ex[e_ok]
            ecol = np.broadcast_to(
                np.array([[int(255 * emb_fade), int(145 * emb_fade), int(35 * emb_fade)]], dtype=np.uint8),
                (f_e.size, 3),
            )
            splat_indices.extend([f_e, f_e - self.w])
            splat_colors.extend([ecol, ecol // 2])

        if splat_indices:
            self._splat_points(np.concatenate(splat_indices), np.concatenate(splat_colors, axis=0))

        # Trinetra (Third Eye) Molten Flare (refined so Tripundra lines stay crisp inside the fire glow)
        if t < 0.90:
            trinetra_power = 0.68 * (1.0 - smoothstep(0.60, 0.90, t))
        else:
            trinetra_power = smoothstep(8.25, 9.10, t) * (0.72 - 0.28 * smoothstep(13.0, 15.0, t))
            trinetra_power *= 0.88 + 0.16 * math.sin(t * 5.2)

        if trinetra_power > 0.02:
            fh, fw, _ = self.trinetra_flare.shape
            self._blend_additive_region(
                self.canvas_u16,
                self.trinetra_flare,
                int(self.ty - fh // 2),
                int(self.tx - fw // 2),
                trinetra_power,
            )

        # Trishul Electric Cyan Glow Pulse
        trishul_power = 0.0
        if t < 0.90:
            trishul_power = 0.40 * (1.0 - smoothstep(0.60, 0.90, t))
        elif t >= 8.20:
            trishul_power = 0.48 * smoothstep(8.20, 9.20, t) * (0.75 + 0.25 * math.sin(t * 6.5))
        if trishul_power > 0.02:
            ch, cw, _ = self.cyan_flare.shape
            self._blend_additive_region(
                self.canvas_u16,
                self.cyan_flare,
                int(self.trishul_y - ch // 2),
                int(self.trishul_x - cw // 2),
                trishul_power,
            )

        # Safe-Zone Typography Banners (pre-baked RGB glow overlays)
        if t < 0.90:
            h_alpha = 1.0 - smoothstep(0.62, 0.90, t)
            self._blend_additive_region(self.canvas_u16, self.hook_banner, int(self.h * 0.81), 0, h_alpha)

        if t >= 12.60:
            top_a = smoothstep(12.60, 13.50, t)
            self._blend_additive_region(self.canvas_u16, self.top_mantra_banner, int(self.h * 0.055), 0, top_a)

        if 12.90 <= t <= 15.65:
            q1_a = smoothstep(12.90, 13.55, t) * (1.0 - smoothstep(15.05, 15.65, t))
            self._blend_additive_region(self.canvas_u16, self.quote_1_banner, int(self.h * 0.80), 0, q1_a)

        if t >= 15.15:
            q2_a = smoothstep(15.15, 15.85, t)
            sub_a = smoothstep(15.75, 16.45, t)
            self._blend_additive_region(self.canvas_u16, self.quote_2_banner, int(self.h * 0.785), 0, q2_a)
            self._blend_additive_region(self.canvas_u16, self.final_sub_banner, int(self.h * 0.848), 0, sub_a)

        # Clamp once at end and blit directly to Pygame RGB surface
        np.minimum(self.canvas_u16, 255, out=self.canvas_u16)
        np.copyto(self.rgb_buf, np.transpose(self.canvas_u16.astype(np.uint8), (1, 0, 2)))
        pygame.surfarray.blit_array(surf, self.rgb_buf)

        # Overlay sharp Damru Shockwave Rings & Kailash Lightning Bolts
        if t < 0.85:
            p_ring = clamp01(t / 0.80)
            self._draw_damru_ring(surf, self.tx, self.ty, p_ring * self.w * 0.85, (1.0 - p_ring) * 0.9, CYAN)

        if 3.55 <= t <= 4.35:
            p_shat = clamp01((t - 3.55) / 0.75)
            self._draw_damru_ring(surf, self.w * 0.5, self.h * 0.5, p_shat * self.w * 0.95, (1.0 - p_shat) * 0.95, GOLD)

        if 8.25 <= t <= 12.80:
            for ring_idx, t_ring in enumerate((8.30, 9.60, 11.00)):
                if t_ring <= t <= t_ring + 1.45:
                    pr = clamp01((t - t_ring) / 1.45)
                    col = MOLTEN if ring_idx % 2 == 0 else CYAN
                    self._draw_damru_ring(surf, self.tx, self.ty, pr * self.w * 1.05, (1.0 - pr) * 0.95, col)

        if 8.40 <= t <= 13.30:
            l_power = smoothstep(8.40, 8.90, t) * (1.0 - smoothstep(12.40, 13.30, t))
            self._draw_lightning_bolts(surf, t, l_power)

    def render_frame(self, surf: pygame.Surface, t: float) -> None:
        """Render a single timeline frame at timestamp t (in seconds)."""
        t = t % DURATION
        if 0.90 <= t < 3.60:
            self._render_terminal_scene(surf, t)
        elif 3.60 <= t < 4.05:
            # Blend shatter terminal fade seamlessly with swirling cosmic vortex
            self._render_cosmic_scene(surf, t)
            term_copy = pygame.Surface((self.w, self.h))
            self._render_terminal_scene(term_copy, t)
            surf.blit(term_copy, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        else:
            self._render_cosmic_scene(surf, t)


def run_snapshots(out_dir: Path) -> None:
    """Render 5 keyframe PNGs + horizontal contact sheet in headless mode."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_mode((1, 1))

    out_dir.mkdir(parents=True, exist_ok=True)
    engine = MahadevEngine(DEFAULT_W, DEFAULT_H, REF_PATH)
    surf = pygame.Surface((DEFAULT_W, DEFAULT_H))

    timestamps = [0.40, 2.75, 6.80, 10.20, 16.80]
    thumbs: list[Image.Image] = []
    timings_ms: list[float] = []

    for ts in timestamps:
        t0 = time.perf_counter()
        engine.render_frame(surf, ts)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        timings_ms.append(elapsed_ms)

        out_file = out_dir / f"frame_{ts:.2f}s.png"
        pygame.image.save(surf, str(out_file))
        with Image.open(out_file) as im:
            thumbs.append(im.convert("RGB").resize((270, 480), Image.Resampling.LANCZOS))
        print(f"Snapshot t={ts:5.2f}s -> {out_file.name} ({elapsed_ms:.2f} ms)")

    sheet = Image.new("RGB", (270 * len(thumbs), 480), (0, 0, 0))
    for i, th in enumerate(thumbs):
        sheet.paste(th, (i * 270, 0))
    sheet_path = out_dir / "contact_sheet.png"
    sheet.save(sheet_path, "PNG")
    print(f"Contact sheet saved: {sheet_path}")
    print(f"Avg frame render: {sum(timings_ms) / len(timings_ms):.2f} ms (max {max(timings_ms):.2f} ms)")
    pygame.quit()


def run_preview() -> None:
    """Launch live interactive desktop preview window centered on screen."""
    os.environ["SDL_VIDEO_CENTERED"] = "1"
    pygame.init()
    pygame.display.set_caption("Mahadev — Kailash Rudra Engine (R: Replay | Space: Pause | Esc: Quit)")
    screen = pygame.display.set_mode((DEFAULT_W, DEFAULT_H))
    engine = MahadevEngine(DEFAULT_W, DEFAULT_H, REF_PATH)
    clock = pygame.time.Clock()

    elapsed = 0.0
    paused = False
    running = True

    while running:
        dt = clock.tick(TARGET_FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    elapsed = 0.0
                    paused = False

        if not paused:
            elapsed = (elapsed + dt) % DURATION

        engine.render_frame(screen, elapsed)
        pygame.display.flip()

    pygame.quit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Mahadev Kailash Rudra Engine")
    parser.add_argument("--snapshot", type=Path, default=None, help="Render keyframe snapshots to directory and exit.")
    args = parser.parse_args()

    if args.snapshot is not None:
        run_snapshots(args.snapshot)
    else:
        run_preview()


if __name__ == "__main__":
    main()
