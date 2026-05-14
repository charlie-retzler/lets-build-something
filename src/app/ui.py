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
    console.print("  [0] Cancel")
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
