import unittest
from core.application_data import ApplicationData
from commands.customer_request import CustomerRequestCommand
import tests.test_data as td
from models.package import Package


class CustomerRequestShould(unittest.TestCase):
    def setUp(self):
        Package._next_id = 1000

    def test_request_package_info_successfully(self):
        app_data = ApplicationData()
        package = app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        cmd = CustomerRequestCommand(["1000"], app_data)

        result = f"Sending email to customer with the details of the package:\n" f"{package}"

        self.assertEqual(result, cmd.execute())

    def test_request_package_info_with_invalid_data(self):
        app_data = ApplicationData()
        package = app_data.create_package(
            td.VALID_START_LOCATION, td.VALID_END_LOCATION, td.VALID_WEIGHT, td.VALID_CUSTOMER_INFO
        )
        cmd = CustomerRequestCommand(["1002"], app_data)
        with self.assertRaises(ValueError):
            cmd.execute()
