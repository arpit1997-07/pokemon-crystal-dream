#!/usr/bin/env python3
"""
Deterministic or randomized ROM generator for Pokémon Crystal — Mt. Silver Dream Edition.

Resets pret/pokecrystal to a clean git working tree on every run, applies assembly
patches for:
  1. Direct spawn in Mt. Silver Summit (SilverCaveRoom3) as RED with intro skipped
  2. Level 50 randomized Kanto/Johto starter with 1/3 shiny DV odds and 4 legal moves
  3. Professor Oak final boss encounter (6 Level 50 Pokémon, Champion theme)
  4. Post-battle warp to Red's Bedroom (RedsHouse2F) -> "... was it all a dream?" -> Hall of Fame / THE END
Compiles pokecrystal.gbc with rgbds and outputs web/rom/crystal_dream.gbc.
"""

import argparse
import os
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from movesets import (  # noqa: E402
    STARTER_SPECIES,
    generate_oak_party,
    pick_starter_moveset,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
POKECRYSTAL_DIR = REPO_ROOT / "pokecrystal"
OUTPUT_ROM = REPO_ROOT / "web" / "rom" / "crystal_dream.gbc"


def run_cmd(cmd: list[str], cwd: Path) -> None:
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({' '.join(cmd)}):\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )


def reset_pokecrystal(repo: Path) -> None:
    """Restore pokecrystal working tree cleanly so repeated rerolls never conflict."""
    if not (repo / ".git").exists():
        raise FileNotFoundError(
            f"pokecrystal repository not found at {repo}. Run ./setup_and_run.sh first."
        )
    run_cmd(["git", "checkout", "--", "."], cwd=repo)
    run_cmd(["git", "clean", "-fd"], cwd=repo)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def patch_intro_and_starter(
    repo: Path,
    starter_species: str,
    is_shiny: bool,
    moves_with_pp: list[tuple[str, int]],
) -> None:
    """
    Patch engine/menus/intro_menu.asm and data/maps/spawn_points.asm so New Game:
      - Initializes RTC clock silently (10:00 AM, Day 0), Crystal data, and fonts
      - Sets wPlayerName to "RED@"
      - Configures fast text speed & battle animations
      - Spawns directly at SilverCaveRoom3 summit facing UP toward Professor Oak
      - Grants 1 Level 50 starter Pokémon with accurate stats, DVs, and 4 moves
    """
    spawn_file = repo / "data" / "maps" / "spawn_points.asm"
    spawn_src = read_text(spawn_file)
    spawn_src, n_spawns = re.subn(
        r"spawn SILVER_CAVE_OUTSIDE,\s*\d+,\s*\d+",
        "spawn SILVER_CAVE_ROOM_3,          9, 14",
        spawn_src,
        count=1,
    )
    if n_spawns == 0:
        raise RuntimeError("Could not locate SILVER_CAVE_OUTSIDE in data/maps/spawn_points.asm")
    write_text(spawn_file, spawn_src)

    intro_file = repo / "engine" / "menus" / "intro_menu.asm"
    src = read_text(intro_file)

    dv_high = "$AA" if is_shiny else "$FF"
    dv_low = "$AA" if is_shiny else "$EE"

    move_names = [m[0] for m in moves_with_pp]
    move_pps = [m[1] for m in moves_with_pp]

    hook_routine = f"""
SetupDreamEditionState::
\t; Silently initialize RTC clock to Day 0, 10:00:00 and sync time-of-day palettes
\txor a
\tld [wStringBuffer2], a
\tld a, 10
\tld [wStringBuffer2 + 1], a
\txor a
\tld [wStringBuffer2 + 2], a
\tld [wStringBuffer2 + 3], a
\tfarcall InitTime
\tfarcall UpdateTimeOfDayPal

\t; Initialize Player ID, Crystal flags, and default PC box names
\tcall Random
\tld [wPlayerID], a
\tcall Random
\tld [wPlayerID + 1], a
\tfarcall InitCrystalData
\tfarcall SetDefaultBoxNames

\t; Set player gender (Chris = 0) and player name to RED@
\txor a
\tld [wPlayerGender], a
\tld hl, DreamPlayerName
\tld de, wPlayerName
\tld bc, NAME_LENGTH
\tcall CopyBytes

\t; Fast text speed, battle animations ON, SHIFT style
\tld a, TEXT_DELAY_FAST
\tld [wOptions], a

\t; Clear party and grant Level 50 starter
\txor a
\tld [wPartyCount], a
\tld a, {starter_species}
\tld [wCurPartySpecies], a
\tld a, 50
\tld [wCurPartyLevel], a
\txor a
\tld [wMonType], a
\tpredef TryAddMonToParty

\t; Overwrite DVs (shiny = $AA/$AA, competitive non-shiny = $FF/$EE)
\tld a, {dv_high}
\tld [wPartyMon1DVs], a
\tld a, {dv_low}
\tld [wPartyMon1DVs + 1], a

\t; Assign 4 legal moves and exact base PP
\tld a, {move_names[0]}
\tld [wPartyMon1Moves], a
\tld a, {move_names[1]}
\tld [wPartyMon1Moves + 1], a
\tld a, {move_names[2]}
\tld [wPartyMon1Moves + 2], a
\tld a, {move_names[3]}
\tld [wPartyMon1Moves + 3], a

\tld a, {move_pps[0]}
\tld [wPartyMon1PP], a
\tld a, {move_pps[1]}
\tld [wPartyMon1PP + 1], a
\tld a, {move_pps[2]}
\tld [wPartyMon1PP + 2], a
\tld a, {move_pps[3]}
\tld [wPartyMon1PP + 3], a

\t; Recalculate Level 50 stats from base stats + DVs + Stat Exp
\tld hl, wPartyMon1Exp + 2
\tld de, wPartyMon1MaxHP
\tld b, TRUE
\tpredef CalcMonStats

\t; Heal starter to full HP
\tld a, [wPartyMon1MaxHP]
\tld [wPartyMon1HP], a
\tld a, [wPartyMon1MaxHP + 1]
\tld [wPartyMon1HP + 1], a
\tret

DreamPlayerName:
\tdb "RED@@@@@@@@"
"""

    full_new_game_re = re.compile(r"^NewGame:+.*?(?=\n[A-Za-z0-9_]+:)", re.MULTILINE | re.DOTALL)
    replacement_new_game = """NewGame:
\txor a
\tld [wDebugFlags], a
\tcall ResetWRAM
\tcall NewGame_ClearTilemapEtc
\tcall InitializeMagikarpHouse
\tcall InitializeNPCNames
\tcall SetupDreamEditionState

\tld a, LANDMARK_SILVER_CAVE
\tld [wPrevLandmark], a

\tld a, SPAWN_MT_SILVER
\tld [wDefaultSpawnpoint], a

\tld a, MAPSETUP_WARP
\tldh [hMapEntryMethod], a
\tjp FinishContinueFunction
"""
    if not full_new_game_re.search(src):
        raise RuntimeError("Could not match NewGame: block in engine/menus/intro_menu.asm")

    src = full_new_game_re.sub(replacement_new_game, src, count=1)
    src = src + "\n" + hook_routine
    write_text(intro_file, src)


def patch_wild_encounters_and_music(repo: Path) -> None:
    """
    Disable wild encounters in Silver Cave and ensure MUSIC_MT_SILVER plays in SilverCaveRoom3.
    """
    johto_grass = repo / "data" / "wild" / "johto_grass.asm"
    src = read_text(johto_grass)

    def zero_silver_cave_rates(match: re.Match) -> str:
        block = match.group(0)
        return re.sub(
            r"db \d+ percent, \d+ percent, \d+ percent",
            "db 0 percent, 0 percent, 0 percent",
            block,
        )

    src = re.sub(
        r"def_grass_wildmons SILVER_CAVE_.*?end_grass_wildmons",
        zero_silver_cave_rates,
        src,
        flags=re.DOTALL,
    )
    write_text(johto_grass, src)

    maps_asm = repo / "data" / "maps" / "maps.asm"
    maps_src = read_text(maps_asm)
    maps_src = re.sub(
        r"(map SilverCaveRoom3,\s*[^,]+,\s*)MUSIC_[A-Z0-9_]+",
        r"\1MUSIC_MT_SILVER",
        maps_src,
    )
    write_text(maps_asm, maps_src)


def patch_oak_trainer_data(repo: Path, oak_party: list[tuple[str, list[str]]]) -> None:
    """
    Configure POKEMON_PROF trainer class in:
      - data/trainers/encounter_music.asm -> MUSIC_CHAMPION_BATTLE
      - engine/battle/core.asm -> MUSIC_CHAMPION_BATTLE during battle
      - data/trainers/parties.asm -> Oak's 6 Level 50 Pokémon with TRAINERTYPE_MOVES
    """
    enc_music_file = repo / "data" / "trainers" / "encounter_music.asm"
    enc_src = read_text(enc_music_file)
    lines = enc_src.splitlines()
    new_lines = []
    for line in lines:
        if "POKEMON_PROF" in line and "MUSIC_" in line:
            line = re.sub(r"MUSIC_[A-Z0-9_]+", "MUSIC_CHAMPION_BATTLE", line)
        new_lines.append(line)
    write_text(enc_music_file, "\n".join(new_lines) + "\n")

    battle_core = repo / "engine" / "battle" / "core.asm"
    core_src = read_text(battle_core)
    if "cp RED" in core_src and "MUSIC_CHAMPION_BATTLE" in core_src:
        core_src = core_src.replace(
            "\tcp RED\n\tjr z, .champion",
            "\tcp RED\n\tjr z, .champion\n\tcp POKEMON_PROF\n\tjr z, .champion",
            1,
        )
        write_text(battle_core, core_src)

    parties_file = repo / "data" / "trainers" / "parties.asm"
    parties_src = read_text(parties_file)

    party_entries = []
    for species, moves in oak_party:
        m0, m1, m2, m3 = moves
        party_entries.append(f"\tdb 50, {species}, {m0}, {m1}, {m2}, {m3}")

    oak_group_block = (
        "PokemonProfGroup:\n"
        "\t; OAK (1)\n"
        "\tdb \"OAK@\", TRAINERTYPE_MOVES\n"
        + "\n".join(party_entries)
        + "\n\tdb -1 ; end\n\n"
    )

    empty_prof_re = re.compile(r"^PokemonProfGroup:\s*\n(?=[A-Za-z0-9_]+:)", re.MULTILINE)
    nonempty_prof_re = re.compile(r"^PokemonProfGroup:.*?\tdb -1 ; end\n", re.MULTILINE | re.DOTALL)

    if empty_prof_re.search(parties_src):
        parties_src = empty_prof_re.sub(oak_group_block, parties_src, count=1)
    elif nonempty_prof_re.search(parties_src):
        parties_src = nonempty_prof_re.sub(oak_group_block, parties_src, count=1)
    else:
        raise RuntimeError("Could not locate PokemonProfGroup: in data/trainers/parties.asm")
    write_text(parties_file, parties_src)


def patch_silver_cave_and_ending(repo: Path) -> None:
    """
    1. Replace maps/SilverCaveRoom3.asm with a clean summit chamber containing only
       Professor Oak at the apex (9, 8) facing DOWN, and turn RED UP toward Oak on spawn.
    2. Defeating Oak triggers post-battle dialogue, fade out, warp to REDS_HOUSE_2F,
       MUSIC_PALLET_TOWN, "... was it all a dream?", and Hall of Fame / THE END screen.
    """
    silver_room3 = repo / "maps" / "SilverCaveRoom3.asm"
    silver_room3_asm = """\tobject_const_def
\tconst SILVERCAVEROOM3_OAK

SilverCaveRoom3_MapScripts:
\tdef_scene_scripts
\tscene_script SilverCaveRoom3SpawnScene, SCENE_SILVERCAVEROOM3_SPAWN
\tscene_script SilverCaveRoom3NoopScene, SCENE_SILVERCAVEROOM3_NOOP

\tdef_callbacks

SilverCaveRoom3SpawnScene:
\tsdefer SilverCaveRoom3FaceOakScript
\tend

SilverCaveRoom3NoopScene:
\tend

SilverCaveRoom3FaceOakScript:
\tsetscene SCENE_SILVERCAVEROOM3_NOOP
\tturnobject PLAYER, UP
\tend

SilverCaveRoom3OakScript:
\tfaceplayer
\topentext
\twritetext OakSummitIntroText
\twaitbutton
\tclosetext
\twinlosstext OakSummitWinText, OakSummitLossText
\tloadtrainer POKEMON_PROF, 1
\tstartbattle
\treloadmapafterbattle
\topentext
\twritetext OakSummitAfterText
\twaitbutton
\tclosetext
\tplaysound SFX_WARP_TO
\tspecial FadeOutToWhite
\twaitsfx
\twarpfacing DOWN, REDS_HOUSE_2F, 3, 2
\tend

OakSummitIntroText:
\ttext "OAK: ...So you"
\tline "finally reached"
\tcont "the summit, RED."

\tpara "No words are"
\tline "needed. Show me"
\tcont "the bond you've"
\tcont "forged!"
\tdone

OakSummitWinText:
\ttext "..."
\tline "Incredible..."
\tdone

OakSummitLossText:
\ttext "Still so much"
\tline "to learn, RED..."
\tdone

OakSummitAfterText:
\ttext "OAK: Remarkable..."
\tline "Truly, you are"
\tcont "unmatched, RED."
\tdone

SilverCaveRoom3_MapEvents:
\tdb 0, 0 ; filler

\tdef_warp_events
\twarp_event  9, 33, SILVER_CAVE_ROOM_2, 2

\tdef_coord_events

\tdef_bg_events

\tdef_object_events
\tobject_event  9,  8, SPRITE_OAK, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, SilverCaveRoom3OakScript, -1
"""
    write_text(silver_room3, silver_room3_asm)

    # Patch existing maps/RedsHouse2F.asm in-place to preserve original object events & constants
    reds_house_2f = repo / "maps" / "RedsHouse2F.asm"
    rh2f_src = read_text(reds_house_2f)

    dream_scripts_header = """RedsHouse2F_MapScripts:
\tdef_scene_scripts
\tscene_script RedsHouse2FNoop1Scene, SCENE_REDSHOUSE2F_NOOP
\tscene_script RedsHouse2FDreamEndScene, SCENE_REDSHOUSE2F_DREAM_END

\tdef_callbacks
\tcallback MAPCALLBACK_NEWMAP, RedsHouse2FCheckDreamWarpCallback

RedsHouse2FCheckDreamWarpCallback:
\tld a, [wPrevMapGroup]
\tcp GROUP_SILVER_CAVE_ROOM_3
\tjr nz, .done
\tld a, [wPrevMapNumber]
\tcp MAP_SILVER_CAVE_ROOM_3
\tjr nz, .done
\tsetscene SCENE_REDSHOUSE2F_DREAM_END
.done
\tendcallback

RedsHouse2FNoop1Scene:
\tend

RedsHouse2FDreamEndScene:
\tsdefer RedsHouse2FDreamCutsceneScript
\tend

RedsHouse2FDreamCutsceneScript:
\tsetscene SCENE_REDSHOUSE2F_NOOP
\tplaymusic MUSIC_PALLET_TOWN
\tpause 30
\topentext
\twritetext RedDreamWakeText
\twaitbutton
\tclosetext
\tpause 20
\tspecial FadeOutToWhite
\thalloffame
\tend

RedDreamWakeText:
\ttext "... was it all"
\tline "a dream?"
\tdone
"""

    map_scripts_re = re.compile(
        r"RedsHouse2F_MapScripts:.*?(?=\n[A-Za-z0-9_]+:\n)",
        re.DOTALL,
    )
    if not map_scripts_re.search(rh2f_src):
        raise RuntimeError("Could not locate RedsHouse2F_MapScripts: in maps/RedsHouse2F.asm")

    rh2f_src = map_scripts_re.sub(dream_scripts_header, rh2f_src, count=1)
    write_text(reds_house_2f, rh2f_src)


def build_rom(repo: Path, output_path: Path) -> None:
    """Compile pokecrystal.gbc with make and copy the resulting binary to web/rom/."""
    jobs = os.cpu_count() or 4
    run_cmd(["make", f"-j{jobs}"], cwd=repo)
    built_rom = repo / "pokecrystal.gbc"
    if not built_rom.exists():
        raise FileNotFoundError(f"Expected ROM was not produced at {built_rom}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(built_rom, output_path)


def generate(seed: int | None = None) -> dict:
    if seed is None:
        seed = random.SystemRandom().randint(1, 2_147_483_647)
    rng = random.Random(seed)

    starter = rng.choice(STARTER_SPECIES)
    is_shiny = rng.randint(1, 3) == 1
    starter_moves = pick_starter_moveset(starter, rng)
    oak_party = generate_oak_party(excluded_starter=starter, rng=rng)

    reset_pokecrystal(POKECRYSTAL_DIR)
    patch_intro_and_starter(POKECRYSTAL_DIR, starter, is_shiny, starter_moves)
    patch_wild_encounters_and_music(POKECRYSTAL_DIR)
    patch_oak_trainer_data(POKECRYSTAL_DIR, oak_party)
    patch_silver_cave_and_ending(POKECRYSTAL_DIR)
    build_rom(POKECRYSTAL_DIR, OUTPUT_ROM)

    summary = {
        "seed": seed,
        "starter": starter,
        "shiny": is_shiny,
        "starter_moves": [m[0] for m in starter_moves],
        "oak_party": [{"species": s, "moves": m} for s, m in oak_party],
        "output": str(OUTPUT_ROM),
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Pokémon Crystal — Mt. Silver Dream Edition ROM")
    parser.add_argument("--seed", type=int, default=None, help="Optional integer RNG seed")
    args = parser.parse_args()

    result = generate(seed=args.seed)
    print("=== Pokémon Crystal: Mt. Silver Dream Edition ===")
    print(f"Seed       : {result['seed']}")
    print(f"Starter    : {result['starter']} (Lv.50 | Shiny: {result['shiny']})")
    print(f"Moves      : {', '.join(result['starter_moves'])}")
    print("Oak Roster :")
    for idx, mon in enumerate(result["oak_party"], start=1):
        print(f"  {idx}. {mon['species']} (Lv.50) — {', '.join(mon['moves'])}")
    print(f"Output ROM : {result['output']}")


if __name__ == "__main__":
    main()