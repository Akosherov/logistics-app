from enum import Enum
from datetime import datetime
from models.customer import Customer
from models.location import Location
from core.utilities import validate_weight, format_eta, validate_locations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.route import Route


class PackageStatus(Enum):
    UNASSIGNED = "Unassigned"
    ONROUTE = "On Route"
    DELIVERED = "Delivered"


class Package:
    _next_id = 1000

    @classmethod
    def next_package_id(cls) -> int:
        package_id = cls._next_id
        cls._next_id += 1
        return package_id

    def __init__(
        self, start_location: str | Location, end_location: str | Location, weight: float, customer_info: Customer
    ):
        self.unique_package_id = self.next_package_id()
        self.start_location, self.end_location = validate_locations(start_location, end_location)
        self.weight = weight
        self.customer_info = customer_info

        self.route: Route | None = None
        self.eta: datetime | None = None
        self.status: PackageStatus = PackageStatus.UNASSIGNED

    # ===== Location Properties =====

    @property
    def start_location(self) -> Location:
        return self._start_location

    @start_location.setter
    def start_location(self, value: str | Location):
        self._start_location = value if isinstance(value, Location) else Location.string(value)

    @property
    def end_location(self) -> Location:
        return self._end_location

    @end_location.setter
    def end_location(self, value: str | Location):
        self._end_location = value if isinstance(value, Location) else Location.string(value)

    # ===== Weight Properties =====

    @property
    def weight(self):
        return self._weight

    @weight.setter
    def weight(self, value: float):
        self._weight = validate_weight(value)

    # ===== Route Assignment =====

    def assign_to_route(self, route: "Route"):
        self.route = route
        self.status = PackageStatus.ONROUTE

    # ===== ETA =====

    @property
    def eta_str(self):
        return format_eta(self.eta)

    # ===== String Representation =====

    def __str__(self):
        return (
            f"Package ID: {self.unique_package_id},\n "
            f"From: {self.start_location.value}, To: {self.end_location.value},\n "
            f"Weight: {self.weight:.0f}kg, Expected arrival: {self.eta_str},\n "
            f"Customer: {self.customer_info.name},\n "
            f"Customer Email: {self.customer_info.email},\n "
            f"Status: {self.status.value}"
        )
