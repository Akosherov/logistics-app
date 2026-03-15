import unittest
from unittest.mock import patch
import tests.test_data as td

from core.application_data import ApplicationData
from commands.view_packages import ViewPackageCommand
from models.package import Package


class ViewPackagesShould(unittest.TestCase):
    def setUp(self):
        Package._next_id = 1000

    def test_view_packages_with_valid_data(self):
        app_data = ApplicationData()
        app_data.create_package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)

        cmd = ViewPackageCommand(["unassigned"], app_data)

        expected = "Unassigned package: Package ID 1000 with stops from Brisbane to Sydney."
        with patch("builtins.input", return_value="supervisor123"):
            result = cmd.execute()

        self.assertEqual(expected, result)

    def test_view_packages_with_invalid_argument(self):
        app_data = ApplicationData()
        app_data.create_package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)

        cmd = ViewPackageCommand(["1002"], app_data)

        with self.assertRaises(ValueError):
            cmd.execute()

    def test_view_packages_with_invalid_password(self):
        app_data = ApplicationData()
        app_data.create_package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)

        cmd = ViewPackageCommand(["unassigned"], app_data)

        with patch("builtins.input", return_value="wrongpassword"):
            with self.assertRaises(ValueError):
                cmd.execute()

    def test_view_packages_with_no_packages_unassigned(self):
        app_data = ApplicationData()
        package = app_data.create_package(
            td.VALID_START_LOCATION,
            td.VALID_END_LOCATION,
            td.VALID_WEIGHT,
            td.VALID_CUSTOMER_INFO
        )
        route = app_data.create_route([td.VALID_START_LOCATION, td.VALID_END_LOCATION], td.VALID_DEPARTURE_TIME)
        route.add_package(package)

        cmd = ViewPackageCommand(["unassigned"], app_data)

        expected = "No Unassigned packages."
        with patch("builtins.input", return_value="supervisor123"):
            result = cmd.execute()

        self.assertEqual(expected, result)
