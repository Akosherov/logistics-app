import unittest
import tests.test_data as td

from core.application_data import ApplicationData
from models.package import PackageStatus
from models.route import RouteStatus
from models.truck import Scania, Man, Actros


class AppDataShould(unittest.TestCase):

    # ===== Package tests =====

    def test_properties_returnCorrectTypes(self):
        app_data = ApplicationData()
        self.assertIsInstance(app_data.packages, tuple)
        self.assertIsInstance(app_data.routes, tuple)
        self.assertIsInstance(app_data.trucks, tuple)

    def test_create_package_creates_successfully(self):
        app_data = ApplicationData()

        app_data.create_package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)

        self.assertEqual(1, len(app_data.packages))

    def test_create_package_duplicate_raises_error(self):
        app_data = ApplicationData()
        with self.assertRaises(ValueError):
            app_data.create_package(
                td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
            )
            app_data.create_package(
                td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
            )

    def test_get_package_by_id(self):
        app_data = ApplicationData()
        package = app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )

        pkg = app_data.get_package(package.unique_package_id)

        self.assertEqual(package, pkg)

    def test_get_package_by_id_returns_none(self):
        app_data = ApplicationData()

        pkg = app_data.get_package(1000)

        self.assertIsNone(pkg)

    def test_list_all_packages_successfully(self):
        app_data = ApplicationData()

        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )

        result = app_data.list_all_packages()

        self.assertEqual(app_data.packages, result)

    def test_list_unassigned_packages_successfully(self):
        app_data = ApplicationData()

        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )

        result = app_data.list_unassigned_packages()

        self.assertEqual(app_data.packages, result)

    def test_find_packages_by_id_successfully(self):
        app_data = ApplicationData()

        package = app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )

        result = app_data.find_packages_by_id(package.unique_package_id)

        self.assertEqual(package, result)

    def test_find_packages_by_id_raises_error_when_no_packages(self):
        app_data = ApplicationData()
        with self.assertRaises(ValueError):
            app_data.find_packages_by_id(1000)

    def test_mark_package_status_successfully(self):
        app_data = ApplicationData()
        package = app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        app_data.mark_package_status(package.unique_package_id, PackageStatus.ONROUTE)

        self.assertEqual(PackageStatus.ONROUTE, package.status)

    # ===== Route tests =====

    def test_create_route_successfully(self):
        app_data = ApplicationData()
        route = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)

        self.assertEqual(1, len(app_data.routes))
        self.assertEqual(route, app_data.routes[0])

    def test_get_route_by_id(self):
        app_data = ApplicationData()
        route = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)

        result = app_data.get_route(route.unique_id)
        self.assertEqual(route, result)

    def test_get_route_returns_none_when_not_found(self):
        app_data = ApplicationData()
        self.assertIsNone(app_data.get_route(1234))

    def test_find_routes_by_id_successfully(self):
        app_data = ApplicationData()
        route = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        result = app_data.find_routes_by_id(route.unique_id)
        self.assertEqual(route, result)

    def test_find_routes_by_id_raises_error_when_not_found(self):
        app_data = ApplicationData()
        with self.assertRaises(ValueError):
            app_data.find_routes_by_id(9999)

    def test_mark_route_status_successfully(self):
        app_data = ApplicationData()
        route = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        app_data.mark_route_status(route.unique_id, RouteStatus.IN_PROGRESS)
        self.assertEqual(RouteStatus.IN_PROGRESS, route.status)

    def test_list_routes_in_progress_filters_correctly(self):
        app_data = ApplicationData()
        route1 = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        route2 = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        app_data.mark_route_status(route1.unique_id, RouteStatus.IN_PROGRESS)
        result = app_data.list_routes_in_progress()
        self.assertIn(route1, result)
        self.assertNotIn(route2, result)

    def test_complete_route_sets_status_and_releases_truck(self):
        app_data = ApplicationData()
        route = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")
        route.assign_truck(truck)
        app_data.mark_route_status(route.unique_id, RouteStatus.IN_PROGRESS)
        app_data.complete_route(route.unique_id)
        self.assertEqual(RouteStatus.COMPLETED, route.status)
        self.assertIsNone(route.truck)

    # ===== Truck tests =====

    def test_create_truck_creates_correct_subclass(self):
        app_data = ApplicationData()
        scania = app_data.create_truck("Scania")
        man = app_data.create_truck("Man")
        actros = app_data.create_truck("Actros")
        self.assertIsInstance(scania, Scania)
        self.assertIsInstance(man, Man)
        self.assertIsInstance(actros, Actros)

    def test_find_truck_by_id_successfully(self):
        app_data = ApplicationData()
        truck = app_data.create_truck("Scania")
        found = app_data.find_truck_by_id(truck.id)
        self.assertEqual(truck, found)

    def test_find_truck_by_id_raises_error_when_not_found(self):
        app_data = ApplicationData()
        with self.assertRaises(ValueError):
            app_data.find_truck_by_id(1234)

    def test_assign_truck_to_route_successfully(self):
        app_data = ApplicationData()
        route = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")
        app_data.assign_truck_to_route(route.unique_id, truck.id)
        self.assertEqual(route.truck, truck)
        self.assertEqual(route.status, RouteStatus.READY)

    def test_assign_truck_to_nonexistent_route_raises_error(self):
        app_data = ApplicationData()
        truck = app_data.create_truck("Scania")
        with self.assertRaises(ValueError):
            app_data.assign_truck_to_route(9999, truck.id)

    # ===== Counts tests =====

    def test_count_packages_successfully(self):
        app_data = ApplicationData()

        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )

        app_data.count_packages()

        self.assertEqual(1, len(app_data.packages))

    def test_count_unassigned_packages_successfully(self):
        app_data = ApplicationData()

        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )

        result = app_data.count_unassigned_packages()

        self.assertEqual(1, result)

    def test_count_routes_successfully(self):
        app_data = ApplicationData()

        app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)

        app_data.count_routes()

        self.assertEqual(1, len(app_data.routes))

    def test_count_available_trucks_successfully(self):
        app_data = ApplicationData()
        app_data.create_truck("Scania")
        route = app_data.create_route(td.VALID_STOPS, td.VALID_DEPARTURE_TIME)
        result = app_data.count_available_trucks(route)
        self.assertEqual(1, result)
