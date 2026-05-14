import random
from dataclasses import dataclass

PLANET_NAMES = [
    "New Albion",
    "Crucible Station",
    "Port Marginal",
    "Elysium Gardens",
    "The Annexe",
    "Farpoint",
]

# Symmetric distance matrix. Fuel cost = distance * 10.
#            NA  CS  PM  EG  AN  FP
DISTANCES = [
    [0,  2,  4,  3,  5,  8],   # New Albion
    [2,  0,  3,  5,  4,  7],   # Crucible Station
    [4,  3,  0,  6,  5,  6],   # Port Marginal
    [3,  5,  6,  0,  3,  9],   # Elysium Gardens
    [5,  4,  5,  3,  0,  6],   # The Annexe
    [8,  7,  6,  9,  6,  0],   # Farpoint
]

GOODS = [
    "Fuel cells",
    "Oxygen rations",
    "Spare parts",
    "Alien minerals",
    "Medical supplies",
    "Contraband",
    "Fancy bath towels",
]

PRICE_RANGES: dict[str, tuple[int, int]] = {
    "Fuel cells":        (50,  150),
    "Oxygen rations":    (30,   90),
    "Spare parts":       (80,  200),
    "Alien minerals":    (100, 300),
    "Medical supplies":  (60,  150),
    "Contraband":        (150, 400),
    "Fancy bath towels": (20,  250),
}

# Per-planet price multipliers. 0.6 = cheap, 1.4 = expensive, 1.0 = neutral.
PLANET_MODIFIERS: list[dict[str, float]] = [
    # New Albion: cheap Oxygen rations, Medical supplies
    {
        "Fuel cells": 1.0, "Oxygen rations": 0.6, "Spare parts": 1.0,
        "Alien minerals": 1.4, "Medical supplies": 0.6,
        "Contraband": 1.4, "Fancy bath towels": 1.0,
    },
    # Crucible Station: cheap Alien minerals, Spare parts
    {
        "Fuel cells": 1.0, "Oxygen rations": 1.0, "Spare parts": 0.6,
        "Alien minerals": 0.6, "Medical supplies": 1.4,
        "Contraband": 1.0, "Fancy bath towels": 1.4,
    },
    # Port Marginal: cheap Contraband, Fuel cells
    {
        "Fuel cells": 0.6, "Oxygen rations": 1.4, "Spare parts": 1.0,
        "Alien minerals": 1.0, "Medical supplies": 1.0,
        "Contraband": 0.6, "Fancy bath towels": 1.4,
    },
    # Elysium Gardens: cheap Fancy bath towels, Oxygen rations
    {
        "Fuel cells": 1.4, "Oxygen rations": 0.6, "Spare parts": 1.4,
        "Alien minerals": 1.0, "Medical supplies": 1.0,
        "Contraband": 1.0, "Fancy bath towels": 0.6,
    },
    # The Annexe: cheap Medical supplies, Spare parts
    {
        "Fuel cells": 1.0, "Oxygen rations": 1.0, "Spare parts": 0.6,
        "Alien minerals": 1.4, "Medical supplies": 0.6,
        "Contraband": 1.4, "Fancy bath towels": 1.0,
    },
    # Farpoint: cheap Fuel cells, Alien minerals
    {
        "Fuel cells": 0.6, "Oxygen rations": 1.0, "Spare parts": 1.0,
        "Alien minerals": 0.6, "Medical supplies": 1.4,
        "Contraband": 1.0, "Fancy bath towels": 1.4,
    },
]


@dataclass
class World:
    prices: list[dict[str, int]]
    stocks: list[dict[str, int]]

    @classmethod
    def create(cls) -> "World":
        prices = []
        stocks = []
        for modifiers in PLANET_MODIFIERS:
            planet_prices: dict[str, int] = {}
            planet_stocks: dict[str, int] = {}
            for good in GOODS:
                lo, hi = PRICE_RANGES[good]
                base = (lo + hi) // 2
                price = int(base * modifiers[good])
                planet_prices[good] = max(lo, min(hi, price))
                planet_stocks[good] = random.randint(5, 20)
            prices.append(planet_prices)
            stocks.append(planet_stocks)
        return cls(prices=prices, stocks=stocks)

    def drift_prices(self) -> None:
        for planet_idx, planet_prices in enumerate(self.prices):
            for good in GOODS:
                lo, hi = PRICE_RANGES[good]
                drift = random.uniform(0.85, 1.15)
                new_price = int(planet_prices[good] * drift)
                planet_prices[good] = max(lo, min(hi, new_price))
