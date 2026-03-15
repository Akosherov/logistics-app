from core.application_data import ApplicationData
from commands.validation_helpers import validate_params_count, try_parse_int


class CustomerRequestCommand:
    def __init__(self, params, app_data: ApplicationData):
        validate_params_count(params, 1)
        self.params = try_parse_int(params[0])
        self.app_data = app_data

    def execute(self):
        package_id = self.params
        package = self.app_data.find_packages_by_id(package_id)

        return f"Sending email to customer with the details of the package:\n" f"{package}"
