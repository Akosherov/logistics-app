from core.application_data import ApplicationData
from commands.validation_helpers import validate_params_count, try_parse_int
from core.utilities import calculate_route_distance


class AssignTruckCommand:
    def __init__(self, params, app_data: ApplicationData):
        validate_params_count(params, 1)
        self._app_data = app_data
        self.params = try_parse_int(params[0])

    def execute(self):
        route_id = self.params
        route = self._app_data.find_routes_by_id(route_id)
        distance = calculate_route_distance(route.stops)
        truck = None
        for t in self._app_data._trucks:
            if t.is_truck_available(route) and t._max_range_km >= distance:
                truck = t
                break
        if truck is None:
            try:
                if distance <= 8000:
                    truck = self._app_data.create_truck("Scania")
                elif distance <= 10000:
                    truck = self._app_data.create_truck("Man")
                elif distance <= 13000:
                    truck = self._app_data.create_truck("Actros")
                else:
                    return "No truck in the fleet can cover this route distance."
            except ValueError:
                return "There are no available trucks at the moment. Waiting for the next free one!"
        route.assign_truck(truck)
        truck.assign_to_route(route)
        return f"Truck with ID {truck.id} assigned to route with ID {route_id}"
