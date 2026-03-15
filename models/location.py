from enum import Enum


class Location(Enum):
    BRISBANE = "Brisbane"
    SYDNEY = "Sydney"
    MELBOURNE = "Melbourne"
    ADELAIDE = "Adelaide"
    ALICE_SPRINGS = "Alice Springs"
    DARWIN = "Darwin"
    PERTH = "Perth"

    @classmethod
    def string(cls, location_str):
        for location in cls:
            if location.value.lower() == location_str.strip().lower():
                return location

        raise ValueError(f"Invalid location: {location_str}")
