# The Long Haul

A text-based space trading game set in the dawn of interstellar travel. Buy low, sell high, don't run out of fuel. The crew is cautiously optimistic.

## Premise

You captain a cargo vessel across six planets, trading seven goods whose prices fluctuate by location and turn. Accumulate 10,000 credits to win. Run out of fuel to lose, quietly and with dignity.

## Quick Start

```bash
uv sync
uv run app
```

## Gameplay

Each turn you may:

- **Travel** — fly to another planet (costs fuel proportional to distance)
- **Trade** — buy or sell goods at the current planet's market prices
- **Quit** — accept defeat gracefully

Fuel cells in your cargo can be consumed to refuel mid-game. Plan your routes accordingly.

## The Planets

| Planet | Character |
|---|---|
| New Albion | Bureaucratic Earth colony. Everything requires a form. |
| Crucible Station | Industrial mining platform. Smells of burnt metal and regret. |
| Port Marginal | Frontier outpost. Laws are more of a suggestion. |
| Elysium Gardens | Luxury resort world. Aggressively pleasant. |
| The Annexe | Corporate research station. Cheerfully sinister. |
| Farpoint | End of the known line. Bleak, windswept, oddly popular. |

## The Goods

Fuel cells · Oxygen rations · Spare parts · Alien minerals · Medical supplies · Contraband · Fancy bath towels

Each planet buys and sells at different rates. Prices drift every turn.

## Development

```bash
uv run pytest          # run tests
uv run app             # play the game
```

**Stack:** Python 3.12, [Typer](https://typer.tiangolo.com/), [Rich](https://rich.readthedocs.io/), pytest, uv
