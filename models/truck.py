from models.route import Route


class Truck:
    def __init__(self, id: int, name: str, capacity_kg: int, max_range_km: int):
        self._id = id
        self._name = name
        self.capacity_kg = capacity_kg
        self._max_range_km = max_range_km
        self.assignment = []

    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name

    @property
    def max_range_km(self):
        return self._max_range_km

    # ---------METHODS----------

    def is_truck_available(self, route: Route):
        new_start, new_end = route.departure_time, max(route.arrival_times.values())
        for start, end in self.assignment:
            if not (new_start >= end or new_end <= start):
                return False
        return True

    def assign_to_route(self, route: Route):
        start, end = route.departure_time, max(route.arrival_times.values())
        if self.is_truck_available(route):
            self.assignment.append((start, end))

    def release_from_route(self):
        """Remove the last assignment (simulate truck becoming available)."""
        if self.assignment:
            self.assignment.pop()

    def __str__(self):
        return f"{self._name} Truck {self._id} | " f"Capacity: {self.capacity_kg}kg, " f"Range: {self._max_range_km}km"


# ----------TRUCKS---------


class Scania(Truck):
    _next_id = 1000

    @classmethod
    def generate_id(cls):
        if cls._next_id >= 1010:
            raise ValueError("Out of Scania trucks")
        cls._next_id += 1
        return cls._next_id

    def __init__(self):
        super().__init__(Scania.generate_id(), "Scania", 42000, 8000)


class Man(Truck):
    _next_id = 1010

    @classmethod
    def generate_id(cls):
        if cls._next_id >= 1025:
            raise ValueError("Out of Man trucks!")
        cls._next_id += 1
        return cls._next_id

    def __init__(self):
        super().__init__(Man.generate_id(), "Man", 37000, 10000)


class Actros(Truck):
    _next_id = 1025

    @classmethod
    def generate_id(cls):
        if cls._next_id >= 1040:
            raise ValueError("Out of Actros trucks!")
        cls._next_id += 1
        return cls._next_id

    def __init__(self):
        super().__init__(Actros.generate_id(), "Actros", 26000, 13000)
