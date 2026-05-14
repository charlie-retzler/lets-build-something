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

        action = ui.prompt_action()

        if action == "quit":
            break

        if action == "travel":
            if not _can_travel_anywhere(ship):
                ui.show_stranded()
                break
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
