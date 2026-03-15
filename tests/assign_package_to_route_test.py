import unittest
import tests.test_data as td

from core.application_data import ApplicationData
from models.customer import Customer
from models.location import Location
from commands.assign_package_to_route import AssignPackageToRoute
from models.package import Package
from models.route import Route
from models.truck import Scania, Man, Actros


class AssignPackageToRouteShould(unittest.TestCase):

    def setUp(self):
        Package._next_id = 1000
        Route._next_id = 20000
        Scania._next_id = 1000
        Man._next_id = 1010
        Actros._next_id = 1025

    def test_assign_package_should_assign_successfully(self):
        app_data = ApplicationData()
        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        route = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")

        route.assign_truck(truck)

        cmd = AssignPackageToRoute(["1000", "20000"], app_data)

        expected = (
            "Package with ID 1000 added to route with ID 20000. "
            "Remaining Truck capacity at start location: 41900kg"
        )
        result = cmd.execute()

        self.assertEqual(expected, result)

    def test_assign_package_with_invalid_package_id(self):
        app_data = ApplicationData()
        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        route = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")

        route.assign_truck(truck)

        cmd = AssignPackageToRoute(["1001", "20001"], app_data)

        with self.assertRaises(ValueError):
            cmd.execute()

    def test_assign_package_with_invalid_route_id(self):
        app_data = ApplicationData()
        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        route = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")

        route.assign_truck(truck)

        cmd = AssignPackageToRoute(["1000", "20001"], app_data)

        with self.assertRaises(ValueError):
            cmd.execute()

    def test_assign_package_with_invalid_route_stop_end(self):
        app_data = ApplicationData()
        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        route = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")

        route.assign_truck(truck)

        cmd = AssignPackageToRoute(["1002", "20002"], app_data)

        with self.assertRaises(ValueError):
            cmd.execute()

    def test_assign_package_with_invalid_route_stop_start(self):
        app_data = ApplicationData()
        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        route = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")

        route.assign_truck(truck)

        cmd = AssignPackageToRoute(["1003", "20003"], app_data)

        with self.assertRaises(ValueError):
            cmd.execute()

    def test_assign_package_with_invalid_route_stop_start_after_end_stop(self):
        app_data = ApplicationData()
        app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        route = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        truck = app_data.create_truck("Scania")

        route.assign_truck(truck)

        cmd = AssignPackageToRoute(["1004", "20004"], app_data)

        with self.assertRaises(ValueError):
            cmd.execute()
