#!/usr/bin/env python3
"""Generate Aether: Reinos de la Aurora and its Minefade 1.1.16 shader profile."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/mfmod_v1/aether_aurora"
DATA = SOURCE / "data"
TEXTURES = SOURCE / "assets/textures"
SHADERS = ROOT / "examples/shaders"
DIST = ROOT / "dist"
PACKAGE = DIST / "Minefade-Aether-Aurora-1.0.0.mfmod"
PROFILE = SHADERS / "minefade_aurora_boreal.mfshader"
PROFILE_OUTPUT = DIST / "Minefade-Aurora-Boreal.mfshader"


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def save_rgba(name: str, data: bytes) -> None:
    if len(data) != 16 * 16 * 4:
        raise ValueError(f"{name}: expected exactly 1024 RGBA bytes")
    TEXTURES.mkdir(parents=True, exist_ok=True)
    (TEXTURES / name).write_bytes(data)


def block_texture(seed: int, base: tuple[int, int, int], accent: tuple[int, int, int],
                  glow: tuple[int, int, int], pattern: str) -> bytes:
    rng = random.Random(seed)
    pixels = bytearray()
    for y in range(16):
        for x in range(16):
            noise = rng.random()
            if pattern == "ore":
                vein = (x * 3 + y * 5 + seed) % 11 in (0, 1) or (x * 7 - y * 2 + seed) % 17 == 0
                color = accent if vein else (glow if noise > 0.91 else base)
            elif pattern == "crystal":
                edge = x in (0, 15) or y in (0, 15)
                color = glow if edge else (accent if (x + y + seed) % 7 < 2 else base)
            elif pattern == "moss":
                color = glow if noise > 0.82 and (x + y) % 3 == 0 else (accent if noise > 0.50 else base)
            else:
                crack = (x * 5 + y * 3 + seed) % 19 == 0 or (x - y + seed) % 23 == 0
                color = accent if crack else (glow if noise > 0.95 else base)
            shade = 0.88 if (x + y) % 5 == 0 else 1.0
            pixels.extend(max(0, min(255, int(channel * shade))) for channel in color)
            pixels.append(255)
    return bytes(pixels)


def make_icon(kind: str, palette: tuple[tuple[int, int, int], ...]) -> bytes:
    grid = [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]
    main, highlight, shadow = palette

    def put(x: int, y: int, color: tuple[int, int, int]) -> None:
        if 0 <= x < 16 and 0 <= y < 16:
            grid[y][x] = (*color, 255)

    def line(x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int]) -> None:
        dx, sx = abs(x1 - x0), 1 if x0 < x1 else -1
        dy, sy, error = -abs(y1 - y0), (1 if y0 < y1 else -1), abs(x1 - x0) - abs(y1 - y0)
        while True:
            put(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            doubled = 2 * error
            if doubled >= dy:
                error += dy
                x0 += sx
            if doubled <= dx:
                error += dx
                y0 += sy

    if kind == "gem":
        points = [(7, 2), (10, 4), (12, 8), (8, 13), (4, 10), (3, 6)]
        for index, (x, y) in enumerate(points):
            line(x, y, *points[(index + 1) % len(points)], shadow)
        for y in range(4, 12):
            for x in range(5, 11):
                if abs(x - 8) + abs(y - 8) <= 5:
                    put(x, y, highlight if (x + y) % 3 else main)
        put(7, 5, highlight); put(8, 4, highlight)
    elif kind == "ingot":
        for y in range(6, 11):
            for x in range(3, 13):
                put(x, y, highlight if (x + y) % 4 == 0 else main)
        line(3, 6, 12, 6, highlight); line(2, 10, 13, 10, shadow)
    elif kind == "dust":
        for x, y in [(4, 5), (7, 3), (10, 6), (5, 9), (9, 11), (12, 9), (7, 7)]:
            put(x, y, highlight); put(x + 1, y, main)
        line(3, 12, 5, 10, shadow); line(10, 3, 12, 5, shadow)
    elif kind == "pick":
        line(4, 12, 11, 5, shadow); line(3, 13, 10, 6, main)
        line(2, 4, 12, 4, highlight); line(4, 3, 10, 3, main)
        line(3, 4, 3, 6, main); line(11, 4, 11, 6, main)
    elif kind == "sword":
        line(4, 12, 12, 3, shadow); line(5, 11, 12, 4, highlight)
        line(11, 2, 13, 4, main); line(3, 10, 7, 14, shadow); line(2, 12, 5, 15, main)
    elif kind in ("helm", "chest", "legs", "boots"):
        if kind == "helm":
            for y in range(4, 10):
                for x in range(4, 12): put(x, y, main)
            line(3, 9, 12, 9, shadow); line(4, 4, 11, 4, highlight)
        elif kind == "chest":
            for y in range(4, 12):
                for x in range(4, 12): put(x, y, main)
            line(4, 4, 11, 4, highlight); line(7, 5, 7, 11, shadow)
            line(4, 10, 11, 10, shadow)
        elif kind == "legs":
            for x in range(4, 7):
                for y in range(3, 12): put(x, y, main)
            for x in range(9, 12):
                for y in range(3, 12): put(x, y, main)
            line(7, 4, 8, 11, shadow); line(4, 11, 6, 12, highlight)
            line(9, 11, 11, 12, highlight)
        else:
            for x in range(3, 7):
                for y in range(6, 12): put(x, y, main)
            for x in range(9, 13):
                for y in range(6, 12): put(x, y, main)
            line(3, 11, 7, 11, highlight); line(9, 11, 13, 11, highlight)
            line(4, 5, 11, 5, shadow)
    return bytes(channel for row in grid for pixel in row for channel in pixel)


def generate_textures() -> None:
    blocks = {
        "prism_ore_top.rgba": (11, (42, 53, 70), (70, 228, 231), (152, 255, 244), "ore"),
        "prism_ore_side.rgba": (12, (32, 43, 60), (59, 185, 208), (137, 247, 234), "ore"),
        "prism_ore_bottom.rgba": (13, (27, 36, 54), (45, 132, 169), (99, 207, 215), "ore"),
        "crystal_block_top.rgba": (21, (34, 85, 103), (69, 202, 204), (196, 255, 231), "crystal"),
        "crystal_block_side.rgba": (22, (27, 67, 91), (61, 177, 190), (160, 241, 222), "crystal"),
        "crystal_block_bottom.rgba": (23, (25, 52, 77), (47, 132, 159), (121, 207, 208), "crystal"),
        "runestone_top.rgba": (31, (45, 43, 75), (136, 95, 205), (195, 160, 255), "stone"),
        "runestone_side.rgba": (32, (35, 36, 64), (104, 79, 174), (164, 131, 235), "stone"),
        "runestone_bottom.rgba": (33, (27, 29, 54), (88, 65, 145), (135, 106, 196), "stone"),
        "polished_top.rgba": (41, (46, 71, 83), (74, 144, 157), (138, 210, 205), "stone"),
        "polished_side.rgba": (42, (36, 58, 72), (65, 122, 139), (120, 184, 185), "stone"),
        "polished_bottom.rgba": (43, (28, 45, 59), (55, 100, 119), (96, 155, 167), "stone"),
        "aurora_moss.rgba": (51, (22, 67, 52), (54, 155, 102), (164, 242, 133), "moss"),
    }
    for name, (seed, base, accent, glow, pattern) in blocks.items():
        save_rgba(name, block_texture(seed, base, accent, glow, pattern))
    icons = {
        "crystal_fragment.rgba": ("gem", ((66, 225, 220), (190, 255, 238), (26, 116, 145))),
        "aether_ingot.rgba": ("ingot", ((66, 171, 171), (189, 246, 210), (35, 93, 110))),
        "runic_dust.rgba": ("dust", ((154, 111, 225), (225, 193, 255), (80, 52, 145))),
        "aether_pickaxe.rgba": ("pick", ((83, 189, 183), (224, 248, 226), (73, 88, 111))),
        "aether_blade.rgba": ("sword", ((94, 204, 204), (232, 255, 239), (58, 75, 111))),
        "aurora_helm.rgba": ("helm", ((71, 169, 172), (217, 249, 223), (45, 71, 99))),
        "aurora_chest.rgba": ("chest", ((65, 151, 162), (203, 243, 218), (44, 67, 92))),
        "aurora_leggings.rgba": ("legs", ((71, 144, 163), (191, 232, 215), (42, 63, 91))),
        "aurora_boots.rgba": ("boots", ((72, 166, 164), (211, 244, 220), (43, 67, 92))),
    }
    for name, (kind, palette) in icons.items():
        save_rgba(name, make_icon(kind, palette))


def generate_source() -> None:
    for directory in (DATA, TEXTURES, SHADERS, DIST):
        directory.mkdir(parents=True, exist_ok=True)
    manifest = {
        "format": "MFMod", "format_version": 1,
        "id": "aether_aurora_realms", "name": "Aether: Reinos de la Aurora",
        "version": "1.0.0", "engine": {"min": "1.1.5", "max": "1.1.99"},
        "api": {"min": 1, "max": 1}, "scope": "world",
        "author": "Minefade Community",
        "description": "Exploración con menas prismáticas, armadura de aurora, herramientas rúnicas, una gruta nueva y santuarios antiguos.",
        "license": "MIT", "modules": [{"type": "data", "path": "data/"}, {"type": "assets", "path": "assets/"}],
        "dependencies": [], "conflicts": [], "load_after": [],
        "capabilities": ["blocks", "biomes", "events", "items", "recipes", "structures", "textures"],
        "permissions": [], "files": {}
    }
    write_json(SOURCE / "manifest.json", manifest)
    blocks = [
        {"id": "aether:prism_ore", "name": "Mena prismática", "shape": "cube", "tool": "pickaxe", "sound": "stone", "hardness": 4.2, "stack_limit": 64, "light_level": 3, "drop": {"id": "aether:crystal_fragment", "min": 1, "max": 2, "chance": 0.9}, "textures": {"top": "assets/textures/prism_ore_top.rgba", "side": "assets/textures/prism_ore_side.rgba", "bottom": "assets/textures/prism_ore_bottom.rgba"}},
        {"id": "aether:aurora_crystal", "name": "Cristal de aurora", "shape": "cube", "tool": "pickaxe", "sound": "glass", "hardness": 2.8, "stack_limit": 64, "light_level": 11, "transparent": True, "collidable": True, "drop": {"id": "aether:crystal_fragment", "min": 1, "max": 3, "chance": 1.0}, "textures": {"top": "assets/textures/crystal_block_top.rgba", "side": "assets/textures/crystal_block_side.rgba", "bottom": "assets/textures/crystal_block_bottom.rgba"}},
        {"id": "aether:ancient_runestone", "name": "Piedra rúnica antigua", "shape": "cube", "tool": "pickaxe", "sound": "stone", "hardness": 5.0, "stack_limit": 64, "light_level": 1, "drop": {"id": "aether:runic_dust", "min": 1, "max": 1, "chance": 0.55}, "textures": {"top": "assets/textures/runestone_top.rgba", "side": "assets/textures/runestone_side.rgba", "bottom": "assets/textures/runestone_bottom.rgba"}},
        {"id": "aether:polished_aetherstone", "name": "Aeterita pulida", "shape": "cube", "tool": "pickaxe", "sound": "stone", "hardness": 3.0, "stack_limit": 64, "light_level": 0, "drop": {"id": "aether:crystal_fragment", "min": 1, "max": 1, "chance": 0.35}, "textures": {"top": "assets/textures/polished_top.rgba", "side": "assets/textures/polished_side.rgba", "bottom": "assets/textures/polished_bottom.rgba"}},
        {"id": "aether:aurora_moss", "name": "Musgo luminiscente", "shape": "cross_plant", "tool": "none", "sound": "grass", "hardness": 0.2, "stack_limit": 64, "light_level": 7, "transparent": True, "collidable": False, "drop": {"id": "aether:runic_dust", "min": 1, "max": 1, "chance": 0.18}, "textures": {"top": "assets/textures/aurora_moss.rgba", "side": "assets/textures/aurora_moss.rgba", "bottom": "assets/textures/aurora_moss.rgba"}},
    ]
    items = [
        {"id": "aether:crystal_fragment", "name": "Fragmento de cristal", "type": "item", "stack_limit": 64, "icon": "assets/textures/crystal_fragment.rgba"},
        {"id": "aether:aether_ingot", "name": "Lingote de aeterita", "type": "item", "stack_limit": 64, "icon": "assets/textures/aether_ingot.rgba"},
        {"id": "aether:runic_dust", "name": "Polvo rúnico", "type": "item", "stack_limit": 64, "icon": "assets/textures/runic_dust.rgba"},
        {"id": "aether:aether_pickaxe", "name": "Pico de aeterita", "type": "tool", "tool": "pickaxe", "damage": 5.0, "durability": 820, "stack_limit": 1, "icon": "assets/textures/aether_pickaxe.rgba"},
        {"id": "aether:aurora_blade", "name": "Hoja de aurora", "type": "weapon", "tool": "none", "damage": 7.5, "durability": 900, "stack_limit": 1, "icon": "assets/textures/aether_blade.rgba"},
        {"id": "aether:aurora_helmet", "name": "Yelmo de aurora", "type": "armor", "armor_slot": "helmet", "protection": 2, "durability": 430, "stack_limit": 1, "icon": "assets/textures/aurora_helm.rgba"},
        {"id": "aether:aurora_chestplate", "name": "Peto de aurora", "type": "armor", "armor_slot": "chestplate", "protection": 6, "durability": 560, "stack_limit": 1, "icon": "assets/textures/aurora_chest.rgba"},
        {"id": "aether:aurora_leggings", "name": "Grebas de aurora", "type": "armor", "armor_slot": "leggings", "protection": 5, "durability": 530, "stack_limit": 1, "icon": "assets/textures/aurora_leggings.rgba"},
        {"id": "aether:aurora_boots", "name": "Botas de aurora", "type": "armor", "armor_slot": "boots", "protection": 2, "durability": 480, "stack_limit": 1, "icon": "assets/textures/aurora_boots.rgba"},
    ]
    recipes = [
        {"id": "aether:aether_ingot_recipe", "name": "Lingote de aeterita", "station": "furnace", "output": {"id": "aether:aether_ingot", "count": 1}, "ingredients": [{"id": "aether:crystal_fragment", "count": 4}, {"id": "aether:runic_dust", "count": 1}]},
        {"id": "aether:aether_pickaxe_recipe", "name": "Pico de aeterita", "station": "crafting_table", "output": {"id": "aether:aether_pickaxe", "count": 1}, "ingredients": [{"id": "aether:aether_ingot", "count": 3}, {"id": "minecraft:stick", "count": 2}]},
        {"id": "aether:aurora_blade_recipe", "name": "Hoja de aurora", "station": "crafting_table", "output": {"id": "aether:aurora_blade", "count": 1}, "ingredients": [{"id": "aether:aether_ingot", "count": 2}, {"id": "minecraft:stick", "count": 1}]},
        {"id": "aether:aurora_helmet_recipe", "name": "Yelmo de aurora", "station": "crafting_table", "output": {"id": "aether:aurora_helmet", "count": 1}, "ingredients": [{"id": "aether:aether_ingot", "count": 5}]},
        {"id": "aether:aurora_chestplate_recipe", "name": "Peto de aurora", "station": "crafting_table", "output": {"id": "aether:aurora_chestplate", "count": 1}, "ingredients": [{"id": "aether:aether_ingot", "count": 8}]},
        {"id": "aether:aurora_leggings_recipe", "name": "Grebas de aurora", "station": "crafting_table", "output": {"id": "aether:aurora_leggings", "count": 1}, "ingredients": [{"id": "aether:aether_ingot", "count": 7}]},
        {"id": "aether:aurora_boots_recipe", "name": "Botas de aurora", "station": "crafting_table", "output": {"id": "aether:aurora_boots", "count": 1}, "ingredients": [{"id": "aether:aether_ingot", "count": 4}]},
    ]
    biomes = [{"id": "aether:aurora_caverns", "name": "Gruta de la Aurora", "temperature": [-0.25, 0.25], "humidity": [0.58, 1.0], "surface": "aether:polished_aetherstone", "filler": "aether:ancient_runestone"}]
    structures = [{"id": "aether:aurora_shrine", "chance": 0.025, "replace_existing": False, "blocks": [
        {"block": "aether:ancient_runestone", "pos": [-2, 0, -2]}, {"block": "aether:ancient_runestone", "pos": [-2, 0, -1]}, {"block": "aether:ancient_runestone", "pos": [-2, 0, 0]}, {"block": "aether:ancient_runestone", "pos": [-2, 0, 1]}, {"block": "aether:ancient_runestone", "pos": [-2, 0, 2]},
        {"block": "aether:ancient_runestone", "pos": [-1, 0, -2]}, {"block": "aether:polished_aetherstone", "pos": [-1, 0, 0]}, {"block": "aether:ancient_runestone", "pos": [-1, 0, 2]},
        {"block": "aether:ancient_runestone", "pos": [0, 0, -2]}, {"block": "aether:polished_aetherstone", "pos": [0, 0, -1]}, {"block": "aether:aurora_crystal", "pos": [0, 1, 0]}, {"block": "aether:polished_aetherstone", "pos": [0, 0, 1]}, {"block": "aether:ancient_runestone", "pos": [0, 0, 2]},
        {"block": "aether:ancient_runestone", "pos": [1, 0, -2]}, {"block": "aether:polished_aetherstone", "pos": [1, 0, 0]}, {"block": "aether:ancient_runestone", "pos": [1, 0, 2]},
        {"block": "aether:ancient_runestone", "pos": [2, 0, -2]}, {"block": "aether:ancient_runestone", "pos": [2, 0, -1]}, {"block": "aether:ancient_runestone", "pos": [2, 0, 0]}, {"block": "aether:ancient_runestone", "pos": [2, 0, 1]}, {"block": "aether:ancient_runestone", "pos": [2, 0, 2]},
    ]}]
    events = [
        {"id": "aether:prism_ore_echo", "event": "block.break", "block": "aether:prism_ore", "actions": [{"type": "drop_item", "item": "aether:runic_dust", "count": 1, "chance": 0.22}]},
        {"id": "aether:crystal_resonance", "event": "block.break", "block": "aether:aurora_crystal", "actions": [{"type": "drop_item", "item": "aether:crystal_fragment", "count": 1, "chance": 0.15}]},
    ]
    for name, value in (("blocks.json", blocks), ("items.json", items), ("recipes.json", recipes),
                        ("biomes.json", biomes), ("structures.json", structures), ("events.json", events)):
        write_json(DATA / name, value)
    gameplay = """# MFMod v1 gameplay module; starts disabled until the player activates the package.
id=aether_aurora_realms
name=Aether: Reinos de la Aurora
version=1.0
enabled=false
description=Ajustes suaves de exploracion, recoleccion y mineria para el mundo Aether.
player.speed=1.04
player.jump=1.03
entity.passive_speed=1.02
entity.hostile_speed=1.05
entity.alert_radius=17.0
world.day_speed=0.96
world.entity_cap=96
world.passive_cap=36
world.spawn_interval=110
world.spawn_distance=22
drops.pickup_radius=1.85
drops.lifetime=360
mining.speed=1.12
spawn.bird=2
spawn.rabbit=2
"""
    (DATA / "gameplay.mfmod").write_text(gameplay, encoding="utf-8")
    generate_textures()
    profile = """# Minefade Shader Profile v1 - Aurora Boreal
format=1
id=minefade_aurora_boreal
name=Minefade Aurora Boreal
version=1.0.0
water.waves=true
lava.animation=true
leaves.wind=true
leaves.strength=0.075
lighting.exposure=1.10
lighting.tone_mapping=aces
"""
    PROFILE.write_text(profile, encoding="utf-8")
    shutil.copy2(PROFILE, PROFILE_OUTPUT)


def main() -> int:
    generate_source()
    command = [sys.executable, str(ROOT / "tools/mfmod.py"), "build", str(SOURCE), "--output", str(PACKAGE)]
    subprocess.run(command, cwd=ROOT, check=True)
    from tools.mfmod import validate_package
    from tools.validate_mfshader import parse_shader
    manifest, _payloads = validate_package(PACKAGE, engine_version="1.1.16")
    parse_shader(PROFILE_OUTPUT)
    print(f"Built {PACKAGE.name}: {manifest['id']} ({PACKAGE.stat().st_size} bytes)")
    print(f"Built {PROFILE_OUTPUT.name} ({PROFILE_OUTPUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
