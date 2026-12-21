# Mifjpn-x128-bedrock-texture

128x128 Deferred / Vibrant Visuals PBR Resource Pack (`_mer` + `_normal` + `.texture_set.json`) and Zero-Overdraw Opaque `FastLeaves` overlay for **Minecraft Bedrock Edition 26.0+** (`min_engine_version: 1.26.0`).

## Contents
- `Mifjpn-x128-Texture.mcpack` / `Mifjpn-x128-Texture/` — Base 128x PBR resource pack
- `Mifjpn-x128-FastLeaves.mcpack` / `Mifjpn-x128-FastLeaves/` — 128x opaque PBR leaf overlay
- `pbr_filter.py` — 2D Gaussian filter, tonal grading, LabPBR normal/MER conversion, procedural icon synthesis
- `pbr_mappings.py` — Bedrock 26.0+ block/item/entity texture mapping definitions
- `pbr_foliage.py` — Biome-masked `grass_side.tga` and multi-layer PBR foliage builders
- `build_x128_bedrock.py` — Multi-threaded build & verification runner

## Recommended Load Order (Top to Bottom)
1. `Mifjpn-PT-Bedrock-Shader.mcpack`
2. `Mifjpn-x128-FastLeaves.mcpack` (Optional)
3. `Mifjpn-x128-Texture.mcpack`
