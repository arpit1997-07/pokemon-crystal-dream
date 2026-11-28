"""Legal Gen 2 (Pokémon Crystal) learnsets, move metadata, and competitive sets."""

import random
from typing import Dict, List, Tuple

# Base PP table verified against pret/pokecrystal data/moves/moves.asm
MOVE_BASE_PP: Dict[str, int] = {
    "AEROBLAST": 5,
    "ANCIENTPOWER": 5,
    "BELLY_DRUM": 10,
    "BITE": 25,
    "BLIZZARD": 5,
    "BODY_SLAM": 15,
    "CONFUSE_RAY": 10,
    "CROSS_CHOP": 5,
    "CRUNCH": 15,
    "CURSE": 10,
    "DESTINY_BOND": 5,
    "DOUBLE_EDGE": 15,
    "DRAGONBREATH": 20,
    "DYNAMICPUNCH": 5,
    "EARTHQUAKE": 10,
    "EXTREMESPEED": 5,
    "FIRE_BLAST": 5,
    "FLAMETHROWER": 15,
    "FLY": 15,
    "FUTURE_SIGHT": 15,
    "GIGA_DRAIN": 5,
    "HEAL_BELL": 5,
    "HIDDEN_POWER": 15,
    "HYDRO_PUMP": 5,
    "HYPER_BEAM": 5,
    "ICE_BEAM": 10,
    "ICE_PUNCH": 15,
    "IRON_TAIL": 15,
    "LEECH_SEED": 10,
    "LIGHT_SCREEN": 30,
    "LOVELY_KISS": 10,
    "MEGAHORN": 10,
    "MIRROR_COAT": 20,
    "OUTRAGE": 15,
    "PERISH_SONG": 5,
    "PSYCHIC_M": 10,
    "RAZOR_LEAF": 25,
    "RECOVER": 20,
    "REFLECT": 20,
    "REST": 10,
    "ROAR": 20,
    "ROCK_SLIDE": 10,
    "SACRED_FIRE": 5,
    "SHADOW_BALL": 15,
    "SLASH": 20,
    "SLEEP_POWDER": 15,
    "SLUDGE_BOMB": 10,
    "SMOKESCREEN": 20,
    "SOFTBOILED": 10,
    "SPARK": 20,
    "STEEL_WING": 25,
    "SUBMISSION": 25,
    "SUNNY_DAY": 5,
    "SURF": 15,
    "SWORDS_DANCE": 30,
    "SYNTHESIS": 5,
    "THUNDER": 10,
    "THUNDERBOLT": 15,
    "THUNDERPUNCH": 15,
    "THUNDER_WAVE": 20,
    "TOXIC": 10,
    "WHIRLWIND": 20,
    "WING_ATTACK": 35,
    "ZAP_CANNON": 5,
}

# Direct damaging attacks used to guarantee >= 2 offensive moves on player starters
DAMAGING_MOVES = {
    "AEROBLAST",
    "ANCIENTPOWER",
    "BITE",
    "BLIZZARD",
    "BODY_SLAM",
    "CROSS_CHOP",
    "CRUNCH",
    "DOUBLE_EDGE",
    "DRAGONBREATH",
    "DYNAMICPUNCH",
    "EARTHQUAKE",
    "EXTREMESPEED",
    "FIRE_BLAST",
    "FLAMETHROWER",
    "FLY",
    "FUTURE_SIGHT",
    "GIGA_DRAIN",
    "HIDDEN_POWER",
    "HYDRO_PUMP",
    "HYPER_BEAM",
    "ICE_BEAM",
    "ICE_PUNCH",
    "IRON_TAIL",
    "MEGAHORN",
    "OUTRAGE",
    "PSYCHIC_M",
    "RAZOR_LEAF",
    "ROCK_SLIDE",
    "SACRED_FIRE",
    "SHADOW_BALL",
    "SLASH",
    "SLUDGE_BOMB",
    "SPARK",
    "STEEL_WING",
    "SUBMISSION",
    "SURF",
    "THUNDER",
    "THUNDERBOLT",
    "THUNDERPUNCH",
    "WING_ATTACK",
    "ZAP_CANNON",
}

STARTER_SPECIES: List[str] = [
    "VENUSAUR",
    "CHARIZARD",
    "BLASTOISE",
    "MEGANIUM",
    "TYPHLOSION",
    "FERALIGATR",
]

STARTER_MOVE_POOLS: Dict[str, List[str]] = {
    "VENUSAUR": [
        "GIGA_DRAIN",
        "SLUDGE_BOMB",
        "HYPER_BEAM",
        "EARTHQUAKE",
        "SYNTHESIS",
        "LEECH_SEED",
        "SLEEP_POWDER",
        "CURSE",
        "ANCIENTPOWER",
        "BODY_SLAM",
    ],
    "CHARIZARD": [
        "FLAMETHROWER",
        "FIRE_BLAST",
        "EARTHQUAKE",
        "HYPER_BEAM",
        "WING_ATTACK",
        "FLY",
        "SLASH",
        "BELLY_DRUM",
        "CRUNCH",
        "ANCIENTPOWER",
        "SWORDS_DANCE",
    ],
    "BLASTOISE": [
        "HYDRO_PUMP",
        "SURF",
        "ICE_BEAM",
        "EARTHQUAKE",
        "HYPER_BEAM",
        "BITE",
        "MIRROR_COAT",
        "CURSE",
        "REST",
        "BODY_SLAM",
    ],
    "MEGANIUM": [
        "GIGA_DRAIN",
        "RAZOR_LEAF",
        "EARTHQUAKE",
        "HYPER_BEAM",
        "SYNTHESIS",
        "LIGHT_SCREEN",
        "REFLECT",
        "BODY_SLAM",
        "ANCIENTPOWER",
        "SWORDS_DANCE",
    ],
    "TYPHLOSION": [
        "FLAMETHROWER",
        "FIRE_BLAST",
        "THUNDERPUNCH",
        "EARTHQUAKE",
        "HYPER_BEAM",
        "DYNAMICPUNCH",
        "SUBMISSION",
        "CURSE",
        "SMOKESCREEN",
        "IRON_TAIL",
    ],
    "FERALIGATR": [
        "HYDRO_PUMP",
        "SURF",
        "ICE_PUNCH",
        "EARTHQUAKE",
        "HYPER_BEAM",
        "CRUNCH",
        "SLASH",
        "CURSE",
        "ANCIENTPOWER",
        "ROCK_SLIDE",
    ],
}

OAK_NON_LEGENDARIES: List[str] = [
    "TAUROS",
    "EXEGGUTOR",
    "ARCANINE",
    "GYARADOS",
    "SNORLAX",
    "DRAGONITE",
    "TYRANITAR",
    "GENGAR",
    "ALAKAZAM",
    "MACHAMP",
    "SCIZOR",
    "HERACROSS",
]

OAK_LEGENDARIES: List[str] = [
    "ARTICUNO",
    "ZAPDOS",
    "MOLTRES",
    "MEWTWO",
    "MEW",
    "RAIKOU",
    "ENTEI",
    "SUICUNE",
    "LUGIA",
    "HO_OH",
    "CELEBI",
]

# Competitive Gen 2 movesets for Professor Oak's pool (all legal in Crystal)
OAK_COMPETITIVE_SETS: Dict[str, List[List[str]]] = {
    "TAUROS": [
        ["BODY_SLAM", "EARTHQUAKE", "HYPER_BEAM", "IRON_TAIL"],
        ["DOUBLE_EDGE", "EARTHQUAKE", "BLIZZARD", "REST"],
    ],
    "EXEGGUTOR": [
        ["PSYCHIC_M", "GIGA_DRAIN", "SLEEP_POWDER", "LEECH_SEED"],
        ["PSYCHIC_M", "SLUDGE_BOMB", "SYNTHESIS", "ANCIENTPOWER"],
    ],
    "ARCANINE": [
        ["FLAMETHROWER", "EXTREMESPEED", "CRUNCH", "IRON_TAIL"],
        ["FIRE_BLAST", "BODY_SLAM", "CRUNCH", "REST"],
    ],
    "GYARADOS": [
        ["HYDRO_PUMP", "DOUBLE_EDGE", "ZAP_CANNON", "HYPER_BEAM"],
        ["SURF", "THUNDER", "ICE_BEAM", "BODY_SLAM"],
    ],
    "SNORLAX": [
        ["BODY_SLAM", "EARTHQUAKE", "CURSE", "REST"],
        ["DOUBLE_EDGE", "SHADOW_BALL", "BELLY_DRUM", "LOVELY_KISS"],
    ],
    "DRAGONITE": [
        ["OUTRAGE", "WING_ATTACK", "THUNDERBOLT", "ICE_BEAM"],
        ["EXTREMESPEED", "EARTHQUAKE", "FIRE_BLAST", "HYPER_BEAM"],
    ],
    "TYRANITAR": [
        ["ROCK_SLIDE", "CRUNCH", "EARTHQUAKE", "FIRE_BLAST"],
        ["ROCK_SLIDE", "HYPER_BEAM", "THUNDERBOLT", "ICE_BEAM"],
    ],
    "GENGAR": [
        ["SHADOW_BALL", "THUNDERBOLT", "ICE_PUNCH", "DESTINY_BOND"],
        ["PSYCHIC_M", "THUNDERBOLT", "GIGA_DRAIN", "CONFUSE_RAY"],
    ],
    "ALAKAZAM": [
        ["PSYCHIC_M", "THUNDERPUNCH", "ICE_PUNCH", "RECOVER"],
        ["PSYCHIC_M", "FUTURE_SIGHT", "SHADOW_BALL", "RECOVER"],
    ],
    "MACHAMP": [
        ["CROSS_CHOP", "ROCK_SLIDE", "EARTHQUAKE", "CURSE"],
        ["DYNAMICPUNCH", "ROCK_SLIDE", "BODY_SLAM", "REST"],
    ],
    "SCIZOR": [
        ["STEEL_WING", "SLASH", "SWORDS_DANCE", "LIGHT_SCREEN"],
        ["STEEL_WING", "DOUBLE_EDGE", "CURSE", "REST"],
    ],
    "HERACROSS": [
        ["MEGAHORN", "EARTHQUAKE", "CURSE", "REST"],
        ["MEGAHORN", "SUBMISSION", "ROCK_SLIDE", "SWORDS_DANCE"],
    ],
    "ARTICUNO": [
        ["ICE_BEAM", "BLIZZARD", "REFLECT", "REST"],
        ["ICE_BEAM", "FLY", "ANCIENTPOWER", "TOXIC"],
    ],
    "ZAPDOS": [
        ["THUNDERBOLT", "DRILL_PECK" if False else "FLY", "THUNDER_WAVE", "LIGHT_SCREEN"],
        ["THUNDER", "THUNDERBOLT", "ANCIENTPOWER", "REST"],
    ],
    "MOLTRES": [
        ["FIRE_BLAST", "FLAMETHROWER", "ANCIENTPOWER", "SUNNY_DAY"],
        ["FIRE_BLAST", "FLY", "HYPER_BEAM", "REFLECT"],
    ],
    "MEWTWO": [
        ["PSYCHIC_M", "ICE_BEAM", "THUNDERBOLT", "RECOVER"],
        ["PSYCHIC_M", "FLAMETHROWER", "SHADOW_BALL", "RECOVER"],
    ],
    "MEW": [
        ["PSYCHIC_M", "EARTHQUAKE", "ICE_BEAM", "SOFTBOILED"],
        ["SHADOW_BALL", "FLAMETHROWER", "THUNDERBOLT", "SWORDS_DANCE"],
    ],
    "RAIKOU": [
        ["THUNDERBOLT", "CRUNCH", "REFLECT", "REST"],
        ["THUNDER", "CRUNCH", "IRON_TAIL", "EXTREMESPEED"],
    ],
    "ENTEI": [
        ["FIRE_BLAST", "FLAMETHROWER", "SHADOW_BALL", "SOLARBEAM" if False else "IRON_TAIL"],
        ["FLAMETHROWER", "EXTREMESPEED", "IRON_TAIL", "REFLECT"],
    ],
    "SUICUNE": [
        ["SURF", "ICE_BEAM", "MIRROR_COAT", "REST"],
        ["HYDRO_PUMP", "ICE_BEAM", "BITE", "TOXIC"],
    ],
    "LUGIA": [
        ["AEROBLAST", "PSYCHIC_M", "EARTHQUAKE", "RECOVER"],
        ["AEROBLAST", "HYDRO_PUMP", "ICE_BEAM", "RECOVER"],
    ],
    "HO_OH": [
        ["SACRED_FIRE", "EARTHQUAKE", "THUNDERBOLT", "RECOVER"],
        ["SACRED_FIRE", "ANCIENTPOWER", "GIGA_DRAIN", "RECOVER"],
    ],
    "CELEBI": [
        ["PSYCHIC_M", "GIGA_DRAIN", "HEAL_BELL", "RECOVER"],
        ["PSYCHIC_M", "ANCIENTPOWER", "LEECH_SEED", "SYNTHESIS"],
    ],
}


def pick_starter_moveset(species: str, rng: random.Random) -> List[Tuple[str, int]]:
    """Select 4 distinct moves for the starter with at least 2 direct damaging moves."""
    pool = STARTER_MOVE_POOLS[species]
    while True:
        chosen = rng.sample(pool, 4)
        damaging_count = sum(1 for m in chosen if m in DAMAGING_MOVES)
        if damaging_count >= 2:
            # Put a damaging move in slot 1 for clean UX
            chosen.sort(key=lambda m: 0 if m in DAMAGING_MOVES else 1)
            return [(m, MOVE_BASE_PP[m]) for m in chosen]


def generate_oak_party(excluded_starter: str, rng: random.Random) -> List[Tuple[str, List[str]]]:
    """Generate Professor Oak's 6-Pokémon Level 50 roster (4 non-legendaries + 2 legendaries)."""
    available_regulars = [s for s in OAK_NON_LEGENDARIES if s != excluded_starter]
    regulars = rng.sample(available_regulars, 4)
    legendaries = rng.sample(OAK_LEGENDARIES, 2)

    # Shuffle the first 5 and place the 2nd legendary as Oak's dramatic 6th ace
    front_five = regulars + [legendaries[0]]
    rng.shuffle(front_five)
    full_roster = front_five + [legendaries[1]]

    party_with_moves: List[Tuple[str, List[str]]] = []
    for species in full_roster:
        moves = rng.choice(OAK_COMPETITIVE_SETS[species])
        party_with_moves.append((species, moves))
    return party_with_moves