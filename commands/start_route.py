from core.application_data import ApplicationData
from commands.validation_helpers import validate_params_count, try_parse_int


class StartRouteCommand:
    def __init__(self, params, app_data: ApplicationData):
        validate_params_count(params, 1)
        self._route_id = try_parse_int(params[0])
        self._app_data = app_data

    def execute(self):
        self._app_data.start_route(self._route_id)
        return f"Route #{self._route_id} is now in progress."
