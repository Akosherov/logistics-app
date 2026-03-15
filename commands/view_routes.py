import os

from commands.validation_helpers import validate_params_count
from core.application_data import ApplicationData


class ViewRoute:
    MANAGER_PASSWORD = os.getenv("MANAGER_PASSWORD", "manager123")

    def __init__(self, params, app_data: ApplicationData):
        validate_params_count(params, 1)
        self.params = params
        self.app_data = app_data

    def execute(self):
        arg = self.params[0].lower()

        if arg == "in_progress":
            password = input("Enter manager password to view route in progress: ")
            if password != self.MANAGER_PASSWORD:
                raise ValueError("Only managers can use this feature!")
            routes = self.app_data.list_routes_in_progress()
            return (
                "\n".join(
                    f"Route in progress: "
                    f"Route ID: {r.unique_id} with stops {" -> ".join([stop.value for stop in r.stops])},"
                    f" delivery weight: {r.total_package_weight} and expected stop: {r.next_stop}."
                    for r in routes
                )
                if routes
                else "No routes in progress."
            )

        try:
            route_id = int(arg)
            route = self.app_data.find_routes_by_id(route_id)
            return str(route)
        except ValueError:
            raise ValueError(f"Invalid input: '{arg} is neither a valid route ID nor 'in_progress")
