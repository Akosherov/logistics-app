from core.application_data import ApplicationData
from commands.validation_helpers import try_parse_int


class AssignPackageToRoute:
    def __init__(self, params, app_data: ApplicationData):
        if len(params) < 2:
            raise ValueError("Missing parameters: at least one package ID and a route ID are required.")
        self.app_data = app_data
        # All params except last are package IDs
        self._package_ids = [try_parse_int(package) for package in params[:-1]]
        # Last param is route ID
        self._route_id = try_parse_int(params[-1])

    def execute(self):
        route = self.app_data.find_routes_by_id(self._route_id)

        messages = []

        for package_id in self._package_ids:
            package = self.app_data.find_packages_by_id(package_id)

            package_start = package.start_location
            package_end = package.end_location

            if package_start not in route.stops or package_end not in route.stops:
                raise ValueError(f"Package ID {package_id} route doesn't match this route's stops.")
            if route.stops.index(package_start) >= route.stops.index(package_end):
                raise ValueError(f"Package ID {package_id} start must come before end in the route.")
            if route.truck:
                cap = route.remaining_capacity_at_stop(package_start)
                if package.weight > cap:
                    messages.append(
                        f"Cannot add package {package_id}, exceeds remaining truck capacity ({cap:.0f}kg) at this stop!"
                    )
                    continue

            route.add_package(package)
            remaining_str = (
                f"{route.remaining_capacity_at_stop(package_start):.0f}kg"
                if route.truck else "N/A (no truck assigned)"
            )
            messages.append(
                f"Package with ID {package_id} added to route with ID {self._route_id}. "
                f"Remaining Truck capacity at start location: {remaining_str}"
            )

        return "\n".join(messages)
