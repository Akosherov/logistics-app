import unittest
from unittest.mock import Mock
import tests.test_data as td
from datetime import datetime, timedelta
from models.package import Package
from models.route import Route, RouteStatus
from models.location import Location


class Route_Should(unittest.TestCase):
    def test_init_setProperties(self):
        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)

        self.assertEqual(td.VALID_STOPS, route.stops)
        self.assertEqual(td.VALID_DEPARTURE_TIME, route.departure_time)
        self.assertEqual(route.status, RouteStatus.PENDING_TRUCK)
        self.assertEqual(route.packages, [])

    def test_init_raisesError_on_duplicate_stops(self):
        with self.assertRaises(ValueError):
            Route([Location.BRISBANE, Location.SYDNEY, Location.BRISBANE], td.VALID_DEPARTURE_TIME)

    def test_init_raisesError_on_past_departure(self):
        past_time = datetime.now() - timedelta(days=1)
        with self.assertRaises(ValueError):
            Route(td.VALID_STOPS, past_time)

    # ===== Package Assignment =====

    def test_add_package_assigns_eta_and_route(self):
        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        package = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        route.add_package(package)
        self.assertIn(package, route.packages)
        self.assertEqual(package.route, route)
        self.assertIsNotNone(package.eta)

    def test_add_package_invalid_stops_raisesError(self):
        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        invalid_package = Package(Location.DARWIN, Location.PERTH, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        with self.assertRaises(ValueError):
            route.add_package(invalid_package)

    def test_add_package_allows_new_package_after_unload(self):
        from models.truck import Scania

        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        truck = Scania()
        route.assign_truck(truck)
        package_a = Package(td.VALID_STOPS[0], td.VALID_STOPS[1], 42000, td.VALID_CUSTOMER_INFO)
        route.add_package(package_a)
        package_b = Package(td.VALID_STOPS[1], td.VALID_STOPS[2], 100, td.VALID_CUSTOMER_INFO)
        route.add_package(package_b)
        self.assertIn(package_a, route.packages)
        self.assertIn(package_b, route.packages)
        start_stop = package_b.start_location
        remaining = route.remaining_capacity_at_stop(start_stop)
        self.assertGreaterEqual(remaining, 0)

    # ===== Truck Assignment =====

    def test_assign_truck_sets_status_and_truck(self):
        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        mock_truck = Mock()
        mock_truck.max_range_km = 10000
        mock_truck.name = "Truck1"
        mock_truck.capacity_kg = 42000   # ← ADD THIS LINE
        route.assign_truck(mock_truck)
        self.assertEqual(route.status, RouteStatus.READY)
        self.assertEqual(route.truck, mock_truck)

    # ===== Helpers =====

    def test_total_package_weight_calculation(self):
        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        route.add_package(td.VALID_PACKAGE)
        route.add_package(td.VALID_PACKAGE_OTHER)
        expected_weight = td.VALID_PACKAGE.weight + td.VALID_PACKAGE_OTHER.weight
        self.assertEqual(route.total_package_weight, expected_weight)

    def test_remaining_capacity_no_truck(self):
        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        self.assertEqual(route.remaining_capacity_at_stop(td.VALID_STOPS[0]), 0)
        self.assertEqual(route.remaining_capacity_at_stop(td.VALID_STOPS[1]), 0)

    def test_distance_km_calculation(self):
        route = td.VALID_ROUTE
        distance = route.distance_km
        self.assertIsInstance(distance, int)
        self.assertGreater(distance, 0)

    def test_next_stop_returns_future_stop(self):
        route = td.VALID_ROUTE
        self.assertIn(route.next_stop, [stop.value for stop in td.VALID_STOPS[1:]])

    def test_complete_route_sets_status_and_releases_truck(self):
        route = td.VALID_ROUTE
        mock_truck = Mock()
        route.truck = mock_truck
        route.status = RouteStatus.IN_PROGRESS
        route.complete_route()
        self.assertEqual(route.status, RouteStatus.COMPLETED)
        self.assertIsNone(route.truck)
        mock_truck.release_from_route.assert_called_once()

    def test_str_contains_all_info(self):
        route = Route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        string = str(route)
        self.assertIn(f"Route ID: {route.unique_id}", string)
        for stop in td.VALID_STOPS:
            self.assertIn(stop.value, string)
        self.assertIn("Departure:", string)
        self.assertIn("Packages: 0", string)
        self.assertIn("Truck: Not Assigned", string)
        self.assertIn("Status: Pending Truck", string)
