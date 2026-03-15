from core.command_factory import CommandFactory
from core.application_data import ApplicationData
from core.app_data_save import load_app_data, save_app_data


class Engine:
    def __init__(self, factory: CommandFactory, app_data: ApplicationData):
        self._command_factory = factory
        self._app_data = app_data

    def start(self):
        load_app_data(self._app_data)
        while True:
            try:
                input_line = input()
                if input_line.lower() == "end":
                    save_app_data(self._app_data)
                    print("State saved. Goodbye!")
                    break

                command = self._command_factory.create(input_line)
                print(command.execute())
            except ValueError as err:
                print(err.args[0])
