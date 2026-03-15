import unittest
from datetime import datetime, timedelta

from commands.create_route import CreateRouteCommand
from core.application_data import ApplicationData
from models.location import Location
from models.truck import Scania


FUTURE_DT = datetime.now() + timedelta(days=365)
FUTURE = FUTURE_DT.strftime("%b %d %Y %H:%M")
FUTURE2 = (FUTURE_DT + timedelta(days=2)).strftime("%b %d %Y %H:%M")


class CreateRouteCommand_Should(unittest.TestCase):
    def test_create_route_successfully(self):
        app_data = ApplicationData()
        # Single string parameter with "|" separators
        params = [f"Brisbane|Sydney|Melbourne|{FUTURE}"]
        command = CreateRouteCommand(params, app_data)
        result = command.execute()

        self.assertIn("Route created successfully. Route ID:", result)
        self.assertEqual(len(app_data._routes), 1)
        route = app_data._routes[0]
        self.assertEqual(route.stops, [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE])
        self.assertEqual(route.departure_time.strftime("%b %d %Y %H:%M"), FUTURE)
        self.assertEqual(route.status.name, "PENDING_TRUCK")

    def test_raises_error_on_insufficient_params(self):
        app_data = ApplicationData()
        params = ["Sydney"]
        command = CreateRouteCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("You must provide at least 1 stop and a departure time.", str(context.exception))

    def test_raises_error_in_ivalid_location(self):
        app_data = ApplicationData()
        params = ["Brisbane | Plovdiv | Melbourne | {FUTURE}"]
        command = CreateRouteCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Invalid location: Plovdiv", str(context.exception))

    def test_raises_error_on_invalid_departure_format(self):
        app_data = ApplicationData()
        params = ["Brisbane | Sydney | Melbourne | 2025-10-10 06:00"]
        command = CreateRouteCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Departure time must be in format 'Oct 10 2025 06:00'", str(context.exception))
        pass

    def test_route_must_have_at_least_two_stops(self):
        app_data = ApplicationData()
        params = [f"Brisbane | {FUTURE}"]
        command = CreateRouteCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Route must have at least 2 stops!", str(context.exception))

    def test_multiple_routes_have_unique_ids(self):
        app_data = ApplicationData()
        params1 = [f"Brisbane | Sydney | Melbourne | {FUTURE}"]
        params2 = [f"Sydney | Melbourne | Adelaide | {FUTURE2}"]
        CreateRouteCommand(params1, app_data).execute()
        CreateRouteCommand(params2, app_data).execute()
        self.assertNotEqual(app_data._routes[0].unique_id, app_data._routes[1].unique_id)

    def test_route_with_duplicate_stops_raises_error(self):
        app_data = ApplicationData()
        params = ["Brisbane | Sydney | Brisbane | {FUTURE}"]
        with self.assertRaises(ValueError):
            CreateRouteCommand(params, app_data).execute()

    def test_departure_time_in_the_past_raises_error(self):
        app_data = ApplicationData()
        past_time = (datetime.now().replace(microsecond=0) - timedelta(days=1)).strftime("%b %d %Y %H:%M")
        params = [f"Brisbane | Sydney | {past_time}"]
        with self.assertRaises(ValueError):
            CreateRouteCommand(params, app_data).execute()

    def test_route_calculates_arrival_times_correctly(self):
        app_data = ApplicationData()
        params = [f"Brisbane | Sydney | Melbourne | {FUTURE}"]
        CreateRouteCommand(params, app_data).execute()
        route = app_data._routes[0]
        self.assertIn(route.stops[0], route.arrival_times)
        self.assertIn(route.stops[1], route.arrival_times)
        self.assertIn(route.stops[2], route.arrival_times)
        self.assertEqual(route.arrival_times[route.stops[0]], route.departure_time)
        self.assertLess(route.arrival_times[route.stops[0]], route.arrival_times[route.stops[1]])
        self.assertLess(route.arrival_times[route.stops[1]], route.arrival_times[route.stops[2]])

    def test_assign_truck_fails_if_route_exceeds_truck_range(self):
        app_data = ApplicationData()
        stops = [
            Location.BRISBANE,
            Location.SYDNEY,
            Location.MELBOURNE,
            Location.ADELAIDE,
            Location.DARWIN,
            Location.PERTH,
        ]
        params = [" | ".join([s.value for s in stops] + [FUTURE])]
        CreateRouteCommand(params, app_data).execute()
        route = app_data._routes[0]
        truck = Scania()  # max_range_km = 8000
        with self.assertRaises(ValueError) as context:
            route.assign_truck(truck)
        self.assertIn("route will exceed its range", str(context.exception))
