import unittest
from unittest.mock import Mock
import tests.test_data as td
from models.package import Package, PackageStatus
from datetime import datetime
from models.location import Location


class Package_Should(unittest.TestCase):
    def test_init_setProperties(self):
        # Arrange & Act
        package = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        # Assert
        self.assertEqual(td.VALID_START_LOCATION, package.start_location)
        self.assertEqual(td.VALID_END_LOCATION, package.end_location)
        self.assertEqual(td.VALID_WEIGHT, package.weight)
        self.assertEqual(td.VALID_CUSTOMER_INFO, package.customer_info)

    def test_init_raiseError_invalidStartLocation(self):
        with self.assertRaises(ValueError):
            Package("Not Location", td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)

    def test_init_raiseError_invalidEndLocation(self):
        with self.assertRaises(ValueError):
            Package(td.VALID_START_LOCATION, "Not Location", td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)

    def test_start_end_location_string_conversion(self):
        package = Package("Sydney", "Melbourne", td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        self.assertIsInstance(package.start_location, Location)
        self.assertIsInstance(package.end_location, Location)
        self.assertEqual(package.start_location, Location.SYDNEY)
        self.assertEqual(package.end_location, Location.MELBOURNE)

    def test_start_location_setter_str(self):
        package = Package("Sydney", "Melbourne", td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        package.start_location = "Brisbane"
        self.assertEqual(package.start_location, Location.BRISBANE)

    def test_init_raiseError_weightTooLow(self):
        with self.assertRaises(ValueError):
            Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, -5, td.VALID_CUSTOMER_INFO)

    def test_init_raiseError_weightTooHigh(self):
        with self.assertRaises(ValueError):
            Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, 42001, td.VALID_CUSTOMER_INFO)

    def test_weight_non_numeric_raises_type_error(self):
        with self.assertRaises(TypeError):
            Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, "abc", td.VALID_CUSTOMER_INFO)

    def test_package_has_unique_id(self):
        p1 = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, 45, td.VALID_CUSTOMER_INFO)
        p2 = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, 80, td.VALID_CUSTOMER_INFO)

        self.assertNotEqual(p1.unique_package_id, p2.unique_package_id)

    def test_assign_pkg_to_route_and_status(self):
        package = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        mock_route = Mock()

        package.assign_to_route(mock_route)

        self.assertEqual(package.route, mock_route)
        self.assertEqual(package.status, PackageStatus.ONROUTE)

    def test_eta_str_with_eta(self):
        package = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        package.eta = datetime(2025, 10, 10, 6, 0)
        self.assertEqual(package.eta_str, "Oct 10 2025 06:00")

    def test_eta_str_without_eta(self):
        package = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        package.eta = None
        self.assertEqual(package.eta_str, "Not assigned")

    def test_str_contains_all_info(self):
        package = Package(td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO)
        string = str(package)
        self.assertIn("Package ID:", string)
        self.assertIn("From: Brisbane", string)
        self.assertIn("To: Sydney", string)
        self.assertIn("Weight: 100kg", string)
        self.assertIn(td.VALID_CUSTOMER_INFO.name, string)
        self.assertIn(td.VALID_CUSTOMER_INFO.email, string)
        self.assertIn("Status: Unassigned", string)
