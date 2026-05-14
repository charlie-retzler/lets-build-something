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
