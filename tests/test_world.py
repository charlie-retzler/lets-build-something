import random
import pytest
from app.world import World, PLANET_NAMES, GOODS, PRICE_RANGES


def test_world_create_prices_in_range():
    world = World.create()
    for planet_idx in range(len(PLANET_NAMES)):
        for good in GOODS:
            lo, hi = PRICE_RANGES[good]
            assert lo <= world.prices[planet_idx][good] <= hi, (
                f"Planet {planet_idx}, {good}: {world.prices[planet_idx][good]} not in [{lo}, {hi}]"
            )


def test_world_create_stocks_in_range():
    world = World.create()
    for planet_idx in range(len(PLANET_NAMES)):
        for good in GOODS:
            assert 5 <= world.stocks[planet_idx][good] <= 20


def test_cheap_modifier_brings_price_below_midpoint():
    # New Albion (index 0): Oxygen rations is cheap (0.6x modifier)
    random.seed(42)
    world = World.create()
    lo, hi = PRICE_RANGES["Oxygen rations"]
    midpoint = (lo + hi) // 2
    assert world.prices[0]["Oxygen rations"] < midpoint


def test_drift_prices_stays_in_range():
    random.seed(0)
    world = World.create()
    for _ in range(100):
        world.drift_prices()
    for planet_idx in range(len(PLANET_NAMES)):
        for good in GOODS:
            lo, hi = PRICE_RANGES[good]
            assert lo <= world.prices[planet_idx][good] <= hi


def test_drift_prices_changes_values():
    random.seed(1)
    world = World.create()
    original = {good: world.prices[0][good] for good in GOODS}
    for _ in range(30):
        world.drift_prices()
    changed = any(world.prices[0][g] != original[g] for g in GOODS)
    assert changed
