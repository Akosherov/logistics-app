from datetime import datetime
from models.package import Package, PackageStatus
from models.customer import Customer
from models.location import Location
from models.route import Route, RouteStatus
from typing import List
from models.truck import Truck, Scania, Man, Actros
from core.utilities import validate_locations


class ApplicationData:
    def __init__(self):
        self._packages: List[Package] = []
        self._routes: List[Route] = []
        self._trucks: List[Truck] = []

    @property
    def packages(self):
        return tuple(self._packages)

    @property
    def routes(self):
        return tuple(self._routes)

    @property
    def trucks(self):
        return tuple(self._trucks)

    # ===== Package Methods =====

    def create_package(
        self, start_location: Location, end_location: Location, weight: float, customer_info: Customer
    ) -> Package:
        start_location_enum, end_location_enum = validate_locations(start_location, end_location)

        for pkg in self._packages:
            if (
                pkg.start_location == start_location_enum
                and pkg.end_location == end_location_enum
                and pkg.weight == weight
                and pkg.customer_info.name.strip().lower() == customer_info.name.strip().lower()
                and pkg.customer_info.email.strip().lower() == customer_info.email.strip().lower()
            ):
                raise ValueError("Package with the same details already exists!")

        package = Package(start_location_enum, end_location_enum, weight, customer_info)
        self._packages.append(package)
        return package

    def get_package(self, package_id: int) -> Package | None:
        return next((package for package in self._packages if package.unique_package_id == package_id), None)

    def list_all_packages(self):
        return tuple(self._packages)

    def list_unassigned_packages(self):
        return tuple(package for package in self._packages if package.status == PackageStatus.UNASSIGNED)

    def find_packages_by_id(self, package_id: int) -> Package:
        package = self.get_package(package_id)
        if package is None:
            raise ValueError(f"Package ID #{package_id} does not exist!")
        return package

    def mark_package_status(self, package_id: int, status: PackageStatus):
        package = self.find_packages_by_id(package_id)
        package.status = status

    # ===== Route Methods =====

    def create_route(self, stops: List[Location], departure_time: datetime | str) -> Route:
        route = Route(stops, departure_time)
        self._routes.append(route)
        return route

    def get_route(self, route_id: int) -> Route | None:
        return next((route for route in self._routes if route.unique_id == route_id), None)

    def list_all_routes(self):
        return tuple(self._routes)

    def list_routes_in_progress(self):
        return tuple(route for route in self._routes if route.status == RouteStatus.IN_PROGRESS)

    def find_routes_by_id(self, route_id: int) -> Route:
        route = self.get_route(route_id)
        if route is None:
            raise ValueError(f"Route ID #{route_id} does not exist!")
        return route

    def mark_route_status(self, route_id: int, status: RouteStatus):
        route = self.find_routes_by_id(route_id)
        route.status = status

    def start_route(self, route_id: int):
        route = self.find_routes_by_id(route_id)
        if route.status != RouteStatus.READY:
            raise ValueError(
                f"Route #{route_id} cannot be started. "
                f"Current status: '{route.status.value}'. Route must be in 'Ready for Departure' status."
            )
        route.status = RouteStatus.IN_PROGRESS

    def assign_truck_to_route(self, route_id: int, truck_id: int):
        route = self.find_routes_by_id(route_id)
        truck = self.find_truck_by_id(truck_id)
        route.assign_truck(truck)
        truck.assign_to_route(route)

    def assign_packages_to_route(self, route: Route, package_ids: List[int]):
        for package_id in package_ids:
            package = self.find_packages_by_id(package_id)
            if package.route is not None:
                raise ValueError(f"Package ID #{package_id} is already assigned to a route!")
            route.add_package(package)

    def complete_route(self, route_id: int):
        route = self.find_routes_by_id(route_id)
        route.complete_route()

    # ===== Counts =====

    def count_packages(self) -> int:
        return len(self._packages)

    def count_unassigned_packages(self) -> int:
        return len([package for package in self._packages if package.status == PackageStatus.UNASSIGNED])

    def count_routes(self) -> int:
        return len(self._routes)

    def count_available_trucks(self, route) -> int:
        return len([truck for truck in self._trucks if truck.is_truck_available(route)])

    # ===== Truck Methods =====

    def create_truck(self, value):
        if value == "Scania":
            truck = Scania()
        elif value == "Man":
            truck = Man()
        elif value == "Actros":
            truck = Actros()
        else:
            raise ValueError(f"Unknown truck type: {value}.")
        self._trucks.append(truck)
        return truck

    def find_truck_by_id(self, id: int):
        for truck in self.trucks:
            if truck.id == id:
                return truck
        raise ValueError(f"Truck with ID #{id} does not exist!")
