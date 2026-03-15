import pickle
from core.application_data import ApplicationData
from models.package import Package
from models.route import Route
from models.truck import Scania, Man, Actros


def save_app_data(appdata: ApplicationData, filename="app_state"):
    data_to_save = {
        "trucks": appdata._trucks,
        "routes": appdata._routes,
        "packages": appdata._packages,
        "route_next_id": Route._next_id,
        "package_next_id": Package._next_id,
        "scania_next_id": Scania._next_id,
        "man_next_id": Man._next_id,
        "actros_next_id": Actros._next_id,
    }
    with open(filename, "wb") as f:
        pickle.dump(data_to_save, f)


def load_app_data(appdata: ApplicationData, filename="app_state"):
    try:
        with open(filename, "rb") as f:
            loaded_data = pickle.load(f)
            appdata._trucks = loaded_data["trucks"]
            appdata._routes = loaded_data["routes"]
            appdata._packages = loaded_data["packages"]
            Scania._next_id = loaded_data["scania_next_id"]
            Man._next_id = loaded_data["man_next_id"]
            Actros._next_id = loaded_data["actros_next_id"]
            Route._next_id = loaded_data["route_next_id"]
            Package._next_id = loaded_data["package_next_id"]
    except FileNotFoundError:
        pass
    except EOFError:
        pass
