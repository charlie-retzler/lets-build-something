import math
from dataclasses import dataclass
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
        self.fuel = min(self.fuel, FUEL_CAPACITY)
        self.location = destination
