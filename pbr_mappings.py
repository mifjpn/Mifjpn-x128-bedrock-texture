COLOR_MAP = {
    "white": "white", "orange": "orange", "magenta": "magenta", "light_blue": "light_blue",
    "yellow": "yellow", "lime": "lime", "pink": "pink", "gray": "gray", "light_gray": "silver",
    "cyan": "cyan", "purple": "purple", "blue": "blue", "brown": "brown", "green": "green",
    "red": "red", "black": "black",
}

DEEPSLATE_SET = {
    "deepslate", "deepslate_top", "cobbled_deepslate", "polished_deepslate",
    "deepslate_bricks", "cracked_deepslate_bricks", "deepslate_tiles",
    "cracked_deepslate_tiles", "chiseled_deepslate",
    "deepslate_coal_ore", "deepslate_iron_ore", "deepslate_copper_ore",
    "deepslate_gold_ore", "deepslate_redstone_ore", "deepslate_emerald_ore",
    "deepslate_lapis_ore", "deepslate_diamond_ore",
}

CANDLE_SET = {
    "candle", "candle_lit",
    *[f"{c}_candle" for c in COLOR_MAP],
    *[f"{c}_candle_lit" for c in COLOR_MAP],
}

HUGE_FUNGUS_MAP = {
    "crimson_planks": "huge_fungus/crimson_planks",
    "crimson_stem": "huge_fungus/crimson_log_side",
    "crimson_stem_top": "huge_fungus/crimson_log_top",
    "stripped_crimson_stem": "huge_fungus/stripped_crimson_stem_side",
    "stripped_crimson_stem_top": "huge_fungus/stripped_crimson_stem_top",
    "crimson_door_bottom": "huge_fungus/crimson_door_lower",
    "crimson_door_top": "huge_fungus/crimson_door_upper",
    "crimson_trapdoor": "huge_fungus/crimson_trapdoor",
    "warped_planks": "huge_fungus/warped_planks",
    "warped_stem": "huge_fungus/warped_stem_side",
    "warped_stem_top": "huge_fungus/warped_stem_top",
    "stripped_warped_stem": "huge_fungus/stripped_warped_stem_side",
    "stripped_warped_stem_top": "huge_fungus/stripped_warped_stem_top",
    "warped_door_bottom": "huge_fungus/warped_door_lower",
    "warped_door_top": "huge_fungus/warped_door_upper",
    "warped_trapdoor": "huge_fungus/warped_trapdoor",
}

BLOCK_MULTI_MAP = {
    "kelp_plant": ["kelp_a", "kelp_b", "kelp_c", "kelp_d"],
    "tall_seagrass_bottom": ["seagrass_doubletall_bottom_a", "seagrass_doubletall_bottom_b"],
    "tall_seagrass_top": ["seagrass_doubletall_top_a", "seagrass_doubletall_top_b"],
    "seagrass": ["seagrass", "seagrass_carried"],
    "bamboo_large_leaves": ["bamboo_leaf", "bamboo_large_leaves"],
    "bamboo_small_leaves": ["bamboo_small_leaf", "bamboo_small_leaves"],
}

BLOCK_DIRECT_MAP = {
    "oak_planks": "planks_oak", "spruce_planks": "planks_spruce", "birch_planks": "planks_birch",
    "jungle_planks": "planks_jungle", "acacia_planks": "planks_acacia", "dark_oak_planks": "planks_big_oak",
    "oak_log": "log_oak", "oak_log_top": "log_oak_top",
    "spruce_log": "log_spruce", "spruce_log_top": "log_spruce_top",
    "birch_log": "log_birch", "birch_log_top": "log_birch_top",
    "jungle_log": "log_jungle", "jungle_log_top": "log_jungle_top",
    "acacia_log": "log_acacia", "acacia_log_top": "log_acacia_top",
    "dark_oak_log": "log_big_oak", "dark_oak_log_top": "log_big_oak_top",
    "cherry_log": "cherry_log_side", "stripped_cherry_log": "stripped_cherry_log_side",
    "mangrove_log": "mangrove_log_side", "stripped_mangrove_log": "stripped_mangrove_log_side",
    "oak_door_bottom": "door_wood_lower", "oak_door_top": "door_wood_upper",
    "spruce_door_bottom": "door_spruce_lower", "spruce_door_top": "door_spruce_upper",
    "birch_door_bottom": "door_birch_lower", "birch_door_top": "door_birch_upper",
    "jungle_door_bottom": "door_jungle_lower", "jungle_door_top": "door_jungle_upper",
    "acacia_door_bottom": "door_acacia_lower", "acacia_door_top": "door_acacia_upper",
    "dark_oak_door_bottom": "door_dark_oak_lower", "dark_oak_door_top": "door_dark_oak_upper",
    "iron_door_bottom": "door_iron_lower", "iron_door_top": "door_iron_upper",
    "oak_trapdoor": "trapdoor",
    "andesite": "stone_andesite", "polished_andesite": "stone_andesite_smooth",
    "diorite": "stone_diorite", "polished_diorite": "stone_diorite_smooth",
    "granite": "stone_granite", "polished_granite": "stone_granite_smooth",
    "stone_bricks": "stonebrick", "mossy_stone_bricks": "stonebrick_mossy",
    "cracked_stone_bricks": "stonebrick_cracked", "chiseled_stone_bricks": "stonebrick_carved",
    "mossy_cobblestone": "cobblestone_mossy", "bricks": "brick",
    "nether_bricks": "nether_brick", "red_nether_bricks": "red_nether_brick",
    "nether_quartz_ore": "quartz_ore",
    "chiseled_quartz_block": "quartz_block_chiseled",
    "chiseled_quartz_block_top": "quartz_block_chiseled_top",
    "quartz_pillar": "quartz_block_lines", "quartz_pillar_top": "quartz_block_lines_top",
    "sandstone": "sandstone_normal", "cut_sandstone": "sandstone_smooth", "chiseled_sandstone": "sandstone_carved",
    "red_sandstone": "red_sandstone_normal", "cut_red_sandstone": "red_sandstone_smooth", "chiseled_red_sandstone": "red_sandstone_carved",
    "smooth_stone": "stone_slab_top", "smooth_stone_slab_side": "stone_slab_side",
    "prismarine": "prismarine_rough", "dark_prismarine": "prismarine_dark",
    "end_stone_bricks": "end_bricks", "terracotta": "hardened_clay",
    "grass_block_top": "grass_top", "grass_block_snow": "grass_side_snowed",
    "podzol_top": "dirt_podzol_top", "podzol_side": "dirt_podzol_side",
    "rooted_dirt": "dirt_with_roots",
    "farmland": "farmland_dry", "farmland_moist": "farmland_wet",
    "packed_ice": "ice_packed", "wet_sponge": "sponge_wet", "slime_block": "slime",
    "short_grass": "tallgrass", "grass": "tallgrass",
    "tall_grass_bottom": "double_plant_grass_bottom", "tall_grass_top": "double_plant_grass_top",
    "large_fern_bottom": "double_plant_fern_bottom", "large_fern_top": "double_plant_fern_top",
    "sunflower_bottom": "double_plant_sunflower_bottom", "sunflower_top": "double_plant_sunflower_top",
    "sunflower_front": "double_plant_sunflower_front", "sunflower_back": "double_plant_sunflower_back",
    "lilac_bottom": "double_plant_syringa_bottom", "lilac_top": "double_plant_syringa_top",
    "rose_bush_bottom": "double_plant_rose_bottom", "rose_bush_top": "double_plant_rose_top",
    "peony_bottom": "double_plant_paeonia_bottom", "peony_top": "double_plant_paeonia_top",
    "dandelion": "flower_dandelion", "poppy": "flower_rose", "blue_orchid": "flower_blue_orchid",
    "allium": "flower_allium", "azure_bluet": "flower_houstonia",
    "red_tulip": "flower_tulip_red", "orange_tulip": "flower_tulip_orange",
    "white_tulip": "flower_tulip_white", "pink_tulip": "flower_tulip_pink",
    "oxeye_daisy": "flower_oxeye_daisy", "cornflower": "flower_cornflower",
    "lily_of_the_valley": "flower_lily_of_the_valley", "wither_rose": "flower_wither_rose",
    "brown_mushroom": "mushroom_brown", "red_mushroom": "mushroom_red",
    "brown_mushroom_block": "mushroom_block_skin_brown", "red_mushroom_block": "mushroom_block_skin_red",
    "mushroom_stem": "mushroom_block_skin_stem",
    "sugar_cane": "reeds", "cobweb": "web", "dead_bush": "deadbush", "lily_pad": "waterlily",
    "bamboo_stalk": "bamboo_stem", "bamboo_stage0": "bamboo_sapling",
    "crimson_nylium": "crimson_nylium_top", "warped_nylium": "warped_nylium_top",
    "weeping_vines": "weeping_vines_bottom",
    "twisting_vines": "twisting_vines_bottom", "twisting_vines_plant": "twisting_vines_base",
    "cave_vines": "cave_vines_head", "cave_vines_lit": "cave_vines_head_berries",
    "cave_vines_plant": "cave_vines_body", "cave_vines_plant_lit": "cave_vines_body_berries",
    "kelp": "kelp_top",
    "torch": "torch_on", "redstone_torch": "redstone_torch_on",
    "redstone_lamp": "redstone_lamp_off",
    "redstone_dust_dot": "redstone_dust_cross", "redstone_dust_line0": "redstone_dust_line",
    "chain_lantern": "lantern", "soul_chain_lantern": "soul_lantern",
    "note_block": "noteblock", "spawner": "mob_spawner",
    "furnace_front": "furnace_front_off",
    "blast_furnace_front": "blast_furnace_front_off",
    "smoker_front": "smoker_front_off",
    "dispenser_front": "dispenser_front_horizontal",
    "dropper_front": "dropper_front_horizontal",
    "piston_top": "piston_top_normal",
    "rail": "rail_normal", "powered_rail": "rail_golden",
    "detector_rail": "rail_detector", "activator_rail": "rail_activator",
    "repeater": "repeater_off", "comparator": "comparator_off",
    "end_portal_frame_top": "endframe_top", "end_portal_frame_side": "endframe_side",
    "end_portal_frame_eye": "endframe_eye",
    "carved_pumpkin": "pumpkin_face_off", "jack_o_lantern": "pumpkin_face_on",
    "beehive_end": "beehive_top",
    "anvil_lower": "anvil_base", "anvil_upper": "anvil_top_damaged_0",
    "anvil_upper_chipped": "anvil_top_damaged_1", "anvil_upper_damaged": "anvil_top_damaged_2",
    "nether_portal": "portal",
}

for crop, count in [("carrots", 4), ("potatoes", 4), ("beetroots", 4), ("nether_wart", 3), ("cocoa", 3)]:
    for st in range(count):
        BLOCK_DIRECT_MAP[f"{crop}_stage{st}"] = f"{crop}_stage_{st}"

for j_coral, b_coral in [("tube", "blue"), ("brain", "pink"), ("bubble", "purple"), ("fire", "red"), ("horn", "yellow")]:
    BLOCK_DIRECT_MAP[f"{j_coral}_coral_block"] = f"coral_{b_coral}"
    BLOCK_DIRECT_MAP[f"dead_{j_coral}_coral_block"] = f"coral_{b_coral}_dead"
    BLOCK_DIRECT_MAP[f"{j_coral}_coral"] = f"coral_plant_{b_coral}"
    BLOCK_DIRECT_MAP[f"dead_{j_coral}_coral"] = f"coral_plant_{b_coral}_dead"
    BLOCK_DIRECT_MAP[f"{j_coral}_coral_fan"] = f"coral_fan_{b_coral}"
    BLOCK_DIRECT_MAP[f"dead_{j_coral}_coral_fan"] = f"coral_fan_{b_coral}_dead"

for jcol, bcol in COLOR_MAP.items():
    BLOCK_DIRECT_MAP[f"{jcol}_wool"] = f"wool_colored_{bcol}"
    BLOCK_DIRECT_MAP[f"{jcol}_concrete"] = f"concrete_{bcol}"
    BLOCK_DIRECT_MAP[f"{jcol}_concrete_powder"] = f"concrete_powder_{bcol}"
    BLOCK_DIRECT_MAP[f"{jcol}_terracotta"] = f"hardened_clay_stained_{bcol}"
    BLOCK_DIRECT_MAP[f"{jcol}_glazed_terracotta"] = f"glazed_terracotta_{bcol}"
    BLOCK_DIRECT_MAP[f"{jcol}_stained_glass"] = f"glass_{bcol}"
    BLOCK_DIRECT_MAP[f"{jcol}_stained_glass_pane_top"] = f"glass_pane_top_{bcol}"

ITEM_DIRECT_MAP = {
    "oak_door": "door_wood", "iron_door": "door_iron",
    "spruce_door": "door_spruce", "birch_door": "door_birch",
    "jungle_door": "door_jungle", "acacia_door": "door_acacia",
    "dark_oak_door": "door_dark_oak",
    "oak_sign": "sign", "dark_oak_sign": "darkoak_sign",
    "golden_apple": "apple_golden", "golden_carrot": "carrot_golden",
    "baked_potato": "potato_baked", "poisonous_potato": "potato_poisonous",
    "melon_slice": "melon", "glistering_melon_slice": "melon_speckled",
    "wheat_seeds": "seeds_wheat", "pumpkin_seeds": "seeds_pumpkin", "melon_seeds": "seeds_melon",
    "redstone": "redstone_dust", "slime_ball": "slimeball", "fire_charge": "fireball",
    "lapis_lazuli": "dye_powder_blue", "cocoa_beans": "dye_powder_brown",
}

SKIP_PREFIXES = (
    "rail_layer", "rail_corner_layer", "powered_rail_layer",
    "detector_rail_layer", "activator_rail_layer", "item_frame_frame",
)
SKIP_EXACT = {"grass_block_side_overlay", "redstone_dust_line1", "beehive_back"}

CUTOUT_KEYWORDS = (
    "flower", "tulip", "orchid", "allium", "bluet", "daisy", "dandelion",
    "poppy", "rose", "lily", "fern", "grass", "sapling", "stage", "roots",
    "sprouts", "fungus", "vines", "cane", "kelp", "seagrass", "petals",
    "dripleaf", "bush", "mushroom", "coral",
)
SOLID_EXCEPTIONS = ("block", "nylium", "dirt", "path", "snow")

def map_block_dest(stem: str) -> list[str]:
    if stem in SKIP_EXACT or stem.endswith("_pot") or any(stem.startswith(p) for p in SKIP_PREFIXES):
        return []
    if stem in DEEPSLATE_SET:
        return [f"deepslate/{stem}"]
    if stem in CANDLE_SET:
        return [f"candles/{stem}"]
    if stem in HUGE_FUNGUS_MAP:
        return [HUGE_FUNGUS_MAP[stem]]
    if stem in BLOCK_MULTI_MAP:
        return BLOCK_MULTI_MAP[stem]
    if stem in BLOCK_DIRECT_MAP:
        return [BLOCK_DIRECT_MAP[stem]]
    return [stem]

def is_cutout_block(stem: str) -> bool:
    return any(k in stem for k in CUTOUT_KEYWORDS) and not any(x in stem for x in SOLID_EXCEPTIONS)
