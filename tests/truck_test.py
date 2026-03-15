import unittest
from datetime import datetime, timedelta

from core.application_data import ApplicationData
from models.truck import Scania, Man, Actros
from models.location import Location


FUTURE = (datetime.now() + timedelta(days=365)).strftime("%b %d %Y %H:%M")
FUTURE2 = (datetime.now() + timedelta(days=365, hours=4)).strftime("%b %d %Y %H:%M")


class Truck_Should(unittest.TestCase):

    def setUp(self):
        self.app_data = ApplicationData()
        Scania._next_id = 1000
        Man._next_id = 1010
        Actros._next_id = 1025

    def test_creating_scania_truck_successfully_and_appending_to_appdata(self):
        truck = self.app_data.create_truck("Scania")

        self.assertEqual(truck._id, 1001)
        self.assertEqual(truck._name, "Scania")
        self.assertEqual(truck.capacity_kg, 42000)
        self.assertEqual(truck._max_range_km, 8000)
        self.assertEqual(len(truck.assignment), 0)
        self.assertEqual(len(self.app_data._trucks), 1)

    def test_creating_man_truck_successfully_and_appending_to_appdata(self):
        truck = self.app_data.create_truck("Man")

        self.assertEqual(truck._id, 1011)
        self.assertEqual(truck._name, "Man")
        self.assertEqual(truck.capacity_kg, 37000)
        self.assertEqual(truck._max_range_km, 10000)
        self.assertEqual(len(truck.assignment), 0)
        self.assertEqual(len(self.app_data._trucks), 1)

    def test_creating_actros_truck_successfully_and_appending_to_appdata(self):
        truck = self.app_data.create_truck("Actros")

        self.assertEqual(truck._id, 1026)
        self.assertEqual(truck._name, "Actros")
        self.assertEqual(truck.capacity_kg, 26000)
        self.assertEqual(truck._max_range_km, 13000)
        self.assertEqual(len(truck.assignment), 0)
        self.assertEqual(len(self.app_data._trucks), 1)

    def test_raisesError_when_creating_excess_truck_scania(self):
        for _ in range(10):
            self.app_data._trucks.append(Scania())

        with self.assertRaises(ValueError):
            self.app_data._trucks.append(Scania())

    def test_raisesError_when_creating_excess_truck_man(self):
        for _ in range(15):
            self.app_data._trucks.append(Man())

        with self.assertRaises(ValueError):
            self.app_data._trucks.append(Man())

    def test_raisesError_when_creating_excess_truck_actros(self):
        for _ in range(15):
            self.app_data._trucks.append(Actros())

        with self.assertRaises(ValueError):
            self.app_data._trucks.append(Actros())

    def test_assign_truck_to_route_successfully(self):
        truck = Scania()
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        truck.assign_to_route(route)

        self.assertEqual(truck.assignment[0], (route.departure_time, max(route.arrival_times.values())))

    def test_istruckavailable_returns_True_when_truck_is_available(self):
        truck = Scania()
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )

        self.assertEqual(truck.is_truck_available(route), True)

    def test_istruckavailable_returns_False_when_truck_is_taken(self):
        truck = Scania()
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        route2 = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE2
        )
        truck.assign_to_route(route)

        self.assertEqual(truck.is_truck_available(route2), False)

    def test_overlapping_routes_should_take_first_one_created(self):
        truck = Scania()
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        route2 = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        truck.assign_to_route(route)
        truck.assign_to_route(route2)

        self.assertEqual(truck.assignment[0], (route.departure_time, max(route.arrival_times.values())))

    def test_return_properly_str(self):
        truck = Scania()
        output = (
            f"{truck._name} Truck {truck._id} | " f"Capacity: {truck.capacity_kg}kg, " f"Range: {truck._max_range_km}km"
        )
        self.assertEqual(str(truck), output)
