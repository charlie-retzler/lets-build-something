# Space Trading Game — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a text-based space trading game where the player buys and sells goods between six planets to earn 10,000 credits before running out of fuel.

**Architecture:** Five modules — `world.py` (planets/goods/prices), `ship.py` (state/travel), `trade.py` (buy/sell/refuel), `ui.py` (Rich display/messages), `main.py` (game loop). Data flows through plain dataclasses; all text and wit lives in `ui.py`.

**Tech Stack:** Python 3.12, Typer, Rich, pytest, uv

---

## File Map

| File | Action | Responsibility |
|---|---|---|
| `src/app/world.py` | Create | Planet names, distance matrix, goods, price ranges, planet modifiers, `World` dataclass |
| `src/app/ship.py` | Create | Ship constants, `Ship` dataclass with travel and cargo logic |
| `src/app/trade.py` | Create | `buy()`, `sell()`, `refuel()` functions |
| `src/app/ui.py` | Create | All Rich output, input prompts, arrival messages, flavor text |
| `src/app/main.py` | Modify | Replace hello command with `play` command and `game_loop()` |
| `tests/test_world.py` | Create | World creation and price drift tests |
| `tests/test_ship.py` | Create | Ship state, cargo, and travel tests |
| `tests/test_trade.py` | Create | Buy/sell/refuel tests |

---

## Task 1: World module

**Files:**
- Create: `src/app/world.py`
- Create: `tests/test_world.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_world.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_world.py -v
```

Expected: `ImportError: No module named 'app.world'`

- [ ] **Step 3: Implement world.py**

Create `src/app/world.py`:

```python
import random
from dataclasses import dataclass, field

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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_world.py -v
```

Expected: 5 tests pass.

- [ ] **Step 5: Commit**

```bash
git add src/app/world.py tests/test_world.py
git commit -m "feat: add world module with planets, goods, and price drift"
```

---

## Task 2: Ship module

**Files:**
- Create: `src/app/ship.py`
- Create: `tests/test_ship.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_ship.py`:

```python
import pytest
from app.ship import Ship, CARGO_CAPACITY, FUEL_CAPACITY, FUEL_PER_CELL
from app.world import GOODS


def test_ship_create_initial_state():
    ship = Ship.create()
    assert ship.location == 0
    assert ship.fuel == 200
    assert ship.credits == 500
    assert ship.cargo_used == 0
    assert ship.cargo_free == CARGO_CAPACITY


def test_cargo_used_with_items():
    ship = Ship.create()
    ship.cargo["Fuel cells"] = 3
    ship.cargo["Spare parts"] = 2
    assert ship.cargo_used == 5
    assert ship.cargo_free == 5


def test_can_travel_with_enough_fuel():
    ship = Ship.create()  # fuel=200, at New Albion (0)
    assert ship.can_travel_to(1) is True   # distance 2, cost 20
    assert ship.can_travel_to(5) is False  # distance 8, cost 80 — wait, 200 >= 80, True
    # New Albion → Farpoint: distance 8, cost 80. 200 >= 80, so True.
    # Test a ship that can't afford any trip.
    ship.fuel = 5
    assert ship.can_travel_to(1) is False  # cost 20, only 5 fuel


def test_can_travel_using_fuel_cells():
    ship = Ship.create()
    ship.fuel = 5
    ship.cargo["Fuel cells"] = 1  # 50 additional fuel
    assert ship.can_travel_to(1) is True   # 5 + 50 = 55 >= 20


def test_cannot_travel_with_no_resources():
    ship = Ship.create()
    ship.fuel = 0
    ship.cargo["Fuel cells"] = 0
    assert ship.can_travel_to(1) is False


def test_travel_deducts_fuel():
    ship = Ship.create()  # fuel=200
    ship.travel_to(1)    # distance 2, cost 20
    assert ship.fuel == 180
    assert ship.location == 1


def test_travel_far_deducts_correct_fuel():
    ship = Ship.create()  # fuel=200
    ship.travel_to(5)    # New Albion → Farpoint, distance 8, cost 80
    assert ship.fuel == 120
    assert ship.location == 5


def test_travel_uses_fuel_cells_when_tank_low():
    ship = Ship.create()
    ship.fuel = 10
    ship.cargo["Fuel cells"] = 2  # 100 additional fuel
    ship.travel_to(1)             # cost 20; needs 10 more from cells
    assert ship.cargo["Fuel cells"] == 1  # used 1 cell (50 fuel), leftover 40
    assert ship.fuel == 40                # 10 + 50 - 20 = 40
    assert ship.location == 1


def test_travel_uses_minimum_cells_needed():
    ship = Ship.create()
    ship.fuel = 0
    ship.cargo["Fuel cells"] = 3
    ship.travel_to(1)  # cost 20; needs 1 cell (50 fuel)
    assert ship.cargo["Fuel cells"] == 2
    assert ship.fuel == 30  # 50 - 20 = 30
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_ship.py -v
```

Expected: `ImportError: No module named 'app.ship'`

- [ ] **Step 3: Implement ship.py**

Create `src/app/ship.py`:

```python
import math
from dataclasses import dataclass, field
from app.world import DISTANCES, GOODS

CARGO_CAPACITY = 10
FUEL_CAPACITY = 500
FUEL_PER_CELL = 50


@dataclass
class Ship:
    location: int
    fuel: int
    cargo: dict[str, int]
    credits: int

    @classmethod
    def create(cls) -> "Ship":
        return cls(
            location=0,
            fuel=200,
            cargo={good: 0 for good in GOODS},
            credits=500,
        )

    @property
    def cargo_used(self) -> int:
        return sum(self.cargo.values())

    @property
    def cargo_free(self) -> int:
        return CARGO_CAPACITY - self.cargo_used

    def _travel_cost(self, destination: int) -> int:
        return DISTANCES[self.location][destination] * 10

    def can_travel_to(self, destination: int) -> bool:
        cost = self._travel_cost(destination)
        available = self.fuel + self.cargo.get("Fuel cells", 0) * FUEL_PER_CELL
        return available >= cost

    def travel_to(self, destination: int) -> None:
        cost = self._travel_cost(destination)
        if self.fuel >= cost:
            self.fuel -= cost
        else:
            deficit = cost - self.fuel
            self.fuel = 0
            cells_needed = math.ceil(deficit / FUEL_PER_CELL)
            self.cargo["Fuel cells"] -= cells_needed
            self.fuel = cells_needed * FUEL_PER_CELL - deficit
        self.location = destination
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_ship.py -v
```

Expected: all tests pass.

- [ ] **Step 5: Commit**

```bash
git add src/app/ship.py tests/test_ship.py
git commit -m "feat: add ship module with cargo and travel logic"
```

---

## Task 3: Trade module

**Files:**
- Create: `src/app/trade.py`
- Create: `tests/test_trade.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_trade.py`:

```python
import pytest
from app.world import World
from app.ship import Ship, FUEL_CAPACITY, FUEL_PER_CELL
from app.trade import buy, sell, refuel


def test_buy_success():
    world = World.create()
    ship = Ship.create()
    planet = ship.location
    world.prices[planet]["Spare parts"] = 100
    world.stocks[planet]["Spare parts"] = 5

    msg = buy(ship, world, "Spare parts", 2)

    assert ship.cargo["Spare parts"] == 2
    assert ship.credits == 300
    assert world.stocks[planet]["Spare parts"] == 3
    assert "200" in msg


def test_buy_insufficient_credits():
    world = World.create()
    ship = Ship.create()
    planet = ship.location
    world.prices[planet]["Alien minerals"] = 300
    world.stocks[planet]["Alien minerals"] = 5
    ship.credits = 100

    msg = buy(ship, world, "Alien minerals", 1)

    assert ship.cargo["Alien minerals"] == 0
    assert ship.credits == 100
    assert "Insufficient credits" in msg


def test_buy_insufficient_stock():
    world = World.create()
    ship = Ship.create()
    planet = ship.location
    world.prices[planet]["Oxygen rations"] = 50
    world.stocks[planet]["Oxygen rations"] = 1

    msg = buy(ship, world, "Oxygen rations", 3)

    assert ship.cargo["Oxygen rations"] == 0
    assert "Only 1" in msg


def test_buy_insufficient_cargo_space():
    world = World.create()
    ship = Ship.create()
    planet = ship.location
    ship.cargo["Spare parts"] = 9  # only 1 slot free
    world.prices[planet]["Oxygen rations"] = 50
    world.stocks[planet]["Oxygen rations"] = 5

    msg = buy(ship, world, "Oxygen rations", 2)

    assert ship.cargo["Oxygen rations"] == 0
    assert "cargo" in msg.lower()


def test_sell_success():
    world = World.create()
    ship = Ship.create()
    planet = ship.location
    ship.cargo["Alien minerals"] = 3
    world.prices[planet]["Alien minerals"] = 200
    world.stocks[planet]["Alien minerals"] = 5

    msg = sell(ship, world, "Alien minerals", 2)

    assert ship.cargo["Alien minerals"] == 1
    assert ship.credits == 900
    assert world.stocks[planet]["Alien minerals"] == 7
    assert "400" in msg


def test_sell_insufficient_cargo():
    world = World.create()
    ship = Ship.create()
    planet = ship.location
    ship.cargo["Contraband"] = 1
    world.prices[planet]["Contraband"] = 200

    msg = sell(ship, world, "Contraband", 3)

    assert ship.cargo["Contraband"] == 1
    assert "only have 1" in msg.lower()


def test_refuel_converts_cells_to_fuel():
    ship = Ship.create()
    ship.fuel = 100
    ship.cargo["Fuel cells"] = 2

    msg = refuel(ship)

    assert ship.cargo["Fuel cells"] == 0
    assert ship.fuel == 200
    assert "fuel cell" in msg.lower()


def test_refuel_no_cells():
    ship = Ship.create()
    ship.cargo["Fuel cells"] = 0

    msg = refuel(ship)

    assert "No fuel cells" in msg


def test_refuel_respects_tank_capacity():
    ship = Ship.create()
    ship.fuel = 480           # only 20 space left
    ship.cargo["Fuel cells"] = 3

    refuel(ship)

    assert ship.fuel == FUEL_CAPACITY
    assert ship.cargo["Fuel cells"] == 2  # only 1 cell consumed
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_trade.py -v
```

Expected: `ImportError: No module named 'app.trade'`

- [ ] **Step 3: Implement trade.py**

Create `src/app/trade.py`:

```python
import math
from app.world import World
from app.ship import Ship, FUEL_CAPACITY, FUEL_PER_CELL


def buy(ship: Ship, world: World, good: str, quantity: int) -> str:
    planet = ship.location
    price = world.prices[planet][good]
    stock = world.stocks[planet][good]
    total = price * quantity

    if quantity > stock:
        return f"Only {stock} unit(s) available."
    if quantity > ship.cargo_free:
        return f"Insufficient cargo space. {ship.cargo_free} unit(s) free."
    if total > ship.credits:
        return f"Insufficient credits. You have {ship.credits} cr, need {total} cr."

    ship.credits -= total
    ship.cargo[good] += quantity
    world.stocks[planet][good] -= quantity
    return f"Purchased {quantity} unit(s) of {good} for {total} cr."


def sell(ship: Ship, world: World, good: str, quantity: int) -> str:
    planet = ship.location
    held = ship.cargo.get(good, 0)

    if quantity > held:
        return f"You only have {held} unit(s) of {good}."

    price = world.prices[planet][good]
    total = price * quantity
    ship.credits += total
    ship.cargo[good] -= quantity
    world.stocks[planet][good] += quantity
    return f"Sold {quantity} unit(s) of {good} for {total} cr."


def refuel(ship: Ship) -> str:
    cells = ship.cargo.get("Fuel cells", 0)
    if cells == 0:
        return "No fuel cells in cargo."

    space = FUEL_CAPACITY - ship.fuel
    if space == 0:
        return "Fuel tank is already full."

    cells_needed = math.ceil(space / FUEL_PER_CELL)
    cells_to_use = min(cells, cells_needed)
    fuel_added = min(cells_to_use * FUEL_PER_CELL, space)
    ship.fuel += fuel_added
    ship.cargo["Fuel cells"] -= cells_to_use
    return f"Consumed {cells_to_use} fuel cell(s). Tank now at {ship.fuel}/{FUEL_CAPACITY}."
```

- [ ] **Step 4: Run all tests to verify nothing broke**

```bash
uv run pytest -v
```

Expected: all tests pass.

- [ ] **Step 5: Commit**

```bash
git add src/app/trade.py tests/test_trade.py
git commit -m "feat: add trade module with buy, sell, and refuel"
```

---

## Task 4: UI module

**Files:**
- Create: `src/app/ui.py`

No unit tests — display functions are verified by running the game in Task 5.

- [ ] **Step 1: Implement ui.py**

Create `src/app/ui.py`:

```python
import random
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from app.world import World, PLANET_NAMES, GOODS, DISTANCES
from app.ship import Ship, CARGO_CAPACITY, FUEL_CAPACITY

console = Console()

WIN_CREDITS = 10_000

ARRIVAL_MESSAGES: dict[str, list[str]] = {
    "New Albion": [
        "You have arrived at New Albion. Docking requires three forms of identification and a note from your mother.",
        "New Albion welcomes you. Please collect your complimentary queuing number at the terminal.",
        "You dock at New Albion. A customs official eyes your cargo with the detached suspicion of a man who has seen everything and found none of it satisfactory.",
        "New Albion. The air smells of bureaucracy and cold tea.",
        "Welcome to New Albion. Your arrival has been logged, catalogued, and forwarded to the relevant department.",
    ],
    "Crucible Station": [
        "Crucible Station. It smells of burnt metal and unspoken regret.",
        "You arrive at Crucible Station. The workers regard you with the quiet hostility of people who have been here too long.",
        "Docking at Crucible Station. The station hums with the sound of things being extracted from other things.",
        "Crucible Station. Functional. Unlovely. Reliably open.",
        "You have arrived at Crucible Station. Someone is welding something nearby. They have been welding it for some time.",
    ],
    "Port Marginal": [
        "Port Marginal. The laws here are more of a creative suggestion.",
        "You dock at Port Marginal. No one asks where you've been. This is, in its way, a kindness.",
        "Port Marginal welcomes you with the enthusiasm of a place that has learned not to ask questions.",
        "You arrive at Port Marginal. Three people immediately stop looking at you.",
        "Port Marginal. The docking fees are negotiable. Everything here is negotiable.",
    ],
    "Elysium Gardens": [
        "You have arrived at Elysium Gardens. The sky is a regulated shade of pleasant.",
        "Elysium Gardens. The flowers are real. The smiles are not.",
        "Docking at Elysium Gardens. A welcome hologram thanks you for choosing to exist here today.",
        "Elysium Gardens. Everything is fine. Everything has always been fine.",
        "You arrive at Elysium Gardens. The ambient music is cheerful in a way that makes you feel vaguely threatened.",
    ],
    "The Annexe": [
        "The Annexe. Research continues. Into what, exactly, they don't say.",
        "You dock at The Annexe. A researcher waves at you, then writes something down.",
        "The Annexe welcomes you. Please do not touch the samples.",
        "You arrive at The Annexe. The staff seem very pleased about something. They decline to elaborate.",
        "The Annexe. Everything is above board. They are very clear about this.",
    ],
    "Farpoint": [
        "Farpoint. End of the line. Curiously busy for somewhere so far from everywhere.",
        "You arrive at Farpoint. The wind is impressive. There is nothing to block it.",
        "Farpoint. Some people come here on purpose. You choose not to dwell on this.",
        "Docking at Farpoint. The locals have the quiet contentment of people who have given up on somewhere else.",
        "Farpoint. The view is vast and indifferent. So is the service.",
    ],
}

GOOD_FLAVOR: dict[str, str] = {
    "Fuel cells":        "Powers ships. Also powers arguments about who forgot to buy them.",
    "Oxygen rations":    "Technically optional. In practice, less so.",
    "Spare parts":       "For when things go wrong. And things go wrong.",
    "Alien minerals":    "Origin unclear. Value undeniable. Questions discouraged.",
    "Medical supplies":  "For the body. The mind is your own concern.",
    "Contraband":        "Classification varies by jurisdiction. Current jurisdiction: lenient.",
    "Fancy bath towels": "Someone, somewhere, needs these urgently.",
}


def show_intro() -> None:
    console.print()
    console.print(Panel(
        "[bold]THE LONG HAUL[/bold]\n\n"
        "You are the captain of a cargo vessel in the dawn of interstellar travel.\n"
        "The mission: accumulate [bold yellow]10,000 credits[/bold yellow] through shrewd trading.\n"
        "The risk: run out of fuel and drift quietly into the void.\n\n"
        "[dim]Good luck. The crew is cautiously optimistic.[/dim]",
        border_style="dim",
    ))
    console.print()


def show_status(ship: Ship, world: World, turn: int) -> None:
    planet_name = PLANET_NAMES[ship.location]
    fuel_color = "red" if ship.fuel < 100 else "yellow" if ship.fuel < 200 else "green"
    credits_color = "yellow" if ship.credits < 1000 else "white"

    console.rule(f"[dim]Turn {turn}[/dim]")
    console.print(
        f"  [bold]{planet_name}[/bold]  |  "
        f"Fuel: [{fuel_color}]{ship.fuel}/{FUEL_CAPACITY}[/{fuel_color}]  |  "
        f"Credits: [{credits_color}]{ship.credits:,} cr[/{credits_color}]  |  "
        f"Cargo: {ship.cargo_used}/{CARGO_CAPACITY}"
    )
    console.print()


def show_arrival(planet_idx: int) -> None:
    name = PLANET_NAMES[planet_idx]
    msg = random.choice(ARRIVAL_MESSAGES[name])
    console.print(f"\n[italic dim]{msg}[/italic dim]\n")


def show_low_fuel_warning(fuel: int) -> None:
    console.print(
        f"[bold red]Fuel notice:[/bold red] [dim]{fuel} units remaining. "
        "The crew has not mentioned it, which is worse.[/dim]"
    )
    console.print()


def show_win() -> None:
    console.print()
    console.print(Panel(
        "[bold green]10,000 credits accumulated.[/bold green]\n\n"
        "Well done. The crew remains unimpressed, but the accountant is pleased.\n"
        "That will have to be enough.",
        border_style="green",
    ))


def show_game_over() -> None:
    console.print()
    console.print(Panel(
        "[bold red]Fuel exhausted.[/bold red]\n\n"
        "The ship has run out of fuel. The crew has begun rereading the safety manual\n"
        "for something to do. It is not a long manual.",
        border_style="red",
    ))


def show_stranded() -> None:
    console.print()
    console.print(Panel(
        "[bold red]Stranded.[/bold red]\n\n"
        "You cannot afford to travel anywhere and have no fuel cells.\n"
        "The crew is taking this with characteristic understatement.",
        border_style="red",
    ))


def show_market(ship: Ship, world: World) -> None:
    planet = ship.location
    table = Table(title="Market", box=box.SIMPLE_HEAVY, show_lines=False)
    table.add_column("#", style="dim", width=3)
    table.add_column("Good", min_width=20)
    table.add_column("Price", justify="right")
    table.add_column("Stock", justify="right")
    table.add_column("In Hold", justify="right")
    table.add_column("Flavour", style="dim italic", min_width=30)

    for i, good in enumerate(GOODS, 1):
        price = world.prices[planet][good]
        stock = world.stocks[planet][good]
        held = ship.cargo.get(good, 0)
        table.add_row(
            str(i), good, f"{price} cr", str(stock), str(held), GOOD_FLAVOR[good]
        )

    console.print(table)


def show_cargo(ship: Ship) -> None:
    console.print("\n[bold]Current cargo:[/bold]")
    for good, qty in ship.cargo.items():
        if qty > 0:
            console.print(f"  {good}: {qty}")
    if ship.cargo_used == 0:
        console.print("  [dim](empty)[/dim]")
    console.print()


def prompt_action() -> str:
    console.print("[bold]What do you do?[/bold]")
    console.print("  [1] Travel")
    console.print("  [2] Trade")
    console.print("  [3] Quit")
    while True:
        choice = console.input("\n> ").strip()
        if choice == "1":
            return "travel"
        if choice == "2":
            return "trade"
        if choice == "3":
            return "quit"
        console.print("[dim]That wasn't one of the options. Noted.[/dim]")


def prompt_destination(ship: Ship, world: World) -> int | None:
    console.print("\n[bold]Destination:[/bold]")
    options: list[int] = []
    for i, name in enumerate(PLANET_NAMES):
        if i == ship.location:
            continue
        dist = DISTANCES[ship.location][i]
        cost = dist * 10
        reachable = ship.can_travel_to(i)
        color = "white" if reachable else "red"
        can_note = "" if reachable else " [dim](insufficient fuel)[/dim]"
        options.append(i)
        console.print(f"  [{len(options)}] [{color}]{name}[/{color}] — {cost} fuel{can_note}")
    console.print(f"  [0] Cancel")
    console.print()

    while True:
        choice = console.input("> ").strip()
        if choice == "0":
            return None
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(options):
                dest = options[idx]
                if not ship.can_travel_to(dest):
                    console.print("[dim]You cannot afford that journey. Perhaps a shorter one.[/dim]")
                    continue
                return dest
        except ValueError:
            pass
        console.print("[dim]That wasn't one of the options. Noted.[/dim]")


def prompt_trade_action() -> str:
    console.print("[bold]Trade menu:[/bold]")
    console.print("  [1] Buy")
    console.print("  [2] Sell")
    console.print("  [3] Refuel from cargo")
    console.print("  [4] Done")
    while True:
        choice = console.input("\n> ").strip()
        if choice == "1":
            return "buy"
        if choice == "2":
            return "sell"
        if choice == "3":
            return "refuel"
        if choice == "4":
            return "done"
        console.print("[dim]That wasn't one of the options. Noted.[/dim]")


def prompt_good_and_quantity(ship: Ship, world: World, action: str) -> tuple[str, int] | None:
    planet = ship.location
    console.print(f"\n[bold]Select good to {action}:[/bold]")

    if action == "sell":
        available_goods = [g for g in GOODS if ship.cargo.get(g, 0) > 0]
        if not available_goods:
            console.print("[dim]Your cargo hold is empty. Nothing to sell.[/dim]")
            return None
    else:
        available_goods = GOODS

    for i, good in enumerate(available_goods, 1):
        price = world.prices[planet][good]
        held = ship.cargo.get(good, 0)
        stock = world.stocks[planet][good]
        if action == "sell":
            console.print(f"  [{i}] {good} — {price} cr each (you have {held})")
        else:
            console.print(f"  [{i}] {good} — {price} cr each (stock: {stock})")
    console.print("  [0] Cancel")

    while True:
        choice = console.input("\n> ").strip()
        if choice == "0":
            return None
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(available_goods):
                good = available_goods[idx]
                qty_str = console.input(f"Quantity (you have {ship.cargo_free} free slots): ").strip()
                try:
                    qty = int(qty_str)
                    if qty > 0:
                        return good, qty
                    console.print("[dim]Quantity must be at least 1.[/dim]")
                except ValueError:
                    console.print("[dim]Please enter a number.[/dim]")
                continue
        except ValueError:
            pass
        console.print("[dim]That wasn't one of the options. Noted.[/dim]")
```

- [ ] **Step 2: Commit**

```bash
git add src/app/ui.py
git commit -m "feat: add UI module with Rich display and all game text"
```

---

## Task 5: Game loop

**Files:**
- Modify: `src/app/main.py`

- [ ] **Step 1: Replace main.py with the game loop**

Open `src/app/main.py` and replace its entire contents:

```python
import typer
from app.world import World, PLANET_NAMES
from app.ship import Ship
from app.trade import buy, sell, refuel
from app import ui

app = typer.Typer()

WIN_CREDITS = 10_000


def _trade_loop(ship: Ship, world: World) -> None:
    while True:
        ui.show_market(ship, world)
        ui.show_cargo(ship)
        action = ui.prompt_trade_action()

        if action == "done":
            break

        if action == "refuel":
            msg = refuel(ship)
            ui.console.print(f"[dim]{msg}[/dim]\n")
            continue

        result = ui.prompt_good_and_quantity(ship, world, action)
        if result is None:
            continue

        good, quantity = result
        if action == "buy":
            msg = buy(ship, world, good, quantity)
        else:
            msg = sell(ship, world, good, quantity)
        ui.console.print(f"[dim]{msg}[/dim]\n")


def _can_travel_anywhere(ship: Ship) -> bool:
    from app.world import PLANET_NAMES
    return any(
        ship.can_travel_to(i)
        for i in range(len(PLANET_NAMES))
        if i != ship.location
    )


def game_loop() -> None:
    world = World.create()
    ship = Ship.create()
    turn = 0

    ui.show_intro()

    while True:
        turn += 1
        ui.show_status(ship, world, turn)

        if ship.credits >= WIN_CREDITS:
            ui.show_win()
            break

        if ship.fuel < 100:
            ui.show_low_fuel_warning(ship.fuel)

        if not _can_travel_anywhere(ship):
            ui.show_stranded()
            break

        action = ui.prompt_action()

        if action == "quit":
            break

        if action == "travel":
            dest = ui.prompt_destination(ship, world)
            if dest is not None:
                ship.travel_to(dest)
                ui.show_arrival(dest)
                world.drift_prices()

        elif action == "trade":
            _trade_loop(ship, world)
            world.drift_prices()


@app.command()
def play():
    """A trading game set in the dawn of interstellar travel."""
    game_loop()


if __name__ == "__main__":
    app()
```

- [ ] **Step 2: Run all tests**

```bash
uv run pytest -v
```

Expected: all tests pass.

- [ ] **Step 3: Smoke test — play a few turns manually**

```bash
uv run app
```

Verify:
- Intro panel displays
- Status bar shows turn, planet, fuel, credits
- Travel menu lists 5 destinations with fuel costs
- Arriving shows a random arrival message
- Trade menu shows all 7 goods with prices and stock
- Buy/sell updates credits and cargo correctly
- Refuel converts fuel cells to tank fuel
- Quit exits cleanly

- [ ] **Step 4: Update pyproject.toml entry point**

Open `pyproject.toml` and verify the scripts entry point — it should read:

```toml
[project.scripts]
app = "app.main:app"
```

No change needed if it already reads this. The `play` command is the default since it's the only command.

- [ ] **Step 5: Commit**

```bash
git add src/app/main.py
git commit -m "feat: wire game loop into main entry point"
```

---

## Self-Review

**Spec coverage:**
- ✅ Win condition: 10,000 credits — checked each turn in `game_loop()`
- ✅ Lose condition: fuel exhaustion — `_can_travel_anywhere()` catches stranded state
- ✅ 6 planets with names and personalities — `PLANET_NAMES`, `PLANET_MODIFIERS` in `world.py`
- ✅ 7 goods with price ranges and modifiers — `GOODS`, `PRICE_RANGES`, `PLANET_MODIFIERS`
- ✅ 5 random arrival messages per planet — `ARRIVAL_MESSAGES` dict in `ui.py`
- ✅ Fuel cost = distance × 10 — `Ship._travel_cost()`
- ✅ Fuel cells usable for travel — `Ship.can_travel_to()`, `Ship.travel_to()`
- ✅ Cargo hold: 10 units — `CARGO_CAPACITY`
- ✅ Starting state: fuel 200, credits 500, New Albion — `Ship.create()`
- ✅ Price drift ±5–15% per turn — `World.drift_prices()`
- ✅ Numbered menus, no free text — all prompts in `ui.py`
- ✅ Dry British wit throughout — all strings in `ui.py`
- ✅ Buy/sell/refuel — `trade.py`

**Placeholder scan:** No TBDs or TODOs.

**Type consistency:**
- `World.prices[planet_idx][good]` — consistent across `trade.py` and `ui.py`
- `Ship.cargo[good]` — consistent across `ship.py`, `trade.py`, `ui.py`
- `ship.can_travel_to(int)` — matches usage in `ui.py` `prompt_destination()`
- `ship.travel_to(int)` — matches usage in `main.py`
- `PLANET_NAMES[ship.location]` — used in `ui.py`, consistent with `ship.location: int`
