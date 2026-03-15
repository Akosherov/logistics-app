import os
from core.application_data import ApplicationData
from commands.validation_helpers import validate_params_count


class ViewPackageCommand:
    SUPERVISOR_PASSWORD = os.getenv("SUPERVISOR_PASSWORD", "supervisor123")

    def __init__(self, params, app_data: ApplicationData):
        validate_params_count(params, 1)
        self._params = params
        self._app_data = app_data

    def execute(self):
        if not self._params:
            packages = self._app_data.list_all_packages()
            return "\n".join(str(pkg) for pkg in packages) if packages else "No Packages available."

        arg = self._params[0].lower()

        if arg == "unassigned":
            password = input("Enter supervisor password to view unassigned packages: ")
            if password != self.SUPERVISOR_PASSWORD:
                raise ValueError("Only supervisors and managers can use this feature!")
            packages = self._app_data.list_unassigned_packages()
            return (
                "\n".join(
                    f"Unassigned package: "
                    f"Package ID {pkg.unique_package_id} with stops from {pkg.start_location.value}"
                    f" to {pkg.end_location.value}."
                    for pkg in packages
                )
                if packages
                else "No Unassigned packages."
            )

        try:
            package_id = int(arg)
            package = self._app_data.find_packages_by_id(package_id)
            return str(package)
        except ValueError:
            raise ValueError(f"Invalid input: '{arg} is neither a valid package ID nor 'unassigned")
