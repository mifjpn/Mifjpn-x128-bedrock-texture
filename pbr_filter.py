import hashlib
import warnings
from pathlib import Path
import numpy as np
from PIL import Image

warnings.filterwarnings("ignore", category=UserWarning, module="PIL")

TARGET_RES = 128
GAUSS_SIGMA = 0.55

def make_gauss_kernel_1d(sigma: float) -> np.ndarray:
    if sigma <= 0.0:
        return np.array([1.0], dtype=np.float32)
    radius = max(1, int(np.ceil(sigma * 2.5)))
    x = np.arange(-radius, radius + 1, dtype=np.float32)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    return (k / np.sum(k)).astype(np.float32)

G_KERNEL = make_gauss_kernel_1d(GAUSS_SIGMA)

def stem_seed(name: str) -> int:
    return int.from_bytes(hashlib.md5(name.encode("utf-8")).digest()[:4], "little") & 0xFFFF

def spatial_dither(h: int, w: int, seed: int = 73) -> np.ndarray:
    yy, xx = np.meshgrid(np.arange(h, dtype=np.int64), np.arange(w, dtype=np.int64), indexing="ij")
    n = (xx * 73856093) ^ (yy * 19349663) ^ (seed * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    n = (n ^ (n >> 16)) & 0x7FFFFFFF
    return ((n.astype(np.float32) / 2147483647.0) * 2.0 - 1.0)[..., None]

def blur_2d_pad(arr: np.ndarray, kernel: np.ndarray, wrap: bool) -> np.ndarray:
    arr3 = np.atleast_3d(arr.astype(np.float32))
    r = len(kernel) // 2
    if r == 0:
        return arr3
    h, w, c = arr3.shape
    pad_mode = "wrap" if wrap else "edge"

    px = np.pad(arr3, pad_width=((0, 0), (r, r), (0, 0)), mode=pad_mode)
    ox = np.zeros((h, w, c), dtype=np.float32)
    for i, weight in enumerate(kernel):
        ox += weight * px[:, i:i + w, :]

    py = np.pad(ox, pad_width=((r, r), (0, 0), (0, 0)), mode=pad_mode)
    oy = np.zeros((h, w, c), dtype=np.float32)
    for i, weight in enumerate(kernel):
        oy += weight * py[i:i + h, :, :]
    return oy

def blur_strip_aware(arr: np.ndarray, kernel: np.ndarray, wrap: bool) -> np.ndarray:
    arr3 = np.atleast_3d(arr.astype(np.float32))
    h, w, c = arr3.shape
    if h > w and h % w == 0:
        out = np.empty((h, w, c), dtype=np.float32)
        for frame_idx in range(h // w):
            y0, y1 = frame_idx * w, (frame_idx + 1) * w
            out[y0:y1] = blur_2d_pad(arr3[y0:y1], kernel, wrap=wrap)
        return out
    return blur_2d_pad(arr3, kernel, wrap=wrap)

def grade_and_dither_rgb(rgb_f32: np.ndarray, seed: int = 101) -> np.ndarray:
    norm = np.clip(rgb_f32 / 255.0, 0.0, 1.0)
    graded = np.power(norm, 0.985) * np.array([1.006, 1.000, 0.994], dtype=np.float32)
    d = spatial_dither(rgb_f32.shape[0], rgb_f32.shape[1], seed=seed) * 0.85
    return np.clip(np.rint(graded * 255.0 + d), 0, 255)

def transform_rgba(rgba_u8: np.ndarray, wrap: bool, binary_alpha: bool = False, seed: int = 101) -> np.ndarray:
    arr = rgba_u8.astype(np.float32)
    rgb = arr[..., :3]
    a = arr[..., 3:4]
    if np.all(rgba_u8[..., 3] == 255):
        rgb_b = blur_strip_aware(rgb, G_KERNEL, wrap=wrap)
        rgb_g = grade_and_dither_rgb(rgb_b, seed=seed)
        return np.concatenate([rgb_g, np.full_like(a, 255.0)], axis=-1).astype(np.uint8)

    alpha_norm = a / 255.0
    premult_b = blur_strip_aware(rgb * alpha_norm, G_KERNEL, wrap=wrap)
    alpha_b = blur_strip_aware(alpha_norm, G_KERNEL, wrap=wrap)
    rgb_rec = np.where(alpha_b > 1e-3, premult_b / np.maximum(alpha_b, 1e-3), 0.0)
    rgb_g = grade_and_dither_rgb(rgb_rec, seed=seed)

    if binary_alpha:
        a_out = np.where(alpha_b * 255.0 >= 110.0, 255.0, 0.0)
    else:
        a_out = np.clip(np.rint(alpha_b * 255.0), 0, 255)

    rgb_g = np.where(a_out > 0.0, rgb_g, 0.0)
    return np.concatenate([rgb_g, a_out], axis=-1).astype(np.uint8)

def safe_rgba(im: Image.Image) -> Image.Image:
    return im.convert("RGBA")

def resize_tex(img: Image.Image, target_w: int, resample=Image.Resampling.LANCZOS) -> Image.Image:
    w, h = img.size
    if w == target_w and (h == target_w or (h > w and h % w == 0)):
        return img
    if h > w and h % w == 0:
        frames = h // w
        out = Image.new(img.mode, (target_w, target_w * frames))
        for i in range(frames):
            frame = img.crop((0, i * w, w, (i + 1) * w))
            out.paste(frame.resize((target_w, target_w), resample), (0, i * target_w))
        return out
    target_h = max(1, int(round(h * (target_w / float(w)))))
    if (w, h) == (target_w, target_h):
        return img
    return img.resize((target_w, target_h), resample)

def labpbr_n_to_bedrock_normal(n_img: Image.Image, target_w: int, wrap: bool = True, seed: int = 211) -> np.ndarray:
    n_resized = resize_tex(safe_rgba(n_img).convert("RGB"), target_w, Image.Resampling.BILINEAR)
    arr = np.asarray(n_resized, dtype=np.float32)
    nx = (arr[..., 0] / 255.0) * 2.0 - 1.0
    ny = -((arr[..., 1] / 255.0) * 2.0 - 1.0)
    nz = np.sqrt(np.maximum(0.0, 1.0 - nx * nx - ny * ny))

    vec = blur_strip_aware(np.stack([nx, ny, nz], axis=-1), G_KERNEL, wrap=wrap)
    d1 = spatial_dither(arr.shape[0], arr.shape[1], seed=seed)[..., 0] * 0.004
    d2 = spatial_dither(arr.shape[0], arr.shape[1], seed=seed + 37)[..., 0] * 0.004
    nx, ny, nz = vec[..., 0] + d1, vec[..., 1] + d2, vec[..., 2]
    norm = np.maximum(np.sqrt(nx * nx + ny * ny + nz * nz), 1e-6)

    return np.stack([
        np.clip(np.rint(((nx / norm) * 0.5 + 0.5) * 255.0), 0, 255),
        np.clip(np.rint(((ny / norm) * 0.5 + 0.5) * 255.0), 0, 255),
        np.clip(np.rint(((nz / norm) * 0.5 + 0.5) * 255.0), 0, 255),
    ], axis=-1).astype(np.uint8)

def labpbr_s_to_bedrock_mer(s_img: Image.Image, target_w: int, wrap: bool = True, seed: int = 307) -> np.ndarray:
    s_resized = resize_tex(safe_rgba(s_img), target_w, Image.Resampling.BILINEAR)
    arr = np.asarray(s_resized, dtype=np.float32)
    s_r, s_g, s_a = arr[..., 0], arr[..., 1], arr[..., 3]

    roughness = np.power(1.0 - (s_r / 255.0), 2.0) * 255.0
    mer_r = np.where(s_g >= 230.0, 255.0, np.where(s_g >= 210.0, (s_g - 210.0) / 20.0 * 255.0, 0.0))
    mer_g = np.where(s_a >= 254.5, 0.0, s_a * (255.0 / 254.0))

    mer_f = blur_strip_aware(np.stack([mer_r, mer_g, roughness], axis=-1), G_KERNEL, wrap=wrap)
    d_rough = spatial_dither(arr.shape[0], arr.shape[1], seed=seed)[..., 0] * 0.9
    return np.stack([
        np.clip(np.rint(mer_f[..., 0]), 0, 255),
        np.clip(np.rint(mer_f[..., 1]), 0, 255),
        np.clip(np.rint(mer_f[..., 2] + d_rough), 4, 255),
    ], axis=-1).astype(np.uint8)

def rotate_normal_90(narr: np.ndarray, k: int) -> np.ndarray:
    k = k % 4
    if k == 0:
        return narr
    rot = np.rot90(narr, k=k).copy()
    nx = (rot[..., 0].astype(np.float32) / 255.0) * 2.0 - 1.0
    ny = (rot[..., 1].astype(np.float32) / 255.0) * 2.0 - 1.0
    for _ in range(k):
        nx, ny = ny, -nx
    rot[..., 0] = np.clip(np.rint((nx * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    rot[..., 1] = np.clip(np.rint((ny * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    return rot

def synthesize_pack_icon(dst_png: Path, variant: str = "base"):
    ic = 128
    lin = np.linspace(-1.0, 1.0, ic, dtype=np.float32)
    iy, ix = np.meshgrid(-lin, lin, indexing="ij")
    if variant == "base":
        hz = -0.10
        st = np.clip((iy - hz) / (1.0 - hz), 0.0, 1.0)[..., None]
        sky = (
            np.array([0.95, 0.44, 0.18], np.float32) * (1.0 - st) ** 2
            + np.array([0.10, 0.28, 0.72], np.float32) * st
            + np.exp(-np.sqrt(ix * ix + (iy - 0.22) ** 2) * 5.2)[..., None] * np.array([1.15, 0.78, 0.38], np.float32)
        )
        wt = np.clip((hz - iy) / (1.0 + hz), 0.01, 1.0)
        fr = np.power(1.0 - wt, 3.0)[..., None]
        wave = np.sin(20.0 / wt + ix * 16.0) * 0.035
        rf = np.array([0.92, 0.42, 0.18], np.float32) * np.exp(-np.abs(ix + wave) * 4.0)[..., None]
        sea = np.array([0.04, 0.18, 0.34], np.float32) * (1.0 - fr) + (rf + np.array([0.07, 0.14, 0.24], np.float32)) * (0.35 + 0.65 * fr)
        bg = np.where((iy >= hz)[..., None], sky, sea)

        sx, sy = ix / 0.44, (iy - 0.04) / 0.44
        in_s = (sx * sx + sy * sy) <= 1.0
        sz = np.sqrt(np.clip(1.0 - sx * sx - sy * sy, 0.0, 1.0))
        nd = np.clip(sx * -0.38 + sy * 0.52 + sz * 0.76, 0.0, 1.0)
        sp = np.power(np.clip(2.0 * nd * sz - 0.76, 0.0, 1.0), 28.0)
        sph = (
            np.array([0.14, 0.36, 0.68], np.float32) * (0.22 + 0.78 * nd[..., None])
            + np.array([1.0, 0.86, 0.68], np.float32) * (sp[..., None] * 0.95)
            + np.array([0.45, 0.72, 1.0], np.float32) * (np.power(1.0 - sz, 3.0)[..., None] * 0.55)
        )
        rgb = np.where(in_s[..., None], sph, bg)
    else:
        d = np.clip(np.sqrt(ix * ix + iy * iy), 0.0, 1.0)[..., None]
        bg = np.array([0.10, 0.30, 0.16], np.float32) * (1.0 - 0.35 * d)
        pat = np.sin(ix * 11.0 + np.cos(iy * 9.0) * 1.5) + np.cos(iy * 12.0 - np.sin(ix * 10.0) * 1.4) + 0.5 * np.sin((ix + iy) * 18.0)
        hi = np.clip(pat * 0.25 + 0.5, 0.0, 1.0)[..., None]
        sw = np.exp(-((ix + 0.35) ** 2 + (iy - 0.35) ** 2) * 1.8)[..., None]
        rgb = bg * (1.0 - hi) + np.array([0.24, 0.64, 0.26], np.float32) * hi + np.array([0.38, 0.48, 0.14], np.float32) * (sw * 0.45)

    srgb = np.power(np.clip(rgb / (1.0 + rgb * 0.35), 0.0, 1.0), 1.0 / 2.2)
    rgba = np.concatenate([np.clip(np.rint(srgb * 255.0), 0, 255), np.full((ic, ic, 1), 255.0)], axis=-1).astype(np.uint8)
    dst_png.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(dst_png, format="PNG", compress_level=5)
