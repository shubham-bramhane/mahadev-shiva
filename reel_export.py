"""2K @ 60 FPS Exporter, Cached Kailash Tools Outro Card, and Unified Grid Cover Generator."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import pygame
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import mahadev_shiva as ms


def _find_ffmpeg() -> str:
    """Resolve FFmpeg binary from imageio_ffmpeg, system PATH, or sibling D:/python venvs."""
    try:
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass
    which_ff = shutil.which("ffmpeg")
    if which_ff:
        return which_ff
    root = Path(__file__).resolve().parent.parent
    matches = sorted(root.glob("*/.venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg*.exe"))
    if matches:
        return str(matches[0])
    raise FileNotFoundError("Could not locate ffmpeg binary in PATH, imageio_ffmpeg, or sibling D:\\python venvs.")

REEL_W, REEL_H = 1440, 2560
FPS = 60
OUTRO_START = 18.00
OUTRO_FULL = 18.60
TOTAL_SEC = 22.00

SETUP_ITEMS = (
    ("SOFTWARE / IDE", "VS Code  +  Antigravity AI", ms.SKY),
    ("LANGUAGE", "Python 3.15", ms.GOLD),
    ("PYTHON PACKAGES", "pygame-ce  ·  numpy  ·  Pillow", ms.CYAN),
    ("PARTICLE ENGINE", "20,000 Sobel Stardust  ·  108Hz Vortex", ms.VIOLET),
    ("VIDEO EXPORT", "FFmpeg (H.264 High)  ·  2K 60 FPS", ms.MOLTEN),
    ("THEME & FONTS", "Kailash Obsidian  ·  Consolas  ·  Georgia", (154, 230, 200)),
)

CARD_BG = (12, 14, 26)
ROW_BG = (18, 22, 38)
ROW_BORDER = (44, 62, 96)
OUTRO_BG_BORDER = (46, 128, 178)

FONT_SEGOE = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SEGOEB = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_ARIALB = r"C:\Windows\Fonts\arialbd.ttf"


def _load_font(paths: tuple[str, ...], size: int) -> pygame.font.Font:
    for p in paths:
        if Path(p).exists():
            return pygame.font.Font(p, size)
    return pygame.font.SysFont("segoeui", size)


class KailashOutroCard:
    """Pre-baked 24-bit RGB outro panel for instant (<12 ms/frame) 2K Save & Share card."""

    def __init__(self, width: int = REEL_W, height: int = REEL_H) -> None:
        self.w = width
        self.h = height
        self.card_w = width - 160
        self.card_h = 1500
        self.card_x = (width - self.card_w) // 2
        self.card_y = (height - self.card_h) // 2

        self.row_x = 68
        self.row_w = self.card_w - 2 * self.row_x
        self.row_h = 148
        self.row_gap = 20
        self.rows_top = 305

        self.font_pill = _load_font((ms.FONT_CONSOLAB,), 26)
        self.font_title = _load_font((ms.FONT_GEORGIAI,), 66)
        self.font_lbl = _load_font((ms.FONT_CONSOLAB,), 24)
        self.font_val = _load_font((FONT_SEGOEB, FONT_ARIALB), 38)
        self.font_cta = _load_font((FONT_SEGOEB, FONT_ARIALB), 34)
        self.font_handle = _load_font((ms.FONT_CONSOLA,), 28)

        # Static card shell on opaque 24-bit surface (no SRCALPHA)
        self._shell = pygame.Surface((self.card_w, self.card_h))
        self._shell.fill(CARD_BG)
        shell_rect = pygame.Rect(0, 0, self.card_w, self.card_h)
        pygame.draw.rect(self._shell, CARD_BG, shell_rect, border_radius=42)
        pygame.draw.rect(self._shell, OUTRO_BG_BORDER, shell_rect, width=3, border_radius=42)

        # Top pill
        pill_txt = self.font_pill.render("SAVE & SHARE  ·  KAILASH DEV STACK", True, ms.GOLD)
        pw = pill_txt.get_width() + 72
        ph = 58
        px = (self.card_w - pw) // 2
        py = 70
        pygame.draw.rect(self._shell, (22, 26, 46), (px, py, pw, ph), border_radius=29)
        pygame.draw.rect(self._shell, (62, 118, 165), (px, py, pw, ph), width=2, border_radius=29)
        self._shell.blit(pill_txt, (px + 36, py + (ph - pill_txt.get_height()) // 2))

        # Heading
        title_s = self.font_title.render("Tools Behind This Reel", True, ms.SILVER)
        self._shell.blit(title_s, ((self.card_w - title_s.get_width()) // 2, 158))
        pygame.draw.line(self._shell, (42, 62, 95), (self.row_x, 264), (self.card_w - self.row_x, 264), 2)

        # Pre-rendered rows (24-bit opaque surfaces)
        self._row_surfs: list[pygame.Surface] = []
        for idx, (label, val, accent) in enumerate(SETUP_ITEMS):
            rs = pygame.Surface((self.row_w, self.row_h))
            rs.fill(CARD_BG)
            pygame.draw.rect(rs, ROW_BG, (0, 0, self.row_w, self.row_h), border_radius=24)
            pygame.draw.rect(rs, ROW_BORDER, (0, 0, self.row_w, self.row_h), width=2, border_radius=24)
            pygame.draw.circle(rs, accent, (42, self.row_h // 2), 10)
            lbl_s = self.font_lbl.render(label, True, accent)
            val_s = self.font_val.render(val, True, (242, 246, 255))
            rs.blit(lbl_s, (78, 28))
            rs.blit(val_s, (78, 72))
            self._row_surfs.append(rs)

        # Bottom CTA capsule + handle
        self._cta_surf = pygame.Surface((self.row_w, 160))
        self._cta_surf.fill(CARD_BG)
        cta_rect = pygame.Rect(0, 8, self.row_w, 86)
        pygame.draw.rect(self._cta_surf, (20, 26, 46), cta_rect, border_radius=43)
        pygame.draw.rect(self._cta_surf, ms.GOLD, cta_rect, width=2, border_radius=43)
        cta_txt = self.font_cta.render('Comment "MAHADEV" for Free Code  ·  Save & Share', True, (255, 242, 210))
        self._cta_surf.blit(cta_txt, ((self.row_w - cta_txt.get_width()) // 2, 8 + (86 - cta_txt.get_height()) // 2))

        handle_txt = self.font_handle.render("@shubham_bramhane16", True, (150, 178, 212))
        self._cta_surf.blit(handle_txt, ((self.row_w - handle_txt.get_width()) // 2, 114))

        self._work = pygame.Surface((self.card_w, self.card_h))
        self._veil = pygame.Surface((width, height))
        self._cached_bg: pygame.Surface | None = None

    def capture_backdrop(self, frame_surf: pygame.Surface) -> None:
        """Dim frozen t=18.00s frame once so all 240 outro frames composite instantaneously."""
        arr = pygame.surfarray.pixels3d(frame_surf)
        dimmed = (arr.astype(np.float32) * 0.34).astype(np.uint8)
        self._cached_bg = pygame.surfarray.make_surface(dimmed)

    def render(self, target: pygame.Surface, t: float) -> None:
        if self._cached_bg is None:
            target.fill(ms.BG_COLOR)
        else:
            target.blit(self._cached_bg, (0, 0))

        u = ms.clamp01((t - OUTRO_START) / (OUTRO_FULL - OUTRO_START))
        ease_u = ms.ease_out_cubic(u)

        self._work.blit(self._shell, (0, 0))

        for idx, rs in enumerate(self._row_surfs):
            row_t = ms.clamp01((t - (OUTRO_START + 0.10 + idx * 0.16)) / 0.34)
            if row_t > 0.02:
                if row_t >= 0.999:
                    rs.set_alpha(None)
                else:
                    rs.set_alpha(int(255 * row_t))
                ry = self.rows_top + idx * (self.row_h + self.row_gap)
                self._work.blit(rs, (self.row_x, ry))

        cta_t = ms.clamp01((t - (OUTRO_START + 1.15)) / 0.40)
        if cta_t > 0.02:
            self._cta_surf.set_alpha(None if cta_t >= 0.999 else int(255 * cta_t))
            self._work.blit(self._cta_surf, (self.row_x, self.card_h - 186))

        slide_y = int(round((1.0 - ease_u) * 44))
        self._work.set_alpha(None if u >= 0.999 else int(244 * ease_u))
        target.blit(self._work, (self.card_x, self.card_y + slide_y))

        # Soft fade out at end (21.55s - 22.00s)
        if t > TOTAL_SEC - 0.45:
            fade = max(0.0, (TOTAL_SEC - t) / 0.45)
            fv = int(255 * fade)
            self._veil.fill((fv, fv, fv))
            target.blit(self._veil, (0, 0), special_flags=pygame.BLEND_RGB_MULT)


def generate_cover(out_path: Path, engine: ms.MahadevEngine | None = None, check_path: Path | None = None) -> None:
    """Create unified 1440x2560 grid-safe Instagram Reel Cover matching 01..08 theme."""
    if engine is None:
        engine = ms.MahadevEngine(REEL_W, REEL_H, ms.REF_PATH)

    hero_surf = pygame.Surface((REEL_W, REEL_H))
    engine.render_frame(hero_surf, 10.20)
    raw_bytes = pygame.image.tobytes(hero_surf, "RGB")
    hero_full = Image.frombytes("RGB", (REEL_W, REEL_H), raw_bytes)

    # Crop 1080x1080 square around Mahadev + Trishul + Crescent Moon + Sacred Mandala
    cx, cy, half = 708, 1140, 540
    crop_box = (cx - half, cy - half, cx + half, cy + half)
    hero_sq = hero_full.crop(crop_box).resize((820, 820), Image.Resampling.LANCZOS).convert("RGBA")

    # Smooth circular-edge vignette blending seamlessly into card background
    yy, xx = np.mgrid[0:820, 0:820].astype(np.float32)
    nx = (xx - 410.0) / 405.0
    ny = (yy - 410.0) / 405.0
    dist = np.sqrt(nx * nx + ny * ny)
    edge_alpha = np.clip(1.0 - np.clip((dist - 0.68) / 0.30, 0.0, 1.0) ** 1.5, 0.0, 1.0)
    alpha_img = Image.fromarray((edge_alpha * 255).astype(np.uint8), mode="L")
    hero_sq.putalpha(alpha_img)

    # Build 1440x2560 cover canvas
    cover = Image.new("RGBA", (REEL_W, REEL_H), (6, 7, 15, 255))
    draw = ImageDraw.Draw(cover)

    # Grid-safe rounded dark glass card (fits inside 4:5 profile grid 380..2180!)
    card_rect = (64, 405, 1376, 2115)
    draw.rounded_rectangle(card_rect, radius=46, fill=(11, 13, 24, 255), outline=(44, 104, 152, 255), width=3)

    font_pill = ms.load_pil_font(ms.FONT_CONSOLAB, 24)
    font_title = ms.load_pil_font(FONT_SEGOEB if Path(FONT_SEGOEB).exists() else FONT_ARIALB, 94)
    font_sub = ms.load_pil_font(ms.FONT_GEORGIAI, 46)
    font_cta = ms.load_pil_font(FONT_SEGOEB if Path(FONT_SEGOEB).exists() else FONT_ARIALB, 36)
    font_handle = ms.load_pil_font(ms.FONT_CONSOLA, 30)

    # Top pill: ● PYTHON · KAILASH RUDRA ART
    pill_text = "PYTHON  ·  KAILASH RUDRA ART"
    tb = font_pill.getbbox(pill_text)
    tw = tb[2] - tb[0]
    pw = tw + 110
    ph = 58
    px0 = (REEL_W - pw) // 2
    py0 = 468
    draw.rounded_rectangle((px0, py0, px0 + pw, py0 + ph), radius=29, fill=(20, 24, 42, 255), outline=(66, 128, 178, 255), width=2)
    draw.ellipse((px0 + 30, py0 + ph // 2 - 7, px0 + 44, py0 + ph // 2 + 7), fill=(255, 198, 92, 255))
    draw.text((px0 + 62, py0 + ph // 2), pill_text, font=font_pill, fill=(235, 246, 255, 255), anchor="lm")

    # Bold White Title + Glowing Cyan/Gold Subtitle
    draw.text((REEL_W // 2, 618), "Har Har Mahadev", font=font_title, fill=(255, 255, 255, 255), anchor="mm")
    draw.text((REEL_W // 2, 722), "Electric Trinetra & Trishul in Python", font=font_sub, fill=(135, 224, 255, 255), anchor="mm")

    # Center Hero Artwork (y = 815..1635)
    cover.alpha_composite(hero_sq, (310, 815))

    # Bottom CTA Pill
    cta_text = 'Comment "MAHADEV"  ·  Python Source'
    cb = font_cta.getbbox(cta_text)
    cw = (cb[2] - cb[0]) + 116
    ch = 92
    cx0 = (REEL_W - cw) // 2
    cy0 = 1758
    draw.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=46, fill=(18, 23, 40, 255), outline=(255, 198, 92, 255), width=3)
    draw.text((REEL_W // 2, cy0 + ch // 2), cta_text, font=font_cta, fill=(246, 249, 255, 255), anchor="mm")

    # Handle below pill
    draw.text((REEL_W // 2, 1938), "@shubham_bramhane16", font=font_handle, fill=(148, 174, 206, 255), anchor="mm")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cover.convert("RGB").save(out_path, "PNG", optimize=True)
    print(f"Saved cover: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")

    if check_path is not None:
        check_path.parent.mkdir(parents=True, exist_ok=True)
        chk = cover.convert("RGB")
        cd = ImageDraw.Draw(chk)
        # 4:5 Profile Grid Crop Box (380..2180)
        cd.rectangle((6, 380, REEL_W - 7, 2180), outline=(0, 212, 255), width=6)
        # 1:1 Square Grid Crop Box (560..2000)
        cd.rectangle((14, 560, REEL_W - 15, 2000), outline=(255, 198, 92), width=5)
        chk_small = chk.resize((540, 960), Image.Resampling.LANCZOS)
        chk_small.save(check_path, "PNG")
        print(f"Saved grid crop check: {check_path}")


def run_check(check_dir: Path, engine: ms.MahadevEngine, outro: KailashOutroCard) -> None:
    """Render 2K check PNGs for Terminal (2.75s), Trinetra (10.20s), and Outro (20.60s)."""
    check_dir.mkdir(parents=True, exist_ok=True)
    surf = pygame.Surface((REEL_W, REEL_H))

    engine.render_frame(surf, 18.00)
    outro.capture_backdrop(surf)

    for ts, tag in ((2.75, "terminal"), (10.20, "trinetra"), (20.60, "outro")):
        t0 = time.perf_counter()
        if ts < OUTRO_START:
            engine.render_frame(surf, ts)
        else:
            outro.render(surf, ts)
        ms_cost = (time.perf_counter() - t0) * 1000.0
        out_p = check_dir / f"frame_2k_{ts:.2f}s_{tag}.png"
        pygame.image.save(surf, str(out_p))
        print(f"2K Check t={ts:5.2f}s ({tag:8s}): {ms_cost:6.2f} ms -> {out_p.name}")


def export_mp4(out_mp4: Path, engine: ms.MahadevEngine, outro: KailashOutroCard) -> None:
    """Export native 1440x2560 @ 60 FPS H.264 High MP4 (22.00s / 1320 frames)."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = _find_ffmpeg()
    total_frames = int(round(TOTAL_SEC * FPS))

    cmd = [
        ffmpeg_exe,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{REEL_W}x{REEL_H}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-profile:v", "high",
        "-level", "4.2",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    surf = pygame.Surface((REEL_W, REEL_H))
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    t_start = time.perf_counter()
    backdrop_captured = False

    try:
        for frame_idx in range(total_frames):
            cur_t = frame_idx / float(FPS)
            if cur_t < OUTRO_START:
                engine.render_frame(surf, cur_t)
            else:
                if not backdrop_captured:
                    engine.render_frame(surf, OUTRO_START)
                    outro.capture_backdrop(surf)
                    backdrop_captured = True
                outro.render(surf, cur_t)

            proc.stdin.write(pygame.image.tobytes(surf, "RGB"))

            if (frame_idx + 1) % 180 == 0 or frame_idx + 1 == total_frames:
                elapsed = time.perf_counter() - t_start
                fps_done = (frame_idx + 1) / max(1e-6, elapsed)
                print(f"Encoded {frame_idx + 1}/{total_frames} frames ({100.0 * (frame_idx + 1) / total_frames:5.1f}%) | {fps_done:.2f} fps | {elapsed:.1f}s")
    finally:
        proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg exited with code {ret}:\n{stderr_out}")

    total_time = time.perf_counter() - t_start
    print(f"Export complete: {out_mp4} ({out_mp4.stat().st_size / (1024 * 1024):.2f} MB) in {total_time:.1f}s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Mahadev 2K Reel Exporter & Cover Generator")
    parser.add_argument("--cover", type=Path, default=None, help="Output PNG path for 1440x2560 cover.")
    parser.add_argument("--check-dir", type=Path, default=None, help="Render 2K check frames & grid crop guide.")
    parser.add_argument("--export", type=Path, default=None, help="Export 1440x2560 @ 60 FPS MP4.")
    args = parser.parse_args()

    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_mode((1, 1))

    engine = ms.MahadevEngine(REEL_W, REEL_H, ms.REF_PATH)
    outro = KailashOutroCard(REEL_W, REEL_H)

    if args.cover is not None:
        grid_chk = (args.check_dir / "cover_grid_check.png") if args.check_dir is not None else None
        generate_cover(args.cover, engine=engine, check_path=grid_chk)

    if args.check_dir is not None:
        run_check(args.check_dir, engine, outro)

    if args.export is not None:
        export_mp4(args.export, engine, outro)

    pygame.quit()


if __name__ == "__main__":
    main()
