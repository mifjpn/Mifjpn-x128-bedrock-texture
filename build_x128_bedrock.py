import uuid
import time
import shutil
import zipfile
import hashlib
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from PIL import Image

from pbr_filter import (
    TARGET_RES, GAUSS_SIGMA, stem_seed, safe_rgba, resize_tex,
    transform_rgba, labpbr_n_to_bedrock_normal, labpbr_s_to_bedrock_mer,
    synthesize_pack_icon,
)
from pbr_mappings import ITEM_DIRECT_MAP, map_block_dest, is_cutout_block
from pbr_foliage import write_json_nobom, write_texture_set, build_grass_sides, build_leaves_pbr

BASE_DIR = Path.cwd()
SRC_TEX = BASE_DIR / "assets" / "minecraft" / "textures"
OUT_BASE = BASE_DIR / "Mifjpn-x128-Texture"
OUT_FAST = BASE_DIR / "Mifjpn-x128-FastLeaves"
MCPACK_BASE = BASE_DIR / "Mifjpn-x128-Texture.mcpack"
MCPACK_FAST = BASE_DIR / "Mifjpn-x128-FastLeaves.mcpack"

def process_single_asset(src_png: Path, dst_no_ext: Path, target_w: int, binary_alpha: bool = False, wrap: bool = True) -> int:
    dst_no_ext.parent.mkdir(parents=True, exist_ok=True)
    sd = stem_seed(dst_no_ext.name)
    with Image.open(src_png) as im:
        rgba_resized = resize_tex(safe_rgba(im), target_w, Image.Resampling.LANCZOS)
        rgba_arr = transform_rgba(np.asarray(rgba_resized, dtype=np.uint8), wrap=wrap, binary_alpha=binary_alpha, seed=sd)
        Image.fromarray(rgba_arr, mode="RGBA").save(dst_no_ext.with_suffix(".png"), format="PNG", compress_level=5)

    n_path = src_png.with_name(f"{src_png.stem}_n.png")
    s_path = src_png.with_name(f"{src_png.stem}_s.png")
    has_n, has_s = n_path.exists(), s_path.exists()

    if has_n:
        with Image.open(n_path) as nim:
            narr = labpbr_n_to_bedrock_normal(nim, target_w, wrap=wrap, seed=sd + 17)
            Image.fromarray(narr, mode="RGB").save(dst_no_ext.parent / f"{dst_no_ext.name}_normal.png", format="PNG", compress_level=5)
    if has_s:
        with Image.open(s_path) as sim:
            marr = labpbr_s_to_bedrock_mer(sim, target_w, wrap=wrap, seed=sd + 43)
            Image.fromarray(marr, mode="RGB").save(dst_no_ext.parent / f"{dst_no_ext.name}_mer.png", format="PNG", compress_level=5)

    write_texture_set(dst_no_ext, has_s, has_n)
    return 1

def package_mcpack(src_dir: Path, mcpack_path: Path):
    if mcpack_path.exists():
        mcpack_path.unlink()
    with zipfile.ZipFile(mcpack_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in sorted(src_dir.rglob("*")):
            if fp.is_file():
                zf.write(fp, fp.relative_to(src_dir).as_posix())

def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    t0 = time.perf_counter()
    assert SRC_TEX.exists(), f"Source textures not found: {SRC_TEX}"

    for d in (OUT_BASE, OUT_FAST):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    with Image.open(SRC_TEX / "block" / "stone.png") as sim:
        src_block_res = sim.size[0]
    entity_scale = TARGET_RES / float(src_block_res)
    print(f"[INFO] Source: {src_block_res}x{src_block_res} -> Target: {TARGET_RES}x{TARGET_RES} | np.pad Gaussian sigma={GAUSS_SIGMA} + TonalGrade + MicroDither + Procedural Icons")

    tasks = []
    blocks_out = OUT_BASE / "textures" / "blocks"
    items_out  = OUT_BASE / "textures" / "items"
    entity_out = OUT_BASE / "textures" / "entity"

    src_block_dir = SRC_TEX / "block"
    for p in sorted(src_block_dir.glob("*.png")):
        if p.stem.endswith("_n") or p.stem.endswith("_s"):
            continue
        cut = is_cutout_block(p.stem)
        for rel in map_block_dest(p.stem):
            tasks.append((p, blocks_out / rel, TARGET_RES, cut, True))

    melon_dir = src_block_dir / "melon"
    if melon_dir.exists():
        for mstem in ("melon_side", "melon_top"):
            mp = melon_dir / f"{mstem}.png"
            if mp.exists():
                tasks.append((mp, blocks_out / mstem, TARGET_RES, False, True))

    for idir_name in ("item", "items"):
        src_item_dir = SRC_TEX / idir_name
        if not src_item_dir.exists():
            continue
        for p in sorted(src_item_dir.glob("*.png")):
            if p.stem.endswith("_n") or p.stem.endswith("_s"):
                continue
            bstem = ITEM_DIRECT_MAP.get(p.stem, p.stem)
            tasks.append((p, items_out / bstem, TARGET_RES, False, False))
            if bstem == "barrier":
                tasks.append((p, blocks_out / "barrier", TARGET_RES, False, False))

    ent_src = SRC_TEX / "entity"
    if ent_src.exists():
        def add_ent(sp: Path, dp: Path):
            if sp.exists():
                with Image.open(sp) as eim:
                    tw = max(16, int(round(eim.size[0] * entity_scale)))
                tasks.append((sp, dp, tw, False, False))

        add_ent(ent_src / "enchanting_table_book.png", entity_out / "enchanting_table_book")
        add_ent(ent_src / "beacon_beam.png", entity_out / "beacon_beam")
        add_ent(ent_src / "end_crystal" / "end_crystal.png", entity_out / "end_crystal" / "end_crystal")

        if (ent_src / "bed").exists():
            for p in sorted((ent_src / "bed").glob("*.png")):
                if not (p.stem.endswith("_n") or p.stem.endswith("_s")):
                    add_ent(p, entity_out / "bed" / ("silver" if p.stem == "light_gray" else p.stem))

        if (ent_src / "shulker").exists():
            for p in sorted((ent_src / "shulker").glob("*.png")):
                if not (p.stem.endswith("_n") or p.stem.endswith("_s")):
                    bstem = "shulker_undyed" if p.stem == "shulker" else ("shulker_silver" if p.stem == "shulker_light_gray" else p.stem)
                    add_ent(p, entity_out / "shulker" / bstem)

        if (ent_src / "signs").exists():
            classic_sign_map = {
                "oak": "sign", "spruce": "spruce_sign", "birch": "birch_sign",
                "jungle": "jungle_sign", "acacia": "acacia_sign", "dark_oak": "darkoak_sign",
            }
            for p in sorted((ent_src / "signs").glob("*.png")):
                if not (p.stem.endswith("_n") or p.stem.endswith("_s")):
                    if p.stem in classic_sign_map:
                        add_ent(p, entity_out / "sign" / classic_sign_map[p.stem])
                    else:
                        add_ent(p, entity_out / "signs" / p.stem)

    workers = min(16, (os.cpu_count() or 4) * 2)
    converted = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(process_single_asset, *t) for t in tasks]
        for fut in as_completed(futs):
            converted += fut.result()

    build_grass_sides(SRC_TEX, blocks_out)
    build_leaves_pbr(SRC_TEX, blocks_out, OUT_FAST / "textures" / "blocks")

    synthesize_pack_icon(OUT_BASE / "pack_icon.png", variant="base")
    synthesize_pack_icon(OUT_FAST / "pack_icon.png", variant="leaves")

    write_json_nobom(OUT_BASE / "manifest.json", {
        "format_version": 2,
        "header": {
            "name": "Mifjpn x128 PBR Texture",
            "description": "128x128 Deferred/Vibrant Visuals PBR Resource Pack (_mer + _normal) for Bedrock 26.0+",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.x128.bedrock.texture.header.v1")),
            "version": [1, 0, 0],
            "min_engine_version": [1, 26, 0]
        },
        "modules": [{"type": "resources", "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.x128.bedrock.texture.module.v1")), "version": [1, 0, 0]}],
        "capabilities": ["pbr"]
    })

    write_json_nobom(OUT_FAST / "manifest.json", {
        "format_version": 2,
        "header": {
            "name": "Mifjpn x128 FastLeaves (PBR)",
            "description": "128x128 Zero-Overdraw Opaque PBR Leaf Overlay for Mifjpn x128 Texture (Bedrock 26.0+)",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.x128.bedrock.fastleaves.header.v1")),
            "version": [1, 0, 0],
            "min_engine_version": [1, 26, 0]
        },
        "modules": [{"type": "resources", "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.x128.bedrock.fastleaves.module.v1")), "version": [1, 0, 0]}],
        "capabilities": ["pbr"]
    })

    package_mcpack(OUT_BASE, MCPACK_BASE)
    package_mcpack(OUT_FAST, MCPACK_FAST)

    src_hashes = {sha256_file(sp) for sp in SRC_TEX.rglob("*.png")}
    if (BASE_DIR / "pack.png").exists():
        src_hashes.add(sha256_file(BASE_DIR / "pack.png"))

    out_pngs = list(OUT_BASE.rglob("*.png")) + list(OUT_FAST.rglob("*.png"))
    identical = sum(1 for op in out_pngs if sha256_file(op) in src_hashes)

    elapsed = time.perf_counter() - t0
    print(f"[OK] Rebuilt {converted} PBR sets ({len(out_pngs)} PNGs) in {elapsed:.2f}s")
    print(f"[VERIFY] Source-identical PNG count: {identical} / {len(out_pngs)}")
    print(f"  -> {MCPACK_BASE.name}: {MCPACK_BASE.stat().st_size / (1024*1024):.2f} MB")
    print(f"  -> {MCPACK_FAST.name}: {MCPACK_FAST.stat().st_size / (1024*1024):.2f} MB")

if __name__ == "__main__":
    main()
