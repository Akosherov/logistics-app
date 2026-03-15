from datetime import datetime, timedelta
from models.location import Location


CITY_CODES = {
    "Sydney": "SYD",
    "Melbourne": "MEL",
    "Adelaide": "ADL",
    "Alice Springs": "ASP",
    "Brisbane": "BRI",
    "Darwin": "DAR",
    "Perth": "PER",
}

DISTANCES = {
    "SYD": {"MEL": 877, "ADL": 1376, "ASP": 2762, "BRI": 909, "DAR": 3935, "PER": 4016},
    "MEL": {"SYD": 877, "ADL": 725, "ASP": 2255, "BRI": 1765, "DAR": 3752, "PER": 3509},
    "ADL": {"SYD": 1376, "MEL": 725, "ASP": 1530, "BRI": 1927, "DAR": 3027, "PER": 2785},
    "ASP": {"SYD": 2762, "MEL": 2255, "ADL": 1530, "BRI": 2993, "DAR": 1497, "PER": 2481},
    "BRI": {"SYD": 909, "MEL": 1765, "ADL": 1927, "ASP": 2993, "DAR": 3426, "PER": 4311},
    "DAR": {"SYD": 3935, "MEL": 3752, "ADL": 3027, "ASP": 1497, "BRI": 3426, "PER": 4025},
    "PER": {"SYD": 4016, "MEL": 3509, "ADL": 2785, "ASP": 2481, "BRI": 4311, "DAR": 4025},
}

AVERAGE_SPEED = 87  # km/h

# ===== Route Distance Calculation =====


def route_segments(stops: list[Location]) -> list[int]:
    segments = []
    for i in range(len(stops) - 1):
        start_code = CITY_CODES[stops[i].value]
        end_code = CITY_CODES[stops[i + 1].value]
        if start_code is None or end_code is None:
            raise ValueError("Unknown location!")
        segments.append(DISTANCES[start_code][end_code])
    return segments


def calculate_route_distance(stops: list[Location]) -> int:
    return sum(route_segments(stops))


# ===== Arrival Times =====


def calculate_arrival_times(stops: list[Location], departure: datetime) -> dict[Location, datetime]:
    if len(stops) < 2:
        raise ValueError("At least 2 stops are required to calculate ETA.")

    arrival_times = {stops[0]: departure}
    current_time = departure

    for i, distance in enumerate(route_segments(stops)):
        current_time += timedelta(hours=distance / AVERAGE_SPEED)
        arrival_times[stops[i + 1]] = current_time
    return arrival_times


# ===== Weight Validation =====


def validate_weight(weight: float, max_weight=42000) -> float:
    try:
        weight = float(weight)
    except (TypeError, ValueError):
        raise TypeError("Weight must be a number!")
    if weight <= 0:
        raise ValueError("Weight must be positive!")
    if weight > max_weight:
        raise ValueError(f"Weight cannot exceed {max_weight}kg!")
    return weight


# ===== ETA Formatting =====


def format_eta(dt: datetime | None) -> str:
    return dt.strftime("%b %d %Y %H:%M") if dt else "Not assigned"


# ===== Location Validation =====


def validate_locations(start: str | Location, end: str | Location):
    start_location = start if isinstance(start, Location) else Location.string(start)
    end_location = end if isinstance(end, Location) else Location.string(end)
    if start_location == end_location:
        raise ValueError("Start and end locations cannot be the same!")
    return start_location, end_location


# ===== Next Stop Calculation =====


def next_stop_from_eta(stops: list[Location], arrival_times: dict[Location, datetime], now: datetime):
    for stop in stops[1:]:
        eta = arrival_times.get(stop)
        if eta and eta > now:
            return stop.value
    return "Route completed"
