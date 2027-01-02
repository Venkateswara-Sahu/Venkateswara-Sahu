#!/usr/bin/env python3
"""
Standalone GitHub Actions generator for Venkateswara Sahu's Living 52-Week Manifold Hero.

Dependencies: ONLY `pillow` and `numpy` (zero cairo / resvg / apt-get required).
Fetches live 52-week GitHub contribution calendar via GraphQL (`GITHUB_TOKEN`) or
reads a cached JSON via `--calendar-json`, then renders edge-seamless 2x retina
`hero-dark.png` (#0d1117) and `hero-light.png` (#ffffff) at 1692x500.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DARK_BG = (13, 17, 23)       # #0d1117
LIGHT_BG = (255, 255, 255)   # #ffffff

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            weekday
          }
        }
      }
    }
  }
}
"""

FONT_URLS = {
    "CormorantGaramond-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/"
        "cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf"
    ),
    "Inter-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/"
        "inter/Inter%5Bopsz%2Cwght%5D.ttf"
    ),
    "JetBrainsMono-Regular.ttf": (
        "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/"
        "fonts/ttf/JetBrainsMono-Regular.ttf"
    ),
    "JetBrainsMono-Medium.ttf": (
        "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/"
        "fonts/ttf/JetBrainsMono-Medium.ttf"
    ),
    "JetBrainsMono-SemiBold.ttf": (
        "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/"
        "fonts/ttf/JetBrainsMono-SemiBold.ttf"
    ),
}


def ensure_fonts(fonts_dir: pathlib.Path) -> dict[str, pathlib.Path]:
    """Loads bundled OFL TTF fonts from fonts_dir, downloading any missing file cleanly."""
    fonts_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, pathlib.Path] = {}
    for fname, url in FONT_URLS.items():
        p = fonts_dir / fname
        # Also accept CormorantGaramond-SemiBold.ttf alias if bundled under that name
        if fname == "CormorantGaramond-Variable.ttf" and not p.exists():
            alt = fonts_dir / "CormorantGaramond-SemiBold.ttf"
            if alt.exists():
                p = alt
        if not p.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "Venkateswara-Sahu-HeroGen/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                p.write_bytes(resp.read())
        paths[fname] = p
    return paths


def fetch_contribution_calendar(login: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Venkateswara-Sahu-HeroGen/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    return data


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def edge_fade_mask(w: int, h: int, pad_x: float = 0.03, pad_y: float = 0.05) -> np.ndarray:
    x = np.linspace(0.0, 1.0, w, dtype=np.float64)[None, :]
    y = np.linspace(0.0, 1.0, h, dtype=np.float64)[:, None]
    mx = smoothstep(0.0, pad_x, x) * smoothstep(0.0, pad_x, 1.0 - x)
    my = smoothstep(0.0, pad_y, y) * smoothstep(0.0, pad_y, 1.0 - y)
    return mx * my


def gaussian_kernel_1d(sigma: float) -> np.ndarray:
    radius = max(1, int(math.ceil(3.0 * sigma)))
    x = np.arange(-radius, radius + 1, dtype=np.float64)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    return k / np.sum(k)


def gaussian_blur_2d(grid: np.ndarray, sigma_y: float, sigma_x: float) -> np.ndarray:
    ky = gaussian_kernel_1d(sigma_y)
    kx = gaussian_kernel_1d(sigma_x)
    py, px = len(ky) // 2, len(kx) // 2
    tmp = np.pad(grid, ((py, py), (0, 0)), mode="constant")
    out_y = np.zeros_like(grid, dtype=np.float64)
    for i, w in enumerate(ky):
        out_y += w * tmp[i : i + grid.shape[0], :]
    tmp2 = np.pad(out_y, ((0, 0), (px, px)), mode="constant")
    out = np.zeros_like(grid, dtype=np.float64)
    for j, w in enumerate(kx):
        out += w * tmp2[:, j : j + grid.shape[1]]
    return out


def build_contribution_field(data: dict, n_ridges: int = 50, n_pts: int = 240) -> tuple[np.ndarray, int]:
    """Converts 52-week GitHub contributionCalendar JSON into a smooth 3D terrain field."""
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total = int(cal["totalContributions"])
    weeks = cal["weeks"]

    n_weeks = len(weeks)
    raw = np.zeros((7, n_weeks), dtype=np.float64)
    for w_idx, w in enumerate(weeks):
        for day in w["contributionDays"]:
            raw[int(day["weekday"]), w_idx] = float(day["contributionCount"])

    compressed = np.log1p(raw * 1.45)

    ys_src = np.linspace(0.0, 6.0, n_ridges)
    xs_src = np.linspace(0.0, max(1, n_weeks - 1), n_pts)
    y0 = np.floor(ys_src).astype(int)
    y1 = np.minimum(y0 + 1, 6)
    wy = (ys_src - y0)[:, None]
    x0 = np.floor(xs_src).astype(int)
    x1 = np.minimum(x0 + 1, n_weeks - 1)
    wx = (xs_src - x0)[None, :]

    up = (
        compressed[y0[:, None], x0[None, :]] * (1 - wy) * (1 - wx)
        + compressed[y0[:, None], x1[None, :]] * (1 - wy) * wx
        + compressed[y1[:, None], x0[None, :]] * wy * (1 - wx)
        + compressed[y1[:, None], x1[None, :]] * wy * wx
    )

    broad = gaussian_blur_2d(up, sigma_y=6.5, sigma_x=11.0)
    detail = gaussian_blur_2d(up, sigma_y=3.2, sigma_x=5.0)
    terrain = 0.62 * broad + 0.38 * detail

    peak = float(np.max(terrain))
    if peak > 1e-6:
        terrain = terrain / peak * 1.04

    # Tasteful sculptural floor guarantees gallery-grade geometry even after quiet weeks
    u = np.linspace(-1.0, 1.0, n_pts)[None, :]
    v = np.linspace(0.0, 1.0, n_ridges)[:, None]
    floor = (
        0.055 * np.exp(-((v - 0.52) / 0.32) ** 2) * (0.65 + 0.35 * np.cos(4.2 * u + 1.8 * v))
    )
    env_x = smoothstep(0.0, 0.14, (u + 1.0) * 0.5) * smoothstep(0.0, 0.12, (1.0 - u) * 0.5)
    env_y = smoothstep(0.0, 0.14, v) * smoothstep(0.0, 0.12, 1.0 - v)

    field = np.maximum(0.0, (terrain + floor) * env_x * env_y)
    field = field / max(1e-6, float(np.max(field))) * 1.05
    return field, total


def spectral_color_dark(h_val: float, depth_t: float) -> tuple[int, int, int]:
    stops = [
        (0.00, 0.21, 0.25, 0.32),
        (0.18, 0.56, 0.13, 0.17),
        (0.42, 0.86, 0.14, 0.16),
        (0.70, 0.98, 0.78, 0.22),
        (0.92, 0.46, 0.91, 0.95),
        (1.20, 0.84, 0.98, 1.00),
    ]
    h_c = max(0.0, min(1.20, h_val))
    for i in range(len(stops) - 1):
        h0, r0, g0, b0 = stops[i]
        h1, r1, g1, b1 = stops[i + 1]
        if h_c <= h1:
            t = (h_c - h0) / max(1e-6, h1 - h0)
            t = t * t * (3.0 - 2.0 * t)
            r, g, b = r0 + (r1 - r0) * t, g0 + (g1 - g0) * t, b0 + (b1 - b0) * t
            break
    else:
        _, r, g, b = stops[-1]

    att = 0.40 + 0.60 * (depth_t ** 0.75)
    bg_r, bg_g, bg_b = DARK_BG[0] / 255.0, DARK_BG[1] / 255.0, DARK_BG[2] / 255.0
    return (
        int(round((bg_r + (r - bg_r) * att) * 255)),
        int(round((bg_g + (g - bg_g) * att) * 255)),
        int(round((bg_b + (b - bg_b) * att) * 255)),
    )


def spectral_color_light(h_val: float, depth_t: float) -> tuple[int, int, int]:
    stops = [
        (0.00, 0.79, 0.82, 0.86),
        (0.18, 0.28, 0.31, 0.37),
        (0.42, 0.79, 0.08, 0.11),
        (0.70, 0.83, 0.52, 0.08),
        (0.92, 0.05, 0.49, 0.54),
        (1.20, 0.04, 0.36, 0.42),
    ]
    h_c = max(0.0, min(1.20, h_val))
    for i in range(len(stops) - 1):
        h0, r0, g0, b0 = stops[i]
        h1, r1, g1, b1 = stops[i + 1]
        if h_c <= h1:
            t = (h_c - h0) / max(1e-6, h1 - h0)
            t = t * t * (3.0 - 2.0 * t)
            r, g, b = r0 + (r1 - r0) * t, g0 + (g1 - g0) * t, b0 + (b1 - b0) * t
            break
    else:
        _, r, g, b = stops[-1]

    att = 0.42 + 0.58 * (depth_t ** 0.82)
    return (
        int(round((1.0 - (1.0 - r) * att) * 255)),
        int(round((1.0 - (1.0 - g) * att) * 255)),
        int(round((1.0 - (1.0 - b) * att) * 255)),
    )


def render_terrain_pillow(field: np.ndarray, is_dark: bool, w: int = 1692, h: int = 500) -> Image.Image:
    """
    Pure Pillow + NumPy 3x-supersampled (5076x1500 -> 1692x500 Lanczos) hidden-line
    occluded 3D topographic ridge renderer. Zero Cairo or external C binaries required.
    """
    ss = 3
    W, H = w * ss, h * ss
    bg_rgb = DARK_BG if is_dark else LIGHT_BG
    bg_arr = np.array(bg_rgb, dtype=np.float64)[None, None, :]

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer, "RGBA")

    n_ridges, n_pts = field.shape
    u_grid = np.linspace(-1.0, 1.0, n_pts)

    x_center_base = W * 0.715
    x_span_back = W * 0.220
    x_span_front = W * 0.268
    y_top = H * 0.305
    y_bottom = H * 0.855
    amp_scale = H * 0.345

    occ_col = bg_rgb + (243 if is_dark else 245,)
    min_y_px = float(H)

    for i in range(n_ridges):
        depth_t = i / (n_ridges - 1)
        persp = depth_t ** 1.10
        y_base = y_top + (y_bottom - y_top) * persp
        x_span = x_span_back + (x_span_front - x_span_back) * persp
        x_shift = (0.5 - depth_t) * (W * 0.032)

        z = field[i]
        px = x_center_base + x_shift + u_grid * x_span
        py = y_base - z * amp_scale * (0.78 + 0.22 * persp)
        min_y_px = min(min_y_px, float(np.min(py)))

        # Hidden-line occlusion polygon
        poly = [(float(px[j]), float(py[j])) for j in range(n_pts)]
        poly.append((float(px[-1]), float(y_base + H * 0.08)))
        poly.append((float(px[0]), float(y_base + H * 0.08)))
        draw.polygon(poly, fill=occ_col)

        # Anti-aliased spectral ridge strokes
        base_lw = (0.86 + 0.76 * persp) * ss
        seg_step = 2
        for j in range(0, n_pts - seg_step, seg_step):
            z_mid = float(0.5 * (z[j] + z[j + seg_step]))
            u_mid = float(0.5 * (u_grid[j] + u_grid[j + seg_step]))

            left_edge = -0.35 if z_mid < 0.08 else -0.68
            left_fade = float(smoothstep(-0.98, left_edge, np.array([u_mid]))[0])
            right_fade = float(smoothstep(0.98, 0.62, np.array([u_mid]))[0])
            back_fade = float(smoothstep(0.0, 0.14, np.array([depth_t]))[0])
            front_fade = float(smoothstep(1.0, 0.92, np.array([depth_t]))[0])

            elev_boost = min(1.0, z_mid / 0.20)
            flat_soft = (0.52 if not is_dark else 0.66) + (0.48 if not is_dark else 0.34) * elev_boost

            alpha = left_fade * right_fade * (0.22 + 0.78 * back_fade) * (0.30 + 0.70 * front_fade) * flat_soft
            if alpha < 0.01:
                continue

            r, g, b = spectral_color_dark(z_mid, depth_t) if is_dark else spectral_color_light(z_mid, depth_t)
            lw = max(1, int(round(base_lw * (1.0 + 0.55 * min(1.0, z_mid)))))
            draw.line(
                [(float(px[j]), float(py[j])), (float(px[j + seg_step]), float(py[j + seg_step]))],
                fill=(r, g, b, int(round(alpha * 255))),
                width=lw,
                joint="curve",
            )

    peak_clearance = min_y_px / ss
    assert peak_clearance >= 40.0, f"Peak too close to top edge: {peak_clearance:.1f}px"

    ridges = layer.resize((w, h), Image.Resampling.LANCZOS)
    backdrop = Image.new("RGBA", (w, h), bg_rgb + (255,))
    fade = edge_fade_mask(w, h, pad_x=0.04, pad_y=0.08)

    if is_dark:
        r_arr = np.asarray(ridges, dtype=np.float32)
        chroma = np.max(r_arr[:, :, :3], axis=2) - np.min(r_arr[:, :, :3], axis=2)
        luma = 0.299 * r_arr[:, :, 0] + 0.587 * r_arr[:, :, 1] + 0.114 * r_arr[:, :, 2]
        emit_mask = np.clip(((chroma - 26.0) / 80.0 + (luma - 78.0) / 140.0), 0.0, 1.0) * (r_arr[:, :, 3] / 255.0)
        emit_img = Image.fromarray(np.clip(r_arr[:, :, :3] * emit_mask[:, :, None], 0, 255).astype(np.uint8), mode="RGB")

        b_tight = np.asarray(emit_img.filter(ImageFilter.GaussianBlur(radius=11)), dtype=np.float32)
        b_wide = np.asarray(emit_img.filter(ImageFilter.GaussianBlur(radius=36)), dtype=np.float32)

        base_comp = Image.alpha_composite(backdrop, ridges).convert("RGB")
        comp_f = np.asarray(base_comp, dtype=np.float32)
        bloom_add = (b_tight * 0.36 + b_wide * 0.48) * fade[:, :, None]
        rng = np.random.default_rng(108)
        bloom_luma = np.clip(np.max(bloom_add, axis=2, keepdims=True) / 24.0, 0.0, 1.0)
        grain = rng.normal(0.0, 1.0, size=(h, w, 1)).astype(np.float32) * bloom_luma
        comp_f = np.clip(comp_f + bloom_add + grain, 0.0, 255.0)
        composed = Image.fromarray(np.round(comp_f).astype(np.uint8), mode="RGB")
    else:
        composed = Image.alpha_composite(backdrop, ridges).convert("RGB")

    final_arr = np.asarray(composed, dtype=np.float64)
    b_lock = edge_fade_mask(w, h, pad_x=0.02, pad_y=0.04)[:, :, None]
    final_arr = bg_arr * (1.0 - b_lock) + final_arr * b_lock
    return Image.fromarray(np.clip(np.round(final_arr), 0, 255).astype(np.uint8), mode="RGB")


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 0.0,
    anchor_y: str = "ls",
) -> float:
    """Draws text with precise sub-pixel tracking and returns the ending X coordinate."""
    x, y = xy
    if abs(tracking) < 1e-3:
        draw.text((x, y), text, font=font, fill=fill, anchor="l" + anchor_y[1])
        return x + font.getlength(text)

    prev = ""
    for ch in text:
        if prev:
            kern = font.getlength(prev + ch) - font.getlength(prev) - font.getlength(ch)
            x += kern
        draw.text((x, y), ch, font=font, fill=fill, anchor="l" + anchor_y[1])
        x += font.getlength(ch) + tracking
        prev = ch
    return x


def measure_tracked_text(text: str, font: ImageFont.FreeTypeFont, tracking: float = 0.0) -> float:
    if abs(tracking) < 1e-3:
        return float(font.getlength(text))
    total = 0.0
    prev = ""
    for idx, ch in enumerate(text):
        if prev:
            total += font.getlength(prev + ch) - font.getlength(prev) - font.getlength(ch)
        total += font.getlength(ch)
        if idx < len(text) - 1:
            total += tracking
        prev = ch
    return total


def hex_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def draw_typography_overlay(
    base_img: Image.Image,
    is_dark: bool,
    total_contribs: int,
    font_paths: dict[str, pathlib.Path],
) -> Image.Image:
    """Renders exact museum-grade OpenType editorial typography at 2x retina via Pillow."""
    w, h = base_img.size
    s = w / 846.0  # 2.0 at 1692x500

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")

    # Load exact OFL fonts with variable-font weights pinned explicitly
    f_serif = ImageFont.truetype(str(font_paths["CormorantGaramond-Variable.ttf"]), int(round(55 * s)))
    try:
        f_serif.set_variation_by_name("SemiBold")
    except Exception:
        try:
            f_serif.set_variation_by_axes([600])
        except Exception:
            pass

    f_sans = ImageFont.truetype(str(font_paths["Inter-Variable.ttf"]), int(round(13.0 * s)))
    try:
        f_sans.set_variation_by_axes([14, 400])
    except Exception:
        pass

    f_mono_eyebrow = ImageFont.truetype(str(font_paths["JetBrainsMono-SemiBold.ttf"]), int(round(9.5 * s)))
    f_mono_fig = ImageFont.truetype(str(font_paths["JetBrainsMono-SemiBold.ttf"]), int(round(9.8 * s)))
    f_mono_unit = ImageFont.truetype(str(font_paths["JetBrainsMono-Regular.ttf"]), int(round(9.8 * s)))
    f_mono_stamp = ImageFont.truetype(str(font_paths["JetBrainsMono-Medium.ttf"]), int(round(8.2 * s)))

    fg_main = hex_rgba("#F5F2EB" if is_dark else "#0D1117")
    fg_sub = hex_rgba("#A9B3BE" if is_dark else "#424A53")
    fg_muted = hex_rgba("#7D8590" if is_dark else "#656D76")
    fg_stamp = hex_rgba("#6E7681" if is_dark else "#6E7781", int(round(0.85 * 255)))
    fig_col = hex_rgba("#E6EDF3" if is_dark else "#1F2328")
    unit_col = hex_rgba("#8B949E" if is_dark else "#59636E")
    dot_col = hex_rgba("#484F58" if is_dark else "#8C959F")

    c_cr = hex_rgba("#D61A1A" if is_dark else "#C81018")
    c_go = hex_rgba("#F7C932" if is_dark else "#C98212")
    c_cy = hex_rgba("#5CE1E6" if is_dark else "#0E7C86")

    # 1. Precision tri-tick editorial index + eyebrow
    draw.rounded_rectangle((28 * s, 34 * s, 40 * s, 36.4 * s), radius=1.2 * s, fill=c_cr)
    draw.rounded_rectangle((43 * s, 34 * s, 50 * s, 36.4 * s), radius=1.2 * s, fill=c_go)
    draw.rounded_rectangle((53 * s, 34 * s, 57 * s, 36.4 * s), radius=1.2 * s, fill=c_cy)
    draw_tracked_text(draw, (68 * s, 39 * s), "APPLIED AI & ML SYSTEMS", f_mono_eyebrow, fg_muted, tracking=2.2 * s)

    # 2. Monumental stacked Cormorant Garamond SemiBold display name
    draw_tracked_text(draw, (26 * s, 95 * s), "Venkateswara", f_serif, fg_main, tracking=-0.8 * s)
    draw_tracked_text(draw, (26 * s, 141 * s), "Sahu", f_serif, fg_main, tracking=-0.8 * s)

    # 3. Crisp Inter descriptor
    draw_tracked_text(draw, (28 * s, 169 * s), "LLM tooling, document extraction,", f_sans, fg_sub, tracking=0.0)
    draw_tracked_text(draw, (28 * s, 187 * s), "ML reliability & upstream systems OSS.", f_sans, fg_sub, tracking=0.0)

    # 4. Hairline crimson -> gold -> arc-cyan gradient rule
    rx0, rx1 = int(round(28 * s)), int(round((28 + 292) * s))
    ry0, ry1 = int(round(204 * s)), int(round(205.2 * s))
    rule_w = rx1 - rx0
    for dx in range(rule_w):
        t = dx / max(1, rule_w - 1)
        if t <= 0.52:
            u = t / 0.52
            r = int(round(c_cr[0] + (c_go[0] - c_cr[0]) * u))
            g = int(round(c_cr[1] + (c_go[1] - c_cr[1]) * u))
            b = int(round(c_cr[2] + (c_go[2] - c_cr[2]) * u))
            a = int(round(0.90 * 255))
        else:
            u = (t - 0.52) / 0.48
            r = int(round(c_go[0] + (c_cy[0] - c_go[0]) * u))
            g = int(round(c_go[1] + (c_cy[1] - c_go[1]) * u))
            b = int(round(c_go[2] + (c_cy[2] - c_go[2]) * u))
            a = int(round(0.90 * (1.0 - u) * 255))
        draw.line([(rx0 + dx, ry0), (rx0 + dx, ry1)], fill=(r, g, b, a), width=1)

    # 5. Crisp monochrome editorial benchmark strip
    segments = [
        ("15", f_mono_fig, fig_col),
        (" ms/pg", f_mono_unit, unit_col),
        ("  ·  ", f_mono_unit, dot_col),
        ("3.4%", f_mono_fig, fig_col),
        (" FPR", f_mono_unit, unit_col),
        ("  ·  ", f_mono_unit, dot_col),
        ("39/40", f_mono_fig, fig_col),
        (" SQL", f_mono_unit, unit_col),
        ("  ·  ", f_mono_unit, dot_col),
        ("7s", f_mono_fig, fig_col),
        (" OCR", f_mono_unit, unit_col),
    ]
    cx = 28.0 * s
    for txt, fnt, col in segments:
        cx = draw_tracked_text(draw, (cx, 225 * s), txt, fnt, col, tracking=0.2 * s)

    # 6. Right-aligned subtle living-topology stamp beneath the 52W terrain
    stamp = f"52W COMMIT TOPOLOGY · {total_contribs} CONTRIBUTIONS · LIVE"
    sw = measure_tracked_text(stamp, f_mono_stamp, tracking=1.4 * s)
    draw_tracked_text(draw, (818 * s - sw, 236 * s), stamp, f_mono_stamp, fg_stamp, tracking=1.4 * s)

    return Image.alpha_composite(base_img.convert("RGBA"), overlay).convert("RGB")


def verify_edge_purity(path: pathlib.Path, expected_rgb: tuple[int, int, int]) -> None:
    arr = np.asarray(Image.open(path).convert("RGB"))
    edges = np.concatenate([arr[0, :, :], arr[-1, :, :], arr[:, 0, :], arr[:, -1, :]], axis=0)
    max_diff = int(np.max(np.abs(edges.astype(int) - np.array(expected_rgb))))
    assert max_diff == 0, f"Edge seam detected in {path.name}: max_diff={max_diff}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate live 52-week Living Manifold GitHub hero PNGs.")
    parser.add_argument("--login", default="Venkateswara-Sahu", help="GitHub username")
    parser.add_argument("--out-dir", type=pathlib.Path, required=True, help="Output directory for hero-{dark,light}.png")
    parser.add_argument("--fonts-dir", type=pathlib.Path, default=pathlib.Path(__file__).parent / "fonts", help="OFL TTF fonts dir")
    parser.add_argument("--calendar-json", type=pathlib.Path, default=None, help="Optional cached GraphQL JSON (skips live API)")
    args = parser.parse_args()

    if args.calendar_json and args.calendar_json.exists():
        data = json.loads(args.calendar_json.read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN environment variable is required when --calendar-json is not provided.")
        data = fetch_contribution_calendar(args.login, token)

    font_paths = ensure_fonts(args.fonts_dir)
    field, total_contribs = build_contribution_field(data, n_ridges=50, n_pts=240)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for mode, bg_rgb in [("dark", DARK_BG), ("light", LIGHT_BG)]:
        is_dark = mode == "dark"
        base = render_terrain_pillow(field, is_dark=is_dark, w=1692, h=500)
        final = draw_typography_overlay(base, is_dark=is_dark, total_contribs=total_contribs, font_paths=font_paths)
        out = args.out_dir / f"hero-{mode}.png"
        final.save(out, optimize=True, compress_level=9)
        verify_edge_purity(out, bg_rgb)
        print(f"Generated {out} ({out.stat().st_size // 1024} KB, edge_max_diff=0)")


if __name__ == "__main__":
    main()
