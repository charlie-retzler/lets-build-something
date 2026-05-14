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


def test_buy_zero_quantity():
    world = World.create()
    ship = Ship.create()
    msg = buy(ship, world, "Spare parts", 0)
    assert "Quantity must be at least 1" in msg
    assert ship.cargo["Spare parts"] == 0


def test_sell_negative_quantity():
    world = World.create()
    ship = Ship.create()
    ship.cargo["Contraband"] = 2
    msg = sell(ship, world, "Contraband", -1)
    assert "Quantity must be at least 1" in msg
    assert ship.cargo["Contraband"] == 2
