# Space Trading Game — Design Spec

**Date:** 2026-05-14
**Iteration:** 1 of many

## Overview

A text-based, turn-based single-player trading game set in the dawn of interstellar travel. The player captains a cargo ship between six planets, buying and selling goods to accumulate credits. Tone is dry British wit throughout. Future iterations will add aliens, random events, and more.

---

## Win / Lose Conditions

- **Win:** Accumulate 10,000 credits
- **Lose:** Fuel reaches zero while in transit — ship drifts, crew comments quietly, game over

---

## Core Turn Loop

1. Display status bar (planet, fuel, credits, turn count)
2. Player chooses an action: **Travel**, **Trade**, or **Quit**
3. Action resolves
4. All market prices drift ±5–15% randomly
5. Win/lose conditions checked

---

## Architecture

| Module | Responsibility |
|---|---|
| `world.py` | Planet definitions, distance matrix, base price modifiers |
| `ship.py` | Fuel level, cargo hold, credit balance |
| `trade.py` | Buy/sell logic, price calculation, per-turn price drift |
| `ui.py` | All Rich output, input prompts, arrival messages, all wit |
| `main.py` | Game loop, win/lose checks, module orchestration |

---

## Planets

Six fixed planets with distinct personalities. Each has base price modifiers (cheap/expensive goods) and 5 arrival messages selected randomly on each visit.

| # | Name | Character | Cheap | Expensive |
|---|---|---|---|---|
| 1 | New Albion | Bureaucratic Earth colony. Everything requires a form. | Oxygen rations, Medical supplies | Alien minerals, Contraband |
| 2 | Crucible Station | Industrial mining platform. Smells of burnt metal and regret. | Alien minerals, Spare parts | Bath towels, Medical supplies |
| 3 | Port Marginal | Frontier outpost. Laws are more of a suggestion. | Contraband, Fuel cells | Oxygen rations, Bath towels |
| 4 | Elysium Gardens | Luxury resort world. Aggressively pleasant. | Bath towels, Oxygen rations | Spare parts, Fuel cells |
| 5 | The Annexe | Corporate research station. Cheerfully sinister. | Medical supplies, Spare parts | Contraband, Alien minerals |
| 6 | Farpoint | End of the known line. Bleak, windswept, oddly popular. | Fuel cells, Alien minerals | Medical supplies, Bath towels |

---

## Goods

| Good | Base price range | Notes |
|---|---|---|
| Fuel cells | 50–150 cr | Can also be consumed to refuel (1 unit = 50 fuel) |
| Oxygen rations | 30–90 cr | |
| Spare parts | 80–200 cr | |
| Alien minerals | 100–300 cr | High variance, largest profit potential |
| Medical supplies | 60–150 cr | |
| Contraband | 150–400 cr | High risk, high reward |
| Fancy bath towels | 20–250 cr | Inexplicably volatile market |

---

## Travel

- Distance matrix: fixed 6×6 symmetric table, values 1–10
- **Fuel cost = distance × 10**
- Fuel tank capacity: 500 units
- Starting fuel: 200 units
- Fuel cells in cargo can be consumed to refuel: 1 unit = 50 fuel
- No travel possible if fuel insufficient and no fuel cells available → game over

---

## Trading

- On arrival, player sees a market table: good, current price, stock (5–20 units per good per planet)
- Player may buy (credits → cargo) or sell (cargo → credits)
- Cargo hold: 10 units total across all goods
- No haggling in v1; prices are fixed per turn, drift between turns
- Market flavor text is dry and planet-appropriate

---

## Starting Conditions

- Starting planet: New Albion (#1)
- Starting fuel: 200 units
- Starting credits: 500 cr
- Starting cargo: empty
- Target credits: 10,000 cr
- Expected run length: 25–40 turns

---

## UI Layout

```
┌─────────────────────────────────────────────┐
│  STATUS BAR  — ship name, location, fuel,   │
│               credits, turn count           │
├─────────────────────────────────────────────┤
│  MAIN PANEL  — market table, travel menu,   │
│               or narrative event text       │
├─────────────────────────────────────────────┤
│  PROMPT      — player input line            │
└─────────────────────────────────────────────┘
```

- All output via Rich
- Numbered menus only — no free-text parsing
- Invalid input: polite rebuke (*"That wasn't one of the options. Noted."*)

---

## Tone Guidelines

All strings live in `ui.py`.

- **Arrival:** 5 messages per planet, chosen randomly. Deadpan and specific to the planet's character.
  - *"You have arrived at Elysium Gardens. The sky is a regulated shade of pleasant."*
- **Low fuel warning:** Understated.
  - *"Fuel is becoming something of a concern. The crew has not mentioned it, which is worse."*
- **Game over (fuel):** Dignified.
  - *"The ship has run out of fuel. The crew has begun rereading the safety manual for something to do."*
- **Win:** Understated triumph.
  - *"You have accumulated 10,000 credits. Well done. The crew remains unimpressed."*
- **Market flavor:** Dry, per-item.
  - *"Fancy Bath Towels — 47 cr. Someone, somewhere, needs these urgently."*

---

## Out of Scope (v1)

- Aliens / combat
- Random events
- Ship upgrades
- Crew management
- Save/load
- Procedural map generation
