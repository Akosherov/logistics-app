from core.application_data import ApplicationData
from models.location import Location
from models.route import RouteStatus


class SearchRouteCommand:
    def __init__(self, params, app_data: ApplicationData):
        full_input = " ".join(params)
        self._params = [p.strip() for p in full_input.split("|")]
        self._app_data = app_data

    def execute(self):
        routes = self._app_data.list_all_routes()

        if len(self._params) == 1 and self._params[0].lower() == "all":
            return "\n".join(str(route) for route in routes) if routes else "No Routes Available."
        if len(self._params) == 1 and self._params[0].isdigit():
            route_id = int(self._params[0])
            route = self._app_data.get_route(route_id)
            return str(route) if route else f"Route #{route_id} does not exist!"
        if len(self._params) == 1:
            try:
                status_enum = RouteStatus[self._params[0].replace(" ", "_").upper()]
            except KeyError:
                raise ValueError(f"Invalid route status '{self._params[0]}'")

            if status_enum == RouteStatus.IN_PROGRESS:
                raise ValueError(
                    "Cannot search for routes in progress via SearchRouteCommand. Use ViewRoute with manager access."
                )

            valid_routes = [route for route in routes if route.status == status_enum]

            if not valid_routes:
                return f"No routes found with status '{self._params[0]}'"

            return self._format_routes(valid_routes)

        if len(self._params) == 2:
            start, end = [Location.string(param.strip()) for param in self._params]
            valid_routes = []
            for route in routes:
                if start in route.stops and end in route.stops:
                    if route.stops.index(start) < route.stops.index(end):
                        if route.truck:
                            remaining = route.remaining_capacity_at_stop(start)
                            if remaining > 0:
                                valid_routes.append(route)
                        else:
                            valid_routes.append(route)
            if not valid_routes:
                return f"No available routes matching {start.value} -> {end.value}"

            return self._format_routes(valid_routes)

        raise ValueError("Invalid usage! Use 'all', route id, start end, or route status")

    def _format_routes(self, routes):
        # Helper to format routes nicely
        formatted = []
        for route in routes:
            stop_strs = [
                f"{stop.value}({route.arrival_times[stop].strftime('%b %d %Y, %H:%M')})"
                for stop in route.stops
                if stop in route.arrival_times
            ]
            formatted.append(" -> ".join(stop_strs))
        return "\n".join(formatted)
