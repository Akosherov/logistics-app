import unittest
from models.customer import Customer


class CustomerShould(unittest.TestCase):

    def test_init_set_properties(self):
        cst = Customer("Alice Smith", "alice@example.com")

        self.assertEqual("Alice Smith", cst.name)
        self.assertEqual("alice@example.com", cst.email)

    def test_init_raise_error_invalid_name(self):
        with self.assertRaises(ValueError):
            cst = Customer("", "alice@example.com")

    def test_init_raise_error_invalid_email(self):
        with self.assertRaises(ValueError):
            cst = Customer("Alice Smith", "aliceexample.com")

    def test_str_contains_all_info(self):
        cst = Customer("Alice Smith", "alice@example.com")

        expected = "#Customer name: Alice Smith\n" "#Customer email: alice@example.com"
        result = cst.__str__()

        self.assertEqual(expected, result)
