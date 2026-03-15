import unittest
from models.package import Package
from models.location import Location
from core.application_data import ApplicationData
from commands.create_package import CreatePackageCommand


class CreatePackageCommand_Should(unittest.TestCase):
    def test_create_package_successfully(self):
        app_data = ApplicationData()
        params = ["Brisbane | Sydney | 100 | Alice Smith | alice@example.com"]
        command = CreatePackageCommand(params, app_data)
        result = command.execute()

        self.assertIn("Package created successfully! ID:", result)
        self.assertEqual(len(app_data._packages), 1)
        package = app_data._packages[0]
        self.assertIsInstance(package, Package)
        self.assertEqual(package.start_location, Location.BRISBANE)
        self.assertEqual(package.end_location, Location.SYDNEY)
        self.assertEqual(package.weight, 100)
        self.assertEqual(package.customer_info.name, "Alice Smith")
        self.assertEqual(package.customer_info.email, "alice@example.com")

    def test_raises_error_on_invalid_start_location(self):
        app_data = ApplicationData()
        params = ["Plovdiv | Sydney | 100 | Alice Smith | alice@example.com"]
        command = CreatePackageCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Invalid location: Plovdiv", str(context.exception))

    def test_raises_error_on_invalid_end_location(self):
        app_data = ApplicationData()
        params = ["Brisbane | Plovdiv | 100 | Alice Smith | alice@example.com"]
        command = CreatePackageCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Invalid location: Plovdiv", str(context.exception))

    def test_raises_error_on_invalid_weight(self):
        app_data = ApplicationData()
        params = ["Brisbane | Sydney | abc | Alice Smith | alice@example.com"]
        command = CreatePackageCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Invalid weight", str(context.exception))

    def test_raises_error_on_weight_too_low(self):
        app_data = ApplicationData()
        params = ["Brisbane | Sydney | -5 | Alice Smith | alice@example.com"]
        command = CreatePackageCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Weight must be positive!", str(context.exception))

    def test_raises_error_on_weight_too_high(self):
        app_data = ApplicationData()
        params = ["Brisbane | Sydney | 45000 | Alice Smith | alice@example.com"]
        command = CreatePackageCommand(params, app_data)
        with self.assertRaises(ValueError) as context:
            command.execute()
        self.assertIn("Weight cannot exceed 42,000kg!", str(context.exception))

    def test_creates_multiple_packages_with_unique_ids(self):
        app_data = ApplicationData()
        params1 = ["Brisbane | Sydney | 100 | Alice Smith | alice@example.com"]
        params2 = ["Sydney | Melbourne | 100 | Alice Smith | alice@example.com"]
        command1 = CreatePackageCommand(params1, app_data)
        command2 = CreatePackageCommand(params2, app_data)
        command1.execute()
        command2.execute()
        self.assertEqual(len(app_data._packages), 2)
        self.assertNotEqual(app_data._packages[0].unique_package_id, app_data._packages[1].unique_package_id)

    def test_raises_error_on_insufficient_params(self):
        app_data = ApplicationData()
        params = ["Brisbane | Sydney | 100 | Alice Smith"]
        with self.assertRaises(ValueError) as context:
            CreatePackageCommand(params, app_data)
        self.assertIn(f"Invalid number of arguments. Expected: 5; received: 4.", str(context.exception))

    def test_whitespace_is_stripped(self):
        app_data = ApplicationData()
        params = [" Brisbane  |  Sydney  |  100  |  Alice Smith  |  alice@example.com"]
        command = CreatePackageCommand(params, app_data)
        package = command.execute()
        self.assertIn("Package created successfully! ID:", package)
        pkg = app_data._packages[0]
        self.assertEqual(pkg.start_location, Location.BRISBANE)
        self.assertEqual(pkg.end_location, Location.SYDNEY)
        self.assertEqual(pkg.weight, 100)
        self.assertEqual(pkg.customer_info.name, "Alice Smith")
        self.assertEqual(pkg.customer_info.email, "alice@example.com")

    def test_edge_case_weight_values(self):
        app_data = ApplicationData()
        params1 = ["Brisbane | Sydney | 1 | Alice Smith | alice@example.com"]
        package1 = CreatePackageCommand(params1, app_data).execute()
        self.assertIn("Package created successfully! ID:", package1)
        params2 = ["Brisbane | Sydney | 42000 | Alice Smith | alice@example.com"]
        package2 = CreatePackageCommand(params2, app_data).execute()
        self.assertIn("Package created successfully! ID:", package2)

    def test_raises_error_on_duplicate_packages(self):
        app_data = ApplicationData()
        params1 = ["Brisbane | Sydney | 100 | Alice Smith | alice@example.com"]
        params2 = ["Brisbane | Sydney | 100 | Alice Smith | alice@example.com"]
        CreatePackageCommand(params1, app_data).execute()
        command2 = CreatePackageCommand(params2, app_data)
        with self.assertRaises(ValueError) as context:
            command2.execute()
        self.assertIn("Package with the same details already exists!", str(context.exception))
