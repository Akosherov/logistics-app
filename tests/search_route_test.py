import unittest
from datetime import datetime, timedelta

from commands.search_route import SearchRouteCommand
from core.application_data import ApplicationData
from models.location import Location
from models.package import Package
from models.route import RouteStatus
from models.truck import Scania


class SearchRouteCommand_Should(unittest.TestCase):
    def test_search_all_routes_returns_all_routes(self):
        app_data = ApplicationData()
        route1 = app_data.create_route([Location.BRISBANE, Location.SYDNEY], datetime.now() + timedelta(days=1))
        route2 = app_data.create_route([Location.SYDNEY, Location.MELBOURNE], datetime.now() + timedelta(days=2))
        command = SearchRouteCommand(["all"], app_data)
        result = command.execute()
        self.assertIn(str(route1.unique_id), result)
        self.assertIn(str(route2.unique_id), result)

    def test_search_by_route_id_returns_correct_route(self):
        app_data = ApplicationData()
        route = app_data.create_route([Location.BRISBANE, Location.SYDNEY], datetime.now() + timedelta(days=1))
        command = SearchRouteCommand([str(route.unique_id)], app_data)
        result = command.execute()
        self.assertIn(str(route.unique_id), result)

    def test_search_by_invalid_route_id_returns_message(self):
        app_data = ApplicationData()
        command = SearchRouteCommand(["9999"], app_data)
        result = command.execute()
        self.assertEqual(result, "Route #9999 does not exist!")

    def test_search_by_status_returns_matching_routes(self):
        app_data = ApplicationData()
        route = app_data.create_route([Location.BRISBANE, Location.SYDNEY], datetime.now() + timedelta(days=1))
        route.status = RouteStatus.READY
        command = SearchRouteCommand(["READY"], app_data)
        result = command.execute()
        self.assertIn("Brisbane", result)
        self.assertIn("Sydney", result)

    def test_search_by_status_no_matching_routes_returns_message(self):
        app_data = ApplicationData()
        command = SearchRouteCommand(["COMPLETED"], app_data)
        result = command.execute()
        self.assertEqual(result, "No routes found with status 'COMPLETED'")

    def test_search_by_start_and_end_returns_correct_routes(self):
        app_data = ApplicationData()
        app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], datetime.now() + timedelta(days=1)
        )
        command = SearchRouteCommand(["Brisbane | Melbourne"], app_data)
        result = command.execute()
        self.assertIn("Brisbane", result)
        self.assertIn("Melbourne", result)

    def test_search_by_start_and_end_with_no_truck_and_packages_returns_route(self):
        app_data = ApplicationData()
        app_data.create_route([Location.BRISBANE, Location.SYDNEY], datetime.now() + timedelta(days=1))
        command = SearchRouteCommand(["Brisbane | Sydney"], app_data)
        result = command.execute()
        self.assertIn("Brisbane", result)
        self.assertIn("Sydney", result)

    def test_search_by_start_and_end_with_full_truck_does_not_return_route(self):
        app_data = ApplicationData()
        route = app_data.create_route([Location.BRISBANE, Location.SYDNEY], datetime.now() + timedelta(days=1))
        truck = Scania()
        route.assign_truck(truck)
        package = Package(Location.BRISBANE, Location.SYDNEY, truck.capacity_kg, "Alice Smith, @smith")
        route.add_package(package)
        command = SearchRouteCommand(["Brisbane | Sydney"], app_data)
        result = command.execute()
        self.assertEqual(result, "No available routes matching Brisbane -> Sydney")

    def test_invalid_usage_raises_error(self):
        app_data = ApplicationData()
        command = SearchRouteCommand(["Brisbane | Sydney | Melbourne"], app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Invalid usage!", str(context.exception))
