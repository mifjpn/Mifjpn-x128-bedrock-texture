import json
from pathlib import Path
import numpy as np
from PIL import Image

from pbr_filter import (
    TARGET_RES, stem_seed, safe_rgba, resize_tex, transform_rgba,
    labpbr_n_to_bedrock_normal, labpbr_s_to_bedrock_mer, rotate_normal_90,
)

def write_json_nobom(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

def write_texture_set(dst_base_no_ext: Path, has_mer: bool, has_normal: bool, color_name: str = None):
    if not (has_mer or has_normal):
        return
    stem = dst_base_no_ext.name
    ts = {
        "format_version": "1.16.100",
        "minecraft:texture_set": {"color": color_name if color_name else stem},
    }
    if has_mer:
        ts["minecraft:texture_set"]["metalness_emissive_roughness"] = f"{stem}_mer"
    if has_normal:
        ts["minecraft:texture_set"]["normal"] = f"{stem}_normal"
    write_json_nobom(dst_base_no_ext.parent / f"{stem}.texture_set.json", ts)

def build_grass_sides(src_tex: Path, blocks_out: Path):
    dirt_p = src_tex / "block" / "dirt.png"
    over_p = src_tex / "block" / "grass_block_side_overlay.png"
    top_p  = src_tex / "block" / "grass_block_top.png"
    if not (dirt_p.exists() and over_p.exists()):
        return

    with Image.open(dirt_p) as dim, Image.open(over_p) as oim:
        dirt = transform_rgba(np.asarray(resize_tex(safe_rgba(dim), TARGET_RES), dtype=np.uint8), wrap=True, seed=501).astype(np.float32)
        over = transform_rgba(np.asarray(resize_tex(safe_rgba(oim), TARGET_RES), dtype=np.uint8), wrap=True, seed=509).astype(np.float32)

    mask = over[..., 3:4] / 255.0
    tga_rgb = dirt[..., :3] * (1.0 - mask) + over[..., :3] * mask
    tga_rgba = np.clip(np.rint(np.concatenate([tga_rgb, over[..., 3:4]], axis=-1)), 0, 255).astype(np.uint8)
    blocks_out.mkdir(parents=True, exist_ok=True)
    Image.fromarray(tga_rgba, mode="RGBA").save(blocks_out / "grass_side.tga", format="TGA")

    tint = np.array([121.0, 192.0, 90.0], dtype=np.float32) / 255.0
    carried_rgb = dirt[..., :3] * (1.0 - mask) + (over[..., :3] * tint) * mask
    carried_rgba = np.clip(np.rint(np.concatenate([carried_rgb, np.full_like(mask, 255.0)], axis=-1)), 0, 255).astype(np.uint8)
    Image.fromarray(carried_rgba, mode="RGBA").save(blocks_out / "grass_side_carried.png", format="PNG", compress_level=5)

    dn_p, on_p = dirt_p.with_name("dirt_n.png"), over_p.with_name("grass_block_side_overlay_n.png")
    ds_p, os_p = dirt_p.with_name("dirt_s.png"), over_p.with_name("grass_block_side_overlay_s.png")
    has_n = dn_p.exists() and on_p.exists()
    has_s = ds_p.exists() and os_p.exists()
    m_bool = (mask[..., 0] >= 0.45)[..., None]

    if has_n:
        with Image.open(dn_p) as dnim, Image.open(on_p) as onim:
            gn = np.where(m_bool, labpbr_n_to_bedrock_normal(onim, TARGET_RES, wrap=True, seed=521), labpbr_n_to_bedrock_normal(dnim, TARGET_RES, wrap=True, seed=523))
        for stem in ("grass_side", "grass_side_carried"):
            Image.fromarray(gn, mode="RGB").save(blocks_out / f"{stem}_normal.png", format="PNG", compress_level=5)
    if has_s:
        with Image.open(ds_p) as dsim, Image.open(os_p) as osim:
            gm = np.where(m_bool, labpbr_s_to_bedrock_mer(osim, TARGET_RES, wrap=True, seed=541), labpbr_s_to_bedrock_mer(dsim, TARGET_RES, wrap=True, seed=547))
        for stem in ("grass_side", "grass_side_carried"):
            Image.fromarray(gm, mode="RGB").save(blocks_out / f"{stem}_mer.png", format="PNG", compress_level=5)

    write_texture_set(blocks_out / "grass_side", has_s, has_n, color_name="grass_side")
    write_texture_set(blocks_out / "grass_side_carried", has_s, has_n)

    if top_p.exists():
        with Image.open(top_p) as tim:
            top_arr = transform_rgba(np.asarray(resize_tex(safe_rgba(tim), TARGET_RES), dtype=np.uint8), wrap=True, seed=557).astype(np.float32)
        tc_rgb = np.clip(np.rint(top_arr[..., :3] * tint), 0, 255).astype(np.uint8)
        tc_rgba = np.concatenate([tc_rgb, np.full((TARGET_RES, TARGET_RES, 1), 255, dtype=np.uint8)], axis=-1)
        Image.fromarray(tc_rgba, mode="RGBA").save(blocks_out / "grass_carried.png", format="PNG", compress_level=5)
        tn_p, ts_p = top_p.with_name("grass_block_top_n.png"), top_p.with_name("grass_block_top_s.png")
        if tn_p.exists():
            with Image.open(tn_p) as tnim:
                Image.fromarray(labpbr_n_to_bedrock_normal(tnim, TARGET_RES, wrap=True, seed=563), mode="RGB").save(blocks_out / "grass_carried_normal.png", format="PNG", compress_level=5)
        if ts_p.exists():
            with Image.open(ts_p) as tsim:
                Image.fromarray(labpbr_s_to_bedrock_mer(tsim, TARGET_RES, wrap=True, seed=569), mode="RGB").save(blocks_out / "grass_carried_mer.png", format="PNG", compress_level=5)
        write_texture_set(blocks_out / "grass_carried", ts_p.exists(), tn_p.exists())

def build_leaves_pbr(src_tex: Path, base_blocks_out: Path, fast_blocks_out: Path):
    leaf_sources = {
        "acacia_leaves": ["leaves_acacia"],
        "azalea_leaves": ["azalea_leaves"],
        "flowering_azalea_leaves": ["azalea_leaves_flowers"],
        "birch_leaves": ["leaves_birch"],
        "cherry_blossom_leaves": ["cherry_leaves"],
        "jungle_leaves": ["leaves_jungle"],
        "mangrove_leaves": ["mangrove_leaves"],
        "oak_leaves": ["leaves_oak", "leaves_big_oak"],
        "spruce_leaves": ["leaves_spruce"],
    }
    def_n = np.dstack([np.full((TARGET_RES, TARGET_RES), 128, np.uint8), np.full((TARGET_RES, TARGET_RES), 128, np.uint8), np.full((TARGET_RES, TARGET_RES), 255, np.uint8)])

    for folder_name, bedrock_names in leaf_sources.items():
        folder = src_tex / "block" / folder_name
        if not folder.exists():
            continue
        variants = sorted([p for p in folder.glob("*.png") if not p.stem.endswith("_n") and not p.stem.endswith("_s")])
        if not variants:
            continue

        layers_c, layers_n, layers_m = [], [], []
        for i, vp in enumerate(variants):
            sd = stem_seed(f"{folder_name}_{i}")
            with Image.open(vp) as im:
                c_raw = np.asarray(resize_tex(safe_rgba(im), TARGET_RES), dtype=np.uint8)
                layers_c.append(transform_rgba(c_raw, wrap=True, binary_alpha=False, seed=sd))
            np_p, sp_p = vp.with_name(f"{vp.stem}_n.png"), vp.with_name(f"{vp.stem}_s.png")
            if np_p.exists():
                with Image.open(np_p) as nim:
                    layers_n.append(labpbr_n_to_bedrock_normal(nim, TARGET_RES, wrap=True, seed=sd + 11))
            else:
                layers_n.append(def_n.copy())
            if sp_p.exists():
                with Image.open(sp_p) as sim:
                    layers_m.append(labpbr_s_to_bedrock_mer(sim, TARGET_RES, wrap=True, seed=sd + 29))
            else:
                layers_m.append(np.dstack([np.zeros((TARGET_RES, TARGET_RES), np.uint8), np.zeros((TARGET_RES, TARGET_RES), np.uint8), np.full((TARGET_RES, TARGET_RES), 210, np.uint8)]))

        opaque_pts = layers_c[0][layers_c[0][..., 3] >= 120][:, :3]
        mean_rgb = opaque_pts.mean(axis=0) if len(opaque_pts) > 0 else np.array([90.0, 90.0, 90.0])
        shadow_rgb = np.clip(np.rint(mean_rgb * 0.42), 0, 255).astype(np.uint8)

        cut_c = np.zeros((TARGET_RES, TARGET_RES, 4), dtype=np.uint8)
        cut_n = def_n.copy()
        cut_m = np.dstack([np.zeros((TARGET_RES, TARGET_RES), np.uint8), np.zeros((TARGET_RES, TARGET_RES), np.uint8), np.full((TARGET_RES, TARGET_RES), 215, np.uint8)])

        for idx, rot_k, sy, sx, shade in [(0, 2, TARGET_RES // 2, TARGET_RES // 2, 0.78), (min(1, len(layers_c) - 1), 0, 0, 0, 1.00)]:
            lc = np.roll(np.rot90(layers_c[idx], k=rot_k), shift=(sy, sx), axis=(0, 1))
            ln = np.roll(rotate_normal_90(layers_n[idx], rot_k), shift=(sy, sx), axis=(0, 1))
            lm = np.roll(np.rot90(layers_m[idx], k=rot_k), shift=(sy, sx), axis=(0, 1))
            hit = lc[..., 3] >= 115
            shaded_rgb = np.clip(np.rint(lc[..., :3].astype(np.float32) * shade), 0, 255).astype(np.uint8)
            cut_c[..., :3] = np.where(hit[..., None], shaded_rgb, cut_c[..., :3])
            cut_c[..., 3]  = np.where(hit, 255, cut_c[..., 3])
            cut_n = np.where(hit[..., None], ln, cut_n)
            cut_m = np.where(hit[..., None], lm, cut_m)

        opq_c = np.empty((TARGET_RES, TARGET_RES, 4), dtype=np.uint8)
        opq_c[..., :3] = shadow_rgb
        opq_c[..., 3] = 255
        opq_n = def_n.copy()
        opq_m = np.dstack([np.zeros((TARGET_RES, TARGET_RES), np.uint8), np.zeros((TARGET_RES, TARGET_RES), np.uint8), np.full((TARGET_RES, TARGET_RES), 225, np.uint8)])

        opq_passes = [
            (0, 1, TARGET_RES // 3, (2 * TARGET_RES) // 3, 0.58),
            (min(1, len(layers_c) - 1), 3, (2 * TARGET_RES) // 3, TARGET_RES // 3, 0.72),
            (min(2, len(layers_c) - 1), 2, TARGET_RES // 2, TARGET_RES // 2, 0.86),
            (0, 0, 0, 0, 1.00),
        ]
        for idx, rot_k, sy, sx, shade in opq_passes:
            lc = np.roll(np.rot90(layers_c[idx], k=rot_k), shift=(sy, sx), axis=(0, 1))
            ln = np.roll(rotate_normal_90(layers_n[idx], rot_k), shift=(sy, sx), axis=(0, 1))
            lm = np.roll(np.rot90(layers_m[idx], k=rot_k), shift=(sy, sx), axis=(0, 1))
            hit = lc[..., 3] >= 110
            shaded_rgb = np.clip(np.rint(lc[..., :3].astype(np.float32) * shade), 0, 255).astype(np.uint8)
            opq_c[..., :3] = np.where(hit[..., None], shaded_rgb, opq_c[..., :3])
            opq_n = np.where(hit[..., None], ln, opq_n)
            opq_m = np.where(hit[..., None], lm, opq_m)

        base_blocks_out.mkdir(parents=True, exist_ok=True)
        fast_blocks_out.mkdir(parents=True, exist_ok=True)

        for bname in bedrock_names:
            targets = [
                (base_blocks_out, bname, cut_c, cut_n, cut_m),
                (base_blocks_out, f"{bname}_opaque", opq_c, opq_n, opq_m),
                (fast_blocks_out, bname, opq_c, opq_n, opq_m),
                (fast_blocks_out, f"{bname}_opaque", opq_c, opq_n, opq_m),
            ]
            for out_dir, stem, cc, cn, cm in targets:
                Image.fromarray(cc, mode="RGBA").save(out_dir / f"{stem}.png", format="PNG", compress_level=5)
                Image.fromarray(cn, mode="RGB").save(out_dir / f"{stem}_normal.png", format="PNG", compress_level=5)
                Image.fromarray(cm, mode="RGB").save(out_dir / f"{stem}_mer.png", format="PNG", compress_level=5)
                write_texture_set(out_dir / stem, True, True)
