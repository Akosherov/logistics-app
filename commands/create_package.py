from models.customer import Customer
from models.location import Location
from core.application_data import ApplicationData
from commands.validation_helpers import validate_params_count


class CreatePackageCommand:

    def __init__(self, params, app_data: ApplicationData):
        full_input = " ".join(params)
        self._params = [p.strip() for p in full_input.split("|")]
        self.app_data = app_data
        validate_params_count(self._params, 5)

    def execute(self):
        start_location, end_location, weight_str, customer_name, customer_email = self._params
        try:
            weight = float(weight_str)
        except ValueError:
            raise ValueError(f"Invalid weight: {weight_str}. Must be a number!")
        if weight <= 0:
            raise ValueError("Weight must be positive!")
        if weight > 42000:
            raise ValueError("Weight cannot exceed 42,000kg!")

        customer = Customer(customer_name, customer_email)
        start_location_enum = Location.string(start_location)
        end_location_enum = Location.string(end_location)

        package = self.app_data.create_package(start_location_enum, end_location_enum, weight, customer)

        return f"Package created successfully! ID: {package.unique_package_id}"
