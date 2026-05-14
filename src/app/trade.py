import math
from app.world import World
from app.ship import Ship, FUEL_CAPACITY, FUEL_PER_CELL


def buy(ship: Ship, world: World, good: str, quantity: int) -> str:
    if quantity <= 0:
        return "Quantity must be at least 1."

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
    if quantity <= 0:
        return "Quantity must be at least 1."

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
