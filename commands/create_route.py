from core.application_data import ApplicationData
from models.location import Location
from datetime import datetime


class CreateRouteCommand:

    def __init__(self, params, app_data: ApplicationData):
        self._params = params
        self.app_data = app_data

    def execute(self) -> str:
        if not self._params or not self._params[0].strip():
            raise ValueError("You must provide at least 1 stop and a departure time ...")

        full_input = " ".join(self._params).strip()

        parts = [p.strip() for p in full_input.split("|")]
        if len(parts) < 2:
            raise ValueError("You must provide at least 1 stop and a departure time.")

        *stop_strings, departure_time_str = parts
        stops_list = [Location.string(s) for s in stop_strings]

        try:
            departure_time = datetime.strptime(departure_time_str, "%b %d %Y %H:%M")
        except ValueError:
            raise ValueError("Departure time must be in format 'Oct 10 2025 06:00'")

        if len(stops_list) < 2:
            raise ValueError("Route must have at least 2 stops!")

        route = self.app_data.create_route(stops_list, departure_time)

        return f"Route created successfully. Route ID: {route.unique_id}"
