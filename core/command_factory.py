from commands.create_route import CreateRouteCommand
from commands.create_package import CreatePackageCommand
from commands.assign_package_to_route import AssignPackageToRoute
from commands.assign_truck import AssignTruckCommand
from commands.view_packages import ViewPackageCommand
from commands.search_route import SearchRouteCommand
from commands.customer_request import CustomerRequestCommand
from commands.view_routes import ViewRoute
from commands.start_route import StartRouteCommand


class CommandFactory:
    def __init__(self, data):
        self._app_data = data

    def create(self, input_line):
        cmd, *params = input_line.split()

        if cmd.lower() == "createroute":
            return CreateRouteCommand(params, self._app_data)
        if cmd.lower() == "createpackage":
            return CreatePackageCommand(params, self._app_data)
        if cmd.lower() == "assignpackagetoroute":
            return AssignPackageToRoute(params, self._app_data)
        if cmd.lower() == "assigntruck":
            return AssignTruckCommand(params, self._app_data)
        if cmd.lower() == "viewpackage":
            return ViewPackageCommand(params, self._app_data)
        if cmd.lower() == "searchroute":
            return SearchRouteCommand(params, self._app_data)
        if cmd.lower() == "customerrequest":
            return CustomerRequestCommand(params, self._app_data)
        if cmd.lower() == "viewroute":
            return ViewRoute(params, self._app_data)
        if cmd.lower() == "startroute":
            return StartRouteCommand(params, self._app_data)

        raise ValueError(f"Invalid command name: {cmd}!")
