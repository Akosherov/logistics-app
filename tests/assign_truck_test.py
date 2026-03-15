import unittest
from datetime import datetime, timedelta

from models.truck import Scania
from commands.assign_truck import AssignTruckCommand
from core.application_data import ApplicationData
from models.location import Location


FUTURE = (datetime.now() + timedelta(days=365)).strftime("%b %d %Y %H:%M")


class Assign_Truck_Should(unittest.TestCase):
    def setUp(self):
        self.app_data = ApplicationData()
        Scania._next_id = 1000

    def test_assigns_truck_successfully(self):
        truck = self.app_data.create_truck("Scania")
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        cmd = AssignTruckCommand([route.unique_id], self.app_data)
        cmd.execute()

        self.assertEqual(route.truck, truck)
        self.assertEqual(truck.assignment[0], (route.departure_time, max(route.arrival_times.values())))

    def test_assigns_correct_existing_truck_for_correct_distance(self):
        truck = self.app_data.create_truck("Scania")
        truck1 = self.app_data.create_truck("Man")
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        cmd = AssignTruckCommand([route.unique_id], self.app_data)
        cmd.execute()

        self.assertEqual(route.truck, truck)
        self.assertIsNot(route.truck, truck1)

    def test_creates_new_truck_and_assigns_successfully(self):
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        cmd = AssignTruckCommand([route.unique_id], self.app_data)
        cmd.execute()

        self.assertIsNotNone(route.truck)
        self.assertEqual(len(self.app_data._trucks), 1)

    def test_creates_new_correct_truck_for_the_distance(self):
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        cmd = AssignTruckCommand([route.unique_id], self.app_data)
        cmd.execute()

        self.assertEqual(route.truck.name, "Scania")
        self.assertIsNot(route.truck.name, "Man")

    def test_raisesError_when_out_of_trucks(self):
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )

        def failing_create_truck(type):
            raise ValueError("No trucks available")

        self.app_data.create_truck = failing_create_truck
        cmd = AssignTruckCommand([route.unique_id], self.app_data)
        result = cmd.execute()

        self.assertEqual(result, "There are no available trucks at the moment. Waiting for the next free one!")

    def test_returns_correct_string_for_successful_assign(self):
        truck = self.app_data.create_truck("Scania")
        route = self.app_data.create_route(
            [Location.BRISBANE, Location.SYDNEY, Location.MELBOURNE], FUTURE
        )
        cmd = AssignTruckCommand([route.unique_id], self.app_data)
        result = cmd.execute()

        self.assertEqual(result, f"Truck with ID {truck.id} assigned to route with ID {route.unique_id}")
