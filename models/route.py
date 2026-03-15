from datetime import datetime
from enum import Enum
from models.location import Location
from core.utilities import calculate_arrival_times, calculate_route_distance, next_stop_from_eta
from models.package import PackageStatus
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.package import Package
    from models.truck import Truck


class RouteStatus(Enum):
    PENDING_TRUCK = "Pending Truck"
    READY = "Ready for Departure"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"


class Route:
    _next_id = 20000
    datetime_format = "%b %d %Y, %H:%M"

    @classmethod
    def next_route_id(cls) -> int:
        route_id = cls._next_id
        cls._next_id += 1
        return route_id

    def __init__(self, stops: list[str | Location], departure_time: datetime | str):
        if len(stops) < 2:
            raise ValueError("A route must have a start and end location.")
        if len(stops) != len(set(stops)):
            raise ValueError("Route cannot contain duplicate locations.")

        self.unique_id = self.next_route_id()
        self.stops = [stop if isinstance(stop, Location) else Location.string(stop) for stop in stops]

        if isinstance(departure_time, str):
            try:
                departure_time = datetime.strptime(departure_time, "%b %d %Y %H:%M")
            except ValueError:
                raise ValueError("Departure time must be in format 'Mon DD YYYY HH:MM' e.g 'Oct 10 2025 06:00'.")
        if departure_time < datetime.now():
            raise ValueError("Cannot create a route with a departure time in the past!")

        self.departure_time = departure_time
        self.arrival_times: dict[Location, datetime] = {}
        self.packages: list[Package] = []
        self.truck: Truck | None = None
        self.status = RouteStatus.PENDING_TRUCK
        self.calculate_arrival_times()

    # ===== Package Assignment =====

    def can_add_package(self, new_package: "Package") -> bool:
        if not self.truck:
            return True
        start_index = self.stops.index(new_package.start_location)
        end_index = self.stops.index(new_package.end_location)

        stop_weights = [0] * len(self.stops)
        for pkg in self.packages:
            pkg_start = self.stops.index(pkg.start_location)
            pkg_end = self.stops.index(pkg.end_location)
            for i in range(pkg_start, pkg_end):
                stop_weights[i] += pkg.weight
        for i in range(start_index, end_index):
            if stop_weights[i] + new_package.weight > self.truck.capacity_kg:
                return False
        return True

    def add_package(self, package: "Package"):
        if package.start_location not in self.stops or package.end_location not in self.stops:
            raise ValueError("Package route doesn't match this route's stops.")
        if self.stops.index(package.start_location) >= self.stops.index(package.end_location):
            raise ValueError("Package end location must come after start location in the route sequence.")
        if package in self.packages:
            raise ValueError(f"Package {package.unique_package_id} already assigned to this route.")
        if not self.can_add_package(package):
            remaining = self.truck.capacity_kg if self.truck else 0
            raise ValueError(
                f"""
                Cannot add package {package.unique_package_id},
                exceeds remaining truck capacity {remaining:.0f}kg for this stop!
                """
            )

        self.packages.append(package)
        package.eta = self.arrival_times.get(package.end_location)
        package.assign_to_route(self)

    # ===== Truck Assignment =====

    def assign_truck(self, truck: "Truck"):
        if self.status != RouteStatus.PENDING_TRUCK:
            raise ValueError(f"Cannot assign truck when route status is {self.status.value}")
        if self.truck is not None:
            raise Exception(f"Route {self.unique_id} already has a truck assigned.")
        if self.distance_km > truck.max_range_km:
            raise ValueError(f"Cannot assign Truck #{truck.id}, route will exceed its range!")
        if self.total_package_weight > truck.capacity_kg:
            raise ValueError(
                f"Cannot assign Truck #{truck.id}, "
                f"packages exceed its capacity of {truck.capacity_kg}kg!"
            )

        self.truck = truck
        self.status = RouteStatus.READY

    # ===== Helpers =====

    @property
    def total_package_weight(self) -> float:
        return sum(package.weight for package in self.packages)

    def remaining_capacity_at_stop(self, stop: Location) -> float:
        if not self.truck:
            return 0
        active_weight = sum(
            pkg.weight
            for pkg in self.packages
            if self.stops.index(pkg.start_location) <= self.stops.index(stop) < self.stops.index(pkg.end_location)
        )
        return max(self.truck.capacity_kg - active_weight, 0)

    @property
    def distance_km(self) -> int:
        return calculate_route_distance(self.stops)

    def calculate_arrival_times(self):
        self.arrival_times = calculate_arrival_times(self.stops, self.departure_time)
        for package in self.packages:
            package.eta = self.arrival_times.get(package.end_location)

    @property
    def next_stop(self) -> str:
        return next_stop_from_eta(self.stops, self.arrival_times, datetime.now())

    def complete_route(self):
        if self.status != RouteStatus.IN_PROGRESS:
            raise ValueError("Can only complete route that is in progress!")
        self.status = RouteStatus.COMPLETED
        for package in self.packages:
            package.status = PackageStatus.DELIVERED
        if self.truck:
            self.truck.release_from_route()
            self.truck = None

    def __str__(self):
        stop_strs = [
            (
                f"{stop.value}({self.arrival_times[stop].strftime(self.datetime_format)})"
                if stop in self.arrival_times
                else stop.value
            )
            for stop in self.stops
        ]
        stops_formatted = " -> ".join(stop_strs)

        return (
            f"Route ID: {self.unique_id},\n "
            f"Stops: {stops_formatted}\n "
            f"Departure: {self.departure_time.strftime(self.datetime_format)}\n "
            f"Packages: {len(self.packages)}\n "
            f"Truck: {self.truck.name if self.truck else 'Not Assigned'}\n "
            f"Status: {self.status.value}\n "
            f"Next Stop: {self.next_stop}"
        )
